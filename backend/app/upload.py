from fastapi import APIRouter, UploadFile, File
from pathlib import Path

from app.extraction import extract_text


router = APIRouter()


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    file_path = UPLOAD_DIR / file.filename

    contents = await file.read()

    with open(file_path, "wb") as f:
        f.write(contents)

    extracted_text = extract_text(file_path)

    return {
        "filename": file.filename,
        "message": "Document uploaded successfully",
        "extracted_text": extracted_text
    }