from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from langdetect import LangDetectException, detect

from utils.chunking import chunk_text
from utils.tagging import extract_topics


def _get_meta(soup: BeautifulSoup, *attrs: tuple) -> str:
    for attr in attrs:
        tag = soup.find("meta", attrs=attr)
        if tag and tag.get("content"):
            return tag.get("content").strip()
    return ""

def _infer_region(url: str, locale: str) -> str:
    locale_map = {
        "en_us": "US",
        "en_gb": "UK",
        "en_in": "IN",
    }
    if locale and locale.lower() in locale_map:
        return locale_map[locale.lower()]
    domain = urlparse(url).netloc.lower()
    if domain.endswith(".in"):
        return "IN"
    if domain.endswith(".uk"):
        return "UK"
    return ""

def scrape_blog(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for noisy in soup(["script", "style", "nav", "header", "footer", "aside", "noscript", "form"]):
        noisy.decompose()
    article_node = soup.find("article") or soup.find("main") or soup.body
    paragraphs = article_node.find_all("p") if article_node else []
    content = "\n\n".join(p.get_text(" ", strip=True) for p in paragraphs if p.get_text(strip=True))

    title = _get_meta(soup, {"property": "og:title"})
    if not title and soup.title:
        title = soup.title.get_text(strip=True)

    description = _get_meta(
        soup,
        {"name": "description"},
        {"property": "og:description"},
    )
    author = _get_meta(
        soup,
        {"name": "author"},
        {"property": "article:author"},
    )
    published_date = _get_meta(
        soup,
        {"property": "article:published_time"},
        {"name": "pubdate"},
        {"name": "publishdate"},
        {"itemprop": "datePublished"},
    )

    language = "unknown"
    html_lang = (soup.html.get("lang") if soup.html else "") or ""
    if html_lang:
        language = html_lang.split("-")[0].lower()
    else:
        try:
            language = detect((title + " " + description + " " + content)[:4000])
        except LangDetectException:
            language = "unknown"

    locale = _get_meta(soup, {"property": "og:locale"})
    region = _infer_region(url, locale)
    text_for_tags = " ".join([title, description, content])
    tags = extract_topics(text_for_tags)
    chunks = chunk_text(content or description or title)

    return {
        "source_url": url,
        "source_type": "blog",
        "author": author,
        "published_date": published_date,
        "language": language,
        "region": region,
        "topic_tags": tags,
        "content_chunks": chunks,
        "_signals": {
            "page_title": title,
            "description": description,
            "citation_count": (content or "").count("[") + (content or "").lower().count("et al"),
        },
    }