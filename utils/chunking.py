import re
from typing import List

def _split_paragraphs(text: str) -> List[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text or "") if p.strip()]
    if paragraphs:
        return paragraphs
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text or "") if s.strip()]


def chunk_text(text: str, max_chars: int = 700) -> List[str]:
    """Chunk long content into small sections suitable for downstream use."""
    if not text:
        return []
    paragraphs = _split_paragraphs(text)
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(para) > max_chars:
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", para) if s.strip()]
            for sentence in sentences:
                if len(current) + len(sentence) + 1 <= max_chars:
                    current = f"{current} {sentence}".strip()
                else:
                    if current:
                        chunks.append(current)
                    current = sentence
            continue
        if len(current) + len(para) + 1 <= max_chars:
            current = f"{current} {para}".strip()
        else:
            if current:
                chunks.append(current)
            current = para
    if current:
        chunks.append(current)
    return chunks
