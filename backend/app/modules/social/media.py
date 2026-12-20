import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app import storage
from app.db import get_db
from app.deps import current_user
from app.models import User
from app.modules.social.models import Media
from app.modules.social.router import media_shape
from app.security import rate_limit

router = APIRouter(prefix="/media", tags=["media"])

MB = 1024 * 1024
TYPES = {  # extension: (mime type, kind, size limit)
    "jpg": ("image/jpeg", "image", 5 * MB),
    "png": ("image/png", "image", 5 * MB),
    "webp": ("image/webp", "image", 5 * MB),
    "mp4": ("video/mp4", "video", 25 * MB),
    "pdf": ("application/pdf", "document", 5 * MB),
}


def sniff(head: bytes) -> str | None:
    """Decide the type from the file's own bytes, never from its name (FR-SOC-8)."""
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head[4:8] == b"ftyp":
        return "mp4"
    if head.startswith(b"%PDF-"):
        return "pdf"
    return None


@router.post("", status_code=201, dependencies=[Depends(rate_limit(20))])
def upload_media(
    file: UploadFile, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    head = file.file.read(16)
    extension = sniff(head)
    if extension is None:
        raise HTTPException(415, "Only JPG, PNG, WebP, MP4 or PDF files.")
    mime, kind, limit = TYPES[extension]
    data = head + file.file.read(limit)
    if len(data) > limit:
        raise HTTPException(413, f"This file is too large (max {limit // MB} MB).")
    key = f"{uuid.uuid4().hex}.{extension}"
    storage.save(key, data)
    media = Media(
        owner_id=user.id, kind=kind, mime_type=mime, size_bytes=len(data), storage_key=key
    )
    db.add(media)
    db.commit()
    return media_shape(media)


@router.get("/files/{key}")
def get_file(key: str):
    path = storage.path(key)
    extension = key.rsplit(".", 1)[-1]
    # Documents are evidence for verification, so they are never served publicly.
    if path is None or extension not in TYPES or TYPES[extension][1] == "document":
        raise HTTPException(404, "No such file.")
    return FileResponse(
        path, media_type=TYPES[extension][0], headers={"X-Content-Type-Options": "nosniff"}
    )
