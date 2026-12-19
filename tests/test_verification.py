import unittest
from unittest.mock import patch

import requests
from feedparser import FeedParserDict

from backend.app import create_app
from backend.services import news_service as news
from backend.services import verify_service as checks


class Config:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app(Config).test_client()

    def predict(self, text):
        response = self.client.post("/api/predict", json={"text": text})
        self.assertEqual(response.status_code, 200)
        return response.json

    def test_shape_negation(self):
        for text, expected in [("Is world flat?", "FAKE"), ("Earth is not flat", "REAL"),
                               ("Is the Earth round?", "REAL"), ("Earth is a perfect sphere", "FAKE")]:
            self.assertEqual(self.predict(text)["prediction"], expected)

    @patch.object(checks, "wikimedia")
    def test_status_requires_explicit_evidence(self, fetch):
        page = {"title": "Narendra Modi", "categories": []}
        fetch.return_value = {"query": {"pages": [page]}}
        self.assertEqual(self.predict("is modi alive")["prediction"], "UNVERIFIABLE")
        page["categories"].append({"title": "Category:Living people"})
        self.assertEqual(self.predict("is modi alive")["prediction"], "REAL")
        self.assertEqual(fetch.call_args.kwargs["titles"], "Narendra Modi")
        self.assertEqual(self.predict("Modi is dead")["prediction"], "FAKE")
        page.update(title="Albert Einstein", categories=[{"title": "Category:1955 deaths"}])
        self.assertEqual(self.predict("Is Albert Einstein alive?")["prediction"], "FAKE")

    @patch.object(checks, "wikimedia", side_effect=requests.Timeout)
    def test_network_failure(self, fetch):
        result = self.predict("is Modi alive?")
        self.assertIn("unavailable", result["reason"])
        self.assertFalse(result["verified_online"])

    @patch.object(checks, "read_feed")
    def test_related_is_not_confirmation(self, feed):
        feed.return_value = [dict(title="Council did not approve plan - BBC",
                                  source=dict(href="https://bbc.com", title="BBC"),
                                  link="https://bbc.com/news")]
        self.assertEqual(self.predict("Council did approve plan")["prediction"], "UNVERIFIABLE")
        self.assertEqual(self.predict("Council did not approve plan")["prediction"], "REPORTED")

    @patch.object(news, "_recent", {})
    @patch.object(news, "_last_fetch", 0)
    @patch.object(news, "_articles", [])
    @patch.object(news, "_expires", 0)
    @patch.object(news, "read_feed")
    def test_feed_degraded_and_cached(self, feed):
        def read(url):
            if "bbci" in url:
                raise requests.Timeout
            return [FeedParserDict(title="A new headline", link="https://example.org",
                                   summary="<b>Summary</b>")]
        feed.side_effect = read
        articles = self.client.get("/api/news/latest").json
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["description"], "Summary")
        self.assertEqual(self.client.get("/api/news/latest").json, articles)
        self.assertEqual(feed.call_count, len(news.RSS_FEEDS))
        self.assertEqual(self.predict(articles[0]["title"])["prediction"], "REPORTED")
        self.assertEqual(self.client.get("/api/analytics").json["reported"], 1)

    def test_report_roundtrip(self):
        payload = dict(text="A published headline", verdict="REPORTED", confidence=85)
        created = self.client.post("/api/save_report", json=payload)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(self.client.get("/api/reports").json[0]["verdict"], "REPORTED")
        url = "/api/reports/" + str(created.json["id"])
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertEqual(self.client.get("/api/reports").json, [])

    def test_invalid_input(self):
        for value in [None, 1234, [], "  ", "a" * 5001]:
            self.assertEqual(self.client.post("/api/predict", json={"text": value}).status_code, 400)

    @patch.object(checks, "wikimedia")
    def test_capital_skips_historical_records(self, fetch):
        former = {"rank": "normal", "qualifiers": {"P582": [{}]}}
        current = {"rank": "normal", "mainsnak": {"snaktype": "value",
                   "datavalue": {"value": {"id": "Q987"}}}}
        fetch.side_effect = [
            {"query": {"pages": [{"title": "India", "pageprops": {"wikibase_item": "Q668"}}]}},
            {"claims": {"P36": [former, current]}},
            {"entities": {"Q987": {"labels": {"en": {"value": "New Delhi"}}}}},
        ]
        result = self.predict("Is Mumbai the capital of India?")
        self.assertEqual(result["prediction"], "FAKE")
        self.assertIn("New Delhi", result["reason"])
        self.assertEqual(fetch.call_args.kwargs["ids"], "Q987")

    @patch.object(checks, "wikimedia")
    def test_question_is_not_a_false_claim(self, fetch):
        fetch.side_effect = [
            {"query": {"pages": [{"title": "India", "pageprops": {"wikibase_item": "Q668"}}]}},
            {"claims": {"P36": [{"rank": "normal", "mainsnak": {
                "snaktype": "value", "datavalue": {"value": {"id": "Q987"}}}}]}},
            {"entities": {"Q987": {"labels": {"en": {"value": "New Delhi"}}}}},
        ]
        result = self.predict("What is the capital of India?")
        self.assertEqual(result["prediction"], "ANSWER")
        self.assertIn("New Delhi", result["reason"])
        self.assertEqual(self.client.get("/api/analytics").json["answers"], 1)

    def test_report_preserves_evidence(self):
        payload = dict(text="Long headline " * 25, verdict="ANSWER", confidence=90,
                       reason="A reference", source="https://www.wikidata.org/wiki/Q668")
        self.assertEqual(self.client.post("/api/save_report", json=payload).status_code, 201)
        saved = self.client.get("/api/reports").json[0]
        self.assertEqual(saved["text"], payload["text"].strip())
        self.assertEqual(saved["reason"], payload["reason"])
        self.assertEqual(saved["source"], payload["source"])
        self.assertTrue(saved["created_at"].endswith("+00:00"))
        self.assertEqual(self.client.delete(f"/api/reports/{saved['id']}").status_code, 200)

    def test_invalid_report_fields(self):
        for fields in [{"confidence": True}, {"source": "invalid"}, {"text": "a" * 5001}]:
            data = {"text": "Sample", "verdict": "ANSWER", **fields}
            self.assertEqual(self.client.post("/api/save_report", json=data).status_code, 400)

    @patch.object(news, "_recent", {})
    @patch.object(news, "_last_fetch", 0)
    @patch.object(news, "_expires", 0)
    @patch.object(news, "_articles", [])
    @patch.object(news, "_parse_feed")
    @patch.object(news.time, "monotonic")
    def test_refresh_and_recent_evidence(self, clock, feed):
        clock.return_value = 1000
        feed.side_effect = lambda *args: [{"title": "Earlier story", "_timestamp": 100,
                                            "source": "BBC", "link": "https://bbc.com"}]
        self.client.get("/api/news/latest")
        feed.side_effect = None
        feed.return_value = []
        clock.return_value = 1006
        self.assertEqual(self.client.get("/api/news/latest?refresh=1").status_code, 503)
        self.assertEqual(self.predict("Earlier story")["prediction"], "REPORTED")
        clock.return_value = 2000
        self.assertIsNone(news.cached_headline("Earlier story"))
