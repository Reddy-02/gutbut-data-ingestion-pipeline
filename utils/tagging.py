import re
from collections import Counter
from typing import List
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

CURATED_TOPICS = {
    "ai": "AI",
    "artificial intelligence": "AI",
    "machine learning": "machine learning",
    "deep learning": "deep learning",
    "nlp": "NLP",
    "llm": "LLM",
    "health": "healthcare",
    "clinical": "healthcare",
    "pubmed": "research",
    "study": "research",
    "dataset": "data",
    "scraping": "data scraping",
    "transcript": "youtube",
}

def extract_topics(text: str, top_n: int = 5) -> List[str]:
    if not text:
        return []
    lowered = text.lower()
    topics: List[str] = []
    for needle, topic in CURATED_TOPICS.items():
        if needle in lowered and topic not in topics:
            topics.append(topic)
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9\-]{2,}", lowered)
    filtered = [
        t
        for t in tokens
        if t not in ENGLISH_STOP_WORDS and not t.isnumeric() and len(t) > 2
    ]
    for token, _ in Counter(filtered).most_common(top_n * 2):
        if token not in topics:
            topics.append(token)
        if len(topics) >= top_n:
            break
        
    return topics[:top_n]
