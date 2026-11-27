import os
import re
import uuid
import io
from typing import Tuple, Optional
from PIL import Image

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "20"))
MAX_FILE_SIZE = MAX_UPLOAD_SIZE_MB * 1024 * 1024

ALLOWED_IMAGE_MIMES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".webm", ".flac"}
ALLOWED_DOC_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
    ".csv", ".txt", ".md", ".json", ".xml", ".html", ".htm",
    ".py", ".js", ".jsx", ".ts", ".tsx", ".css", ".java",
    ".c", ".cpp", ".cs", ".go", ".rs", ".sql", ".sh", ".bash", ".log"
}

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and unsafe characters."""
    base = os.path.basename(filename)
    clean = re.sub(r'[^a-zA-Z0-9_.-]', '_', base)
    return clean or "upload"

def validate_and_save_image(filename: str, content_bytes: bytes, mime_type: str = "") -> Tuple[str, str, int]:
    """
    Validates image bytes, dimensions, and saves securely.
    Returns: (stored_filename, relative_path, file_size)
    """
    if len(content_bytes) > MAX_FILE_SIZE:
        raise ValueError(f"File size exceeds maximum allowed size of {MAX_UPLOAD_SIZE_MB}MB")

    try:
        img = Image.open(io.BytesIO(content_bytes))
        img.verify()
        img = Image.open(io.BytesIO(content_bytes))
        img_format = (img.format or "").upper()
    except Exception as e:
        raise ValueError(f"Corrupted or invalid image file: {e}")

    format_to_ext = {
        "JPEG": ".jpg",
        "JPG": ".jpg",
        "PNG": ".png",
        "WEBP": ".webp"
    }

    if img_format not in format_to_ext:
        raise ValueError(f"Unsupported image format: '{img_format}'. Supported formats are JPG, JPEG, PNG, WEBP.")

    ext = format_to_ext[img_format]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    target_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(target_path, "wb") as f:
        f.write(content_bytes)

    return unique_name, f"/uploads/{unique_name}", len(content_bytes)

def validate_and_save_media_or_doc(filename: str, content_bytes: bytes, mime_type: str = "") -> Tuple[str, str, int, str]:
    """
    Validates images, audio files, and documents securely.
    Returns: (stored_filename, relative_path, file_size, category)
    where category is 'image', 'audio', or 'document'.
    """
    if len(content_bytes) > MAX_FILE_SIZE:
        raise ValueError(f"File size exceeds maximum allowed size of {MAX_UPLOAD_SIZE_MB}MB")

    clean_name = sanitize_filename(filename)
    ext = os.path.splitext(clean_name)[1].lower()

    if ext in ALLOWED_IMAGE_EXTENSIONS:
        stored_name, rel_path, size = validate_and_save_image(clean_name, content_bytes, mime_type)
        return stored_name, rel_path, size, "image"

    elif ext in ALLOWED_AUDIO_EXTENSIONS:
        unique_name = f"audio_{uuid.uuid4().hex}{ext}"
        target_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(target_path, "wb") as f:
            f.write(content_bytes)
        return unique_name, f"/uploads/{unique_name}", len(content_bytes), "audio"

    elif ext in ALLOWED_DOC_EXTENSIONS:
        unique_name = f"doc_{uuid.uuid4().hex}_{clean_name}"
        target_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(target_path, "wb") as f:
            f.write(content_bytes)
        return unique_name, f"/uploads/{unique_name}", len(content_bytes), "document"

    else:
        raise ValueError(f"Unsupported file type: '{ext}'. Allowed files are images, documents (PDF, DOCX, PPTX, XLSX, CSV, code, text), and audio (MP3, WAV, M4A, OGG).")
