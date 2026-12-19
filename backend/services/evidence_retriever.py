# backend/services/evidence_retriever.py
import os
import requests
from urllib.parse import quote_plus
from bs4 import BeautifulSoup
import time

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
GNEWS_KEY = os.getenv("GNEWS_API_KEY", "")
REQUEST_TIMEOUT = 7

def serpapi_search(query, num=5):
    if not SERPAPI_KEY:
        return []
    url = "https://serpapi.com/search.json"
    params = {"engine": "google", "q": query, "api_key": SERPAPI_KEY, "num": num}
    try:
        r = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        data = r.json()
        results = []
        for item in data.get("organic_results", [])[:num]:
            link = item.get("link") or item.get("url")
            snippet = item.get("snippet") or item.get("snippet_highlighted_words") or ""
            results.append({"url": link, "snippet": snippet})
        return results
    except Exception:
        return []

def gnews_search(query, max=6):
    if not GNEWS_KEY:
        return []
    url = f"https://gnews.io/api/v4/search?q={quote_plus(query)}&lang=en&max={max}&apikey={GNEWS_KEY}"
    try:
        r = requests.get(url, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        j = r.json()
        res = []
        for a in j.get("articles", []):
            res.append({"url": a.get("url"), "snippet": a.get("description") or a.get("title") or ""})
        return res
    except Exception:
        return []

def google_simple_scrape(query, num=6):
    # Naive Google search fallback (may fail when blocked). Keep minimal.
    url = f"https://www.google.com/search?q={quote_plus(query)}&num={num}"
    headers = {"User-Agent": "Mozilla/5.0 (compatible)"}
    try:
        r = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        results = []
        for a in soup.select("a"):
            href = a.get("href", "")
            if href.startswith("/url?q="):
                link = href.split("/url?q=")[1].split("&")[0]
                snippet_tag = a.find_parent("div")
                snippet = ""
                if snippet_tag:
                    snippet = snippet_tag.get_text(separator=" ", strip=True)[:300]
                results.append({"url": link, "snippet": snippet})
        return results[:num]
    except Exception:
        return []

def fetch_evidence_for_queries(queries):
    """
    For each query, attempt SerpAPI -> GNews -> Google-scrape
    Return list of dicts: { query, findings: [ {url, snippet} ] }
    """
    out = []
    for q in queries:
        items = serpapi_search(q, num=6)
        if not items:
            items = gnews_search(q, max=6)
        if not items:
            items = google_simple_scrape(q, num=6)
        out.append({"query": q, "results": items})
        time.sleep(0.2)
    return out
