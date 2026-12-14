from fastapi import APIRouter

from app.api.v1 import documents, text

router = APIRouter()
router.include_router(text.router)
router.include_router(documents.router)


@router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
