import logging
import re
from urllib.parse import quote, quote_plus, urlsplit

import requests

from backend.services.news_service import cached_headline, read_feed, web_url

TRUSTED_DOMAINS = [
    "bbc.co.uk", "timesofindia.indiatimes.com", "bbc.com", "reuters.com", "cnn.com", "thehindu.com",
    "hindustantimes.com", "indiatoday.in", "timesofindia.com",
    "ndtv.com", "apnews.com", "theguardian.com", "aljazeera.com",
    "washingtonpost.com", "nytimes.com", "snopes.com", "factcheck.org",
    "bloomberg.com", "ft.com", "economist.com", "wsj.com",
    "livemint.com", "business-standard.com", "financialexpress.com",
    "scroll.in", "theprint.in", "thewire.in",
]

KNOWN_ENTITIES = {
    "modi": "Narendra Modi", "sachin tendulkar": "Sachin Tendulkar",
    "biden": "Joe Biden", "trump": "Donald Trump",
    "putin": "Vladimir Putin", "elon musk": "Elon Musk",
    "musk": "Elon Musk", "zelensky": "Volodymyr Zelensky",
    "xi jinping": "Xi Jinping", "gandhi": "Mahatma Gandhi",
    "rahul gandhi": "Rahul Gandhi",
}

SHAPE = re.compile(
    r"(?:is )?(?:the )?(?:planet )?(?:earth|world) (?:is )?"
    r"(?P<neg>not )?(?:really )?(?:a )?(?P<shape>flat|round|spherical|sphere|perfect sphere|oblate spheroid)"
)
STATUS = re.compile(
    r"(?:(?:is|has|did) )?(?P<name>[\w.'-]+(?: [\w.'-]+){0,6}?) "
    r"(?:(?:is|has) )?(?P<neg>not )?(?:still )?"
    r"(?P<state>alive|living|dead|deceased|died|die|passed away|pass away)(?: now)?"
)


def result(label, score, reason, source=None, online=False):
    return dict(prediction=label, confidence=score, reason=reason,
                verified_source=source, verified_online=online, signals=[])


def unknown(reason, source=None):
    return result("UNVERIFIABLE", 0, reason, source)


RELATION = re.compile(
    r"(?:is )?(?P<answer>[\w.'-]+(?: [\w.'-]+){0,6}?) (?:is )?(?P<neg>not )?(?:the )?"
    r"(?P<relation>capital(?: city)?|author|head of government|head of state) of (?:the )?"
    r"(?P<entity>[\w.'-]+(?: [\w.'-]+){0,8})"
)
PROPERTIES = {"capital": "P36", "capital city": "P36", "author": "P50",
              "head of government": "P6", "head of state": "P35"}


def wikimedia(site, **params):
    response = requests.get(f"https://{site}/w/api.php",
                            params=dict(format="json", **params),
                            headers={"User-Agent": "VerifyAI/1.0 (local fact checking project)"},
                            timeout=(3, 5))
    response.raise_for_status()
    return response.json()


def check_relation(match):
    entity = match["entity"]
    title = {"uk": "United Kingdom", "us": "United States", "usa": "United States"}.get(
        entity, entity.title().replace(" Of ", " of "))
    page = wikimedia("en.wikipedia.org", action="query", titles=title, prop="pageprops",
                     redirects=1, formatversion=2)["query"]["pages"][0]
    props = page.get("pageprops", {})
    if "disambiguation" in props or "wikibase_item" not in props:
        return unknown("Try a more specific place or title.")
    item = props["wikibase_item"]
    prop = PROPERTIES[match["relation"]]
    statements = wikimedia("www.wikidata.org", action="wbgetclaims", entity=item,
                           property=prop)["claims"].get(prop, [])
    active = [s for s in statements if s["rank"] != "deprecated"
              and "P582" not in s.get("qualifiers", {})]
    preferred = [s for s in active if s["rank"] == "preferred"]
    ids = {s["mainsnak"]["datavalue"]["value"]["id"] for s in preferred or active
           if s["mainsnak"]["snaktype"] == "value"}
    if not ids or len(ids) > 10:
        return unknown("No clear current reference for that relationship.")
    records = wikimedia("www.wikidata.org", action="wbgetentities", ids="|".join(sorted(ids)),
                        props="labels|aliases", languages="en")["entities"]
    labels = [r["labels"]["en"]["value"] for r in records.values()]
    aliases = [a["value"] for r in records.values() for a in r.get("aliases", {}).get("en", [])]
    answer = KNOWN_ENTITIES.get(match["answer"], match["answer"]).casefold()
    matches = answer in {name.casefold() for name in labels + aliases}
    reason = f'Wikidata lists {", ".join(labels)} for {match["relation"]} of {page["title"]}.'
    source = f"https://www.wikidata.org/wiki/{item}#{prop}"
    if answer in {"what", "who", "which city", "which place", "where"}:
        return result("ANSWER", 90, reason, source, True)
    if not matches and (prop != "P36" or len(labels) != 1):
        return unknown(reason + " I could not establish an exact name match.", source)
    return result("REAL" if matches != bool(match["neg"]) else "FAKE", 90, reason, source, True)


