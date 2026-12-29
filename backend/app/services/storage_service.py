from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
import re

from fastapi import HTTPException


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "uploads" / "diagnosis"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_STORAGE_FILE_SIZE = 15 * 1024 * 1024


def resolve_image_path(relative_path: str) -> Path:

    root = UPLOAD_DIR.resolve()
    path = (root / relative_path).resolve()

    if not path.is_relative_to(root):
        raise HTTPException(
            status_code=400,
            detail="Invalid image path."
        )

    return path


def save_diagnosis_image(
    image_bytes: bytes,
    user_id: int
) -> dict:

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Image data is empty."
        )

    if len(image_bytes) > MAX_STORAGE_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Processed image is too large."
        )

    if not isinstance(user_id, int) or user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID."
        )

    now = datetime.now(timezone.utc)

    relative_directory = (
        Path(str(user_id))
        / str(now.year)
        / f"{now.month:02d}"
    )

    filename = f"{uuid4().hex}.jpg"

    relative_path = relative_directory / filename

    file_path = resolve_image_path(
        relative_path.as_posix()
    )

    try:
        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with file_path.open("xb") as file:
            file.write(image_bytes)

    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to store the image."
        ) from exc

    return {
        "filename": filename,
        "image_path": relative_path.as_posix(),
        "file_size_bytes": len(image_bytes),
        "created_at": now.isoformat()
    }


def get_owned_image_path(
    relative_path: str,
    user_id: int
) -> Path:

    pattern = (
        rf"{user_id}/\d{{4}}/\d{{2}}/"
        r"[a-f0-9]{32}\.jpg"
    )

    if not re.fullmatch(pattern, relative_path):
        raise HTTPException(
            status_code=404,
            detail="Image not found."
        )

    path = resolve_image_path(relative_path)

    user_directory = (
        UPLOAD_DIR / str(user_id)
    ).resolve()

    if not path.is_relative_to(user_directory):
        raise HTTPException(
            status_code=404,
            detail="Image not found."
        )

    if not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image not found."
        )

    return path


def delete_diagnosis_image(
    relative_path: str,
    user_id: int
) -> bool:

    path = get_owned_image_path(
        relative_path,
        user_id
    )

    try:
        path.unlink()
        return True

    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete the image."
        ) from exc