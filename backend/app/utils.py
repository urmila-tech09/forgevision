import re
import os
from pathlib import Path
from fastapi import HTTPException, UploadFile

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB
CHUNK_SIZE = 1024 * 1024  # 1 MB chunk


def sanitize_filename(filename: str) -> str:
    """
    Sanitizes an uploaded filename to prevent directory traversal and filesystem attacks.
    Removes leading paths, replaces spaces and suspicious characters with underscores.
    """
    if not filename:
        return "unnamed_document"
    
    # Extract only the base name (strip any directory parts)
    base_name = Path(filename).name
    
    # Replace non-alphanumeric (except dot, dash, underscore) with an underscore
    cleaned = re.sub(r"[^a-zA-Z0-9.\-_]", "_", base_name)
    
    # Collapse multiple consecutive underscores
    cleaned = re.sub(r"_+", "_", cleaned).strip("._")
    
    if not cleaned:
        return "unnamed_document"
    
    return cleaned


def validate_file_extension(filename: str) -> str:
    """
    Validates that the file has an allowed extension.
    Returns the lowercased extension or raises HTTPException(400).
    """
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed_str = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed types: {allowed_str}"
        )
    return ext


async def save_uploaded_file(upload_file: UploadFile, target_dir: Path) -> Path:
    """
    Safely saves an uploaded file to the target directory.
    Enforces maximum file size during chunked reading to prevent memory exhaustion.
    """
    target_dir.mkdir(parents=True, exist_ok=True)
    
    safe_name = sanitize_filename(upload_file.filename)
    validate_file_extension(safe_name)
    
    target_path = target_dir / safe_name
    
    total_bytes = 0
    with open(target_path, "wb") as buffer:
        while True:
            chunk = await upload_file.read(CHUNK_SIZE)
            if not chunk:
                break
            total_bytes += len(chunk)
            if total_bytes > MAX_FILE_SIZE_BYTES:
                # Clean up the partially written file before raising
                buffer.close()
                if target_path.exists():
                    target_path.unlink()
                raise HTTPException(
                    status_code=413,
                    detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB"
                )
            buffer.write(chunk)
            
    if total_bytes == 0:
        if target_path.exists():
            target_path.unlink()
        raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes)")
        
    return target_path