def biography(match):
    name = match["name"]
    title = KNOWN_ENTITIES.get(name, name.title())
    page = wikimedia("en.wikipedia.org", action="query", titles=title, prop="categories",
                     cllimit=500, redirects=1, formatversion=2)["query"]["pages"][0]
    categories = {c["title"] for c in page.get("categories", [])}
    living = "Category:Living people" in categories
    death = next((c[9:13] for c in categories if re.fullmatch(r"Category:\d{4} deaths", c)), None)
    if living == bool(death):
        return unknown("No clear life status found. Try the person's full name.")
    title = page["title"]
    source = "https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_"))
    wants_alive = (match["state"] in ("alive", "living")) != bool(match["neg"])
    finding = "as living" if living else f"as having died in {death}"
    return result("REAL" if wants_alive == living else "FAKE", 90,
                  f"Wikipedia currently lists {title} {finding}. Recent changes can take time to appear.",
                  source, True)


def headline(article):
    reason = f'{article["source"]} published this headline. This confirms publication only.'
    return result("REPORTED", 85, reason, article["link"], True)


def news_search(text):
    # Compare complete headlines, retaining negations, numbers and word order.
    query = " ".join(text.split()[:14])[:240]
    entries = read_feed("https://news.google.com/rss/search?q=" + quote_plus(query) +
                        "&hl=en-IN&gl=IN&ceid=IN:en")
    related = None
    for entry in entries[:15]:
        publisher = entry.get("source") or {}
        host = urlsplit(publisher.get("href", "")).hostname or ""
        if not any(host == d or host.endswith("." + d) for d in TRUSTED_DOMAINS):
            continue
        link = web_url(entry.get("link"))
        if not link:
            continue
        name = publisher.get("title") or host
        title = entry.get("title", "").removesuffix(" - " + name)
        if title.casefold() == text.casefold():
            return headline(dict(title=title, source=name, link=link))
        if related is None:
            related = link
    if related:
        return unknown("I found related coverage, but it does not establish the full claim.", related)
    return unknown("No matching report found. Try a specific headline with names, place and date.")


def verify_claim(text):
    article = cached_headline(text)
    if article:
        return headline(article)
    query = " ".join(text.casefold().split()).rstrip("?.! ")
    query = query.removeprefix("is it true that ")
    query = re.sub(r"^(what|who)['\u2019]s ", r"\1 is ", query)
    if query.startswith("capital of "):
        query = "what is the " + query
    shape = SHAPE.fullmatch(query)
    if shape:
        correct = (shape["shape"] not in ("flat", "perfect sphere")) != bool(shape["neg"])
        return result("REAL" if correct else "FAKE", 99,
                      "Earth is roughly spherical, with a slight bulge at the equator and flattened poles.",
                      "https://oceanservice.noaa.gov/facts/earth-round.html")
    try:
        relation = RELATION.fullmatch(query)
        if relation:
            return check_relation(relation)
        status = STATUS.fullmatch(query)
        if status:
            return biography(status)
        return news_search(text)
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        logging.warning("Evidence lookup failed (%s)", type(exc).__name__)
        return unknown("The evidence service is unavailable. Please try again shortly.")
