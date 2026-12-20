"""Where uploaded files live. Swap this file to move to object storage."""

import os
from pathlib import Path

ROOT = Path(os.environ.get("UPLOAD_DIR", "uploads"))


def save(key: str, data: bytes) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / key).write_bytes(data)


def path(key: str) -> Path | None:
    candidate = (ROOT / key).resolve()
    return candidate if candidate.parent == ROOT.resolve() and candidate.is_file() else None
