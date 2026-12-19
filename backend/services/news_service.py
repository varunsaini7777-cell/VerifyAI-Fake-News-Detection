import logging
import time
from calendar import timegm
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from urllib.parse import urlsplit

import feedparser
import requests
from bs4 import BeautifulSoup

RSS_FEEDS = {
    "BBC News": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "The Hindu": "https://www.thehindu.com/feeder/default.rss",
    "The Guardian": "https://www.theguardian.com/world/rss",
    "Times of India": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
}
_lock = Lock()
_articles = []
_expires = 0
_last_fetch = float("-inf")
_recent = {}


def web_url(value):
    if not isinstance(value, str):
        return None
    try:
        url = urlsplit(value)
        _ = url.port
    except ValueError:
        return None
    return value if url.scheme in ("http", "https") and url.hostname else None


def read_feed(url):
    response = requests.get(url, headers={"User-Agent": "VerifyAI/1.0 (RSS reader)"}, timeout=(3, 5))
    response.raise_for_status()
    return feedparser.parse(response.content).entries


def _parse_feed(name, url):
    articles = []
    try:
        entries = read_feed(url)
    except (requests.RequestException, ValueError) as exc:
        logging.warning("RSS feed error [%s]: %s", name, exc)
        return []
    for entry in entries[:10]:
        try:
            link = web_url(entry.get("link"))
            if not link or not entry.get("title"):
                continue
            date = entry.get("published_parsed") or entry.get("updated_parsed")
            media = entry.get("media_thumbnail") or entry.get("media_content") or entry.get("enclosures")
            image = media[0].get("url") or media[0].get("href") if media else None
            summary = BeautifulSoup(entry.get("summary", ""), "html.parser")
            articles.append({
                "title": entry.title.strip(), "link": link, "source": name,
                "description": summary.get_text(" ", strip=True)[:200],
                "image": web_url(image),
                "published": time.strftime("%b %d, %Y", date) if date else "",
                "_timestamp": timegm(date) if date else 0,
            })
        except (ValueError, TypeError, AttributeError):
            logging.warning("Malformed entry from %s", name)
    return articles


def get_latest_news(limit=20, refresh=False):
    global _articles, _expires, _last_fetch, _recent
    with _lock:
        # Coalesce simultaneous manual refreshes, including React strict mode.
        if time.monotonic() >= _expires or (refresh and time.monotonic() - _last_fetch >= 5):
            with ThreadPoolExecutor(max_workers=len(RSS_FEEDS)) as pool:
                batches = pool.map(_parse_feed, RSS_FEEDS, RSS_FEEDS.values())
                rows = [article for batch in batches for article in batch]
            rows.sort(key=lambda row: row["_timestamp"], reverse=True)
            unique = {}
            for row in rows:
                del row["_timestamp"]
                unique.setdefault(row["title"].casefold(), row)
            _articles = list(unique.values())
            _last_fetch = time.monotonic()
            _expires = _last_fetch + (120 if _articles else 5)
            # Keep evidence for readers who opened a story before the feed refreshed.
            _recent = {key: pair for key, pair in _recent.items() if pair[0] > _last_fetch}
            _recent.update({key: (_last_fetch + 900, item) for key, item in unique.items()})
        return _articles[:limit]


def cached_headline(text):
    expires, article = _recent.get(text.strip().casefold(), (0, None))
    return article if time.monotonic() < expires else None
