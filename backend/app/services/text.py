import re
from collections import Counter

from pydantic import BaseModel


class TextStats(BaseModel):
    characters: int
    words: int
    unique_words: int
    top_words: dict[str, int]


def analyze_text(text: str) -> TextStats:
    """Считаем слова без учёта регистра, сохраняя дефисы внутри слов."""
    words = re.findall(r"[^\W_]+(?:-[^\W_]+)*", text.casefold())
    counts = Counter(words)
    return TextStats(
        characters=len(text),
        words=len(words),
        unique_words=len(counts),
        top_words=dict(counts.most_common(5)),
    )
