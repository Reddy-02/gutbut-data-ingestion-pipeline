from datetime import datetime, timezone
from typing import Dict, Union
from urllib.parse import urlparse

TRUSTED_DOMAINS = {
    "pubmed.ncbi.nlm.nih.gov": 0.95,
    "ncbi.nlm.nih.gov": 0.95,
    "www.youtube.com": 0.7,
    "youtube.com": 0.7,
    "youtu.be": 0.7,
    "machinelearningmastery.com": 0.75,
    "www.analyticsvidhya.com": 0.72,
}
def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))
def _parse_date(date_str: str):
    if not date_str:
        return None
    normalized = date_str.strip().replace("Z", "+00:00")
    for fmt in (
        None,
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S",
    ):
        try:
            if fmt is None:
                dt = datetime.fromisoformat(normalized)
            else:
                dt = datetime.strptime(normalized, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    return None
def _author_score(item: Dict) -> float:
    author = (item.get("author") or "").strip().lower()
    if not author:
        return 0.25
    suspicious = ("admin", "guest", "staff", "anonymous")
    if any(tag in author for tag in suspicious):
        base = 0.35
    else:
        base = 0.68
    source_type = item.get("source_type", "")
    if source_type == "pubmed":
        base += 0.2
    elif source_type == "youtube":
        base += 0.02
    # Multiple authors are averaged implicitly by awarding a small bonus.
    if "," in author:
        base += 0.05

    return _clamp(base)

def _citation_score(item: Dict) -> float:
    signals = item.get("_signals", {})
    explicit = signals.get("citation_count")
    if isinstance(explicit, (int, float)):
        return _clamp(float(explicit) / 20.0)

    combined_text = " ".join(item.get("content_chunks", [])).lower()
    approx = combined_text.count("[") + combined_text.count(" et al")
    if item.get("source_type") == "pubmed":
        approx += 6
    return _clamp(approx / 20.0)

def _domain_authority_score(item: Dict) -> float:
    url = item.get("source_url", "")
    domain = urlparse(url).netloc.lower()
    if domain in TRUSTED_DOMAINS:
        return TRUSTED_DOMAINS[domain]
    if ".edu" in domain or ".gov" in domain:
        return 0.85
    return 0.55

def _recency_score(item: Dict) -> float:
    dt = _parse_date(item.get("published_date", ""))
    if not dt:
        return 0.35
    age_days = (datetime.now(timezone.utc) - dt).days
    if age_days <= 30:
        return 1.0
    if age_days <= 180:
        return 0.85
    if age_days <= 365:
        return 0.75
    if age_days <= 3 * 365:
        return 0.55
    return 0.3

def _medical_disclaimer_score(item: Dict) -> float:
    text = " ".join(item.get("content_chunks", [])).lower()
    if item.get("source_type") == "pubmed":
        return 0.9

    disclaimer_markers = (
        "medical advice",
        "consult your doctor",
        "consult a physician",
        "for educational purposes",
        "not a substitute",
        "healthcare professional",
    )
    if any(marker in text for marker in disclaimer_markers):
        return 1.0
    return 0.4

def _abuse_penalty(item: Dict) -> float:
    penalty = 0.0
    text = " ".join(item.get("content_chunks", [])).lower()
    domain = urlparse(item.get("source_url", "")).netloc.lower()
    author = (item.get("author") or "").lower()

    # Fake or generic author signal.
    if not author or any(k in author for k in ("admin", "guest", "anonymous")):
        penalty += 0.08

    # SEO spam signals.
    if any(k in domain for k in ("seo", "viral", "clickbait", "marketing")):
        penalty += 0.08
    if text.count("buy now") > 1 or text.count("subscribe") > 8:
        penalty += 0.05

    # Misleading medical content without disclaimer.
    medical_terms = ("treatment", "disease", "symptom", "patient", "clinical")
    if any(term in text for term in medical_terms):
        if _medical_disclaimer_score(item) < 0.8 and item.get("source_type") != "pubmed":
            penalty += 0.1

    # Missing critical metadata.
    if not item.get("published_date"):
        penalty += 0.05
    if not item.get("author"):
        penalty += 0.05

    return _clamp(penalty, 0.0, 0.35)

def calculate_trust_details(item_or_source: Union[Dict, str]) -> Dict[str, float]:
    if isinstance(item_or_source, str):
        item = {
            "source_type": item_or_source,
            "source_url": "",
            "author": "",
            "published_date": "",
            "content_chunks": [],
            "_signals": {},
        }
    else:
        item = item_or_source
    details = {
        "author_credibility": _author_score(item),
        "citation_count": _citation_score(item),
        "domain_authority": _domain_authority_score(item),
        "recency": _recency_score(item),
        "medical_disclaimer_presence": _medical_disclaimer_score(item),
    }
    return details

def calculate_trust_score(item_or_source: Union[Dict, str]) -> float:
    details = calculate_trust_details(item_or_source)
    weighted = (
        0.25 * details["author_credibility"]
        + 0.20 * details["citation_count"]
        + 0.20 * details["domain_authority"]
        + 0.20 * details["recency"]
        + 0.15 * details["medical_disclaimer_presence"]
    )
    item = item_or_source if isinstance(item_or_source, dict) else {"content_chunks": []}
    final_score = weighted - _abuse_penalty(item)
    return round(_clamp(final_score), 2)