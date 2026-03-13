import json
from pathlib import Path
from scraper.blog_scraper import scrape_blog
from scraper.youtube_scraper import scrape_youtube
from scraper.pubmed_scraper import scrape_pubmed
from scoring.trust_score import calculate_trust_score

blog_urls = [
"https://machinelearningmastery.com/what-is-machine-learning/",
"https://machinelearningmastery.com/what-is-deep-learning/",
"https://machinelearningmastery.com/types-of-learning-in-machine-learning/"
]

youtube_urls = [
"https://www.youtube.com/watch?v=aircAruvnKk",
"https://www.youtube.com/watch?v=ukzFI9rgwfU"
]

pubmed_id = "31452104"
OUTPUT_DIR = Path("data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA_FIELDS = [
    "source_url",
    "source_type",
    "author",
    "published_date",
    "language",
    "region",
    "topic_tags",
    "trust_score",
    "content_chunks",
]

def normalize_item(item):
    normalized = {
        "source_url": item.get("source_url", ""),
        "source_type": item.get("source_type", ""),
        "author": item.get("author", ""),
        "published_date": item.get("published_date", ""),
        "language": item.get("language", "unknown"),
        "region": item.get("region", ""),
        "topic_tags": item.get("topic_tags", [])[:5],
        "trust_score": calculate_trust_score(item),
        "content_chunks": item.get("content_chunks", []),
    }
    return {key: normalized[key] for key in SCHEMA_FIELDS}

def scrape_with_fallback(scraper_fn, identifier, source_type):
    try:
        print(f"Scraping {source_type}:", identifier)
        item = scraper_fn(identifier)
        normalized = normalize_item(item)
        print(f"{source_type} scraped successfully")
        return normalized
    except Exception as exc:
        print(f"{source_type} scraping failed:", exc)
        fallback = {
            "source_url": identifier,
            "source_type": source_type,
            "author": "",
            "published_date": "",
            "language": "unknown",
            "region": "",
            "topic_tags": ["scraping", "fallback"],
            "content_chunks": [f"Scrape fallback due to error: {exc}"],
            "_signals": {"citation_count": 0},
        }
        return normalize_item(fallback)

blogs = [scrape_with_fallback(scrape_blog, url, "blog") for url in blog_urls]
youtube = [scrape_with_fallback(scrape_youtube, url, "youtube") for url in youtube_urls]
pubmed = [scrape_with_fallback(scrape_pubmed, pubmed_id, "pubmed")]
combined = blogs + youtube + pubmed
print("Total items scraped:", len(combined))
with open(OUTPUT_DIR / "blogs.json", "w", encoding="utf-8") as f:
    json.dump(blogs, f, indent=4, ensure_ascii=False)
with open(OUTPUT_DIR / "youtube.json", "w", encoding="utf-8") as f:
    json.dump(youtube, f, indent=4, ensure_ascii=False)
with open(OUTPUT_DIR / "pubmed.json", "w", encoding="utf-8") as f:
    json.dump(pubmed, f, indent=4, ensure_ascii=False)
with open(OUTPUT_DIR / "combined_dataset.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, indent=4, ensure_ascii=False)

print("Dataset saved")