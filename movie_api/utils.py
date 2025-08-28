import os
import uuid
from fastapi import UploadFile
from fastapi import Request

UPLOAD_DIR = "static/uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_image(file: UploadFile) -> str:
    ext = file.filename.split(".")[-1]  # type: ignore
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    with open(filepath, "wb") as buffer:
        buffer.write(file.file.read())

    return filename


def get_image_url(request: Request, filename: str) -> str:
    return f"{request.base_url}static/uploads/{filename}"
