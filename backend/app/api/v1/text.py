from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.text import TextStats, analyze_text

router = APIRouter(prefix="/text", tags=["text"])


class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10_000, pattern=r"\S")


@router.post("/analyze")
def analyze(payload: TextRequest) -> TextStats:
    """Статистика текста и пять самых частых слов."""
    return analyze_text(payload.text)
