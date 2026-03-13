from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup
from youtube_transcript_api import YouTubeTranscriptApi

from utils.chunking import chunk_text
from utils.tagging import extract_topics


def _extract_video_id(url: str) -> str:
    parsed = urlparse(url)
    if parsed.netloc in ("youtu.be", "www.youtu.be"):
        return parsed.path.lstrip("/")
    query = parse_qs(parsed.query)
    return query.get("v", [""])[0]

def _fetch_watch_metadata(url: str) -> dict:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    def meta_value(name=None, prop=None, itemprop=None):
        attrs = {}
        if name:
            attrs["name"] = name
        if prop:
            attrs["property"] = prop
        if itemprop:
            attrs["itemprop"] = itemprop
        tag = soup.find("meta", attrs=attrs)
        return tag.get("content", "").strip() if tag else ""

    title = meta_value(prop="og:title")
    description = meta_value(name="description") or meta_value(prop="og:description")
    author = meta_value(name="author") or meta_value(itemprop="author")
    published_date = meta_value(itemprop="datePublished")
    html_lang = (soup.html.get("lang") if soup.html else "") or ""
    language = html_lang.split("-")[0].lower() if html_lang else "unknown"
    locale = meta_value(prop="og:locale")
    region = ""
    if "_" in locale:
        region = locale.split("_")[-1].upper()

    return {
        "title": title,
        "description": description,
        "author": author,
        "published_date": published_date,
        "language": language,
        "region": region,
    }

def scrape_youtube(url):
    video_id = _extract_video_id(url)
    if not video_id:
        raise ValueError(f"Could not extract video id from URL: {url}")
    metadata = _fetch_watch_metadata(url)
    transcript_text = ""
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])
        transcript_text = " ".join(t["text"] for t in transcript)
    except Exception:
        transcript_text = metadata["description"]
    if not metadata["author"]:
        noembed = requests.get(
            "https://noembed.com/embed",
            params={"url": url},
            timeout=20,
        )
        if noembed.ok:
            payload = noembed.json()
            metadata["author"] = payload.get("author_name", "")
            metadata["title"] = metadata["title"] or payload.get("title", "")
    merged_text = " ".join([metadata["title"], metadata["description"], transcript_text])

    return {
        "source_url": url,
        "source_type": "youtube",
        "author": metadata["author"],
        "published_date": metadata["published_date"],
        "language": metadata["language"],
        "region": metadata["region"],
        "topic_tags": extract_topics(merged_text),
        "content_chunks": chunk_text(transcript_text or metadata["description"] or metadata["title"]),
        "_signals": {
            "page_title": metadata["title"],
            "description": metadata["description"],
            "citation_count": metadata["description"].count("http"),
        },
    }