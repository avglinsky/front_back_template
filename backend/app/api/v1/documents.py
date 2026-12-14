from hashlib import file_digest
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

router = APIRouter(prefix="/documents", tags=["documents"])

MAX_FILES = 5
MAX_BYTES = 10 * 1024 * 1024
EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


class DocumentInfo(BaseModel):
    name: str
    size_bytes: int
    sha256: str


@router.post("/upload")
def upload(
    files: Annotated[list[UploadFile], File(description="TXT, MD, PDF, DOCX")],
) -> list[DocumentInfo]:
    """Вернуть размер и SHA-256 каждого документа без постоянного хранения."""
    if len(files) > MAX_FILES:
        raise HTTPException(422, f"Можно отправить до {MAX_FILES} файлов.")

    result = []
    for file in files:
        name = Path((file.filename or "").replace("\\", "/")).name
        if Path(name).suffix.lower() not in EXTENSIONS:
            raise HTTPException(415, f"Неподдерживаемый формат файла «{name}».")
        if not file.size:
            raise HTTPException(422, f"Файл «{name}» пуст.")
        if file.size > MAX_BYTES:
            raise HTTPException(413, f"Файл «{name}» больше 10 МБ.")
        result.append(
            DocumentInfo(
                name=name,
                size_bytes=file.size,
                sha256=file_digest(file.file, "sha256").hexdigest(),
            )
        )
    return result
