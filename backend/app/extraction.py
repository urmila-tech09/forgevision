from pathlib import Path
from typing import Dict, Any, List, Union
import fitz  # PyMuPDF


def extract_text(file_path: Union[str, Path]) -> str:
    """
    Extracts all plain text from a PDF or supported document.
    Maintains full backward-compatibility with existing application code.
    """
    path = Path(file_path)
    if not path.exists():
        return ""

    try:
        document = fitz.open(str(path))
        text = ""
        for page in document:
            text += page.get_text()
        document.close()
        return text
    except Exception:
        return ""


def extract_text_details(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Extracts rich text details page-by-page from a document (PDF or image).
    Returns structured page content, word counts, and extraction diagnostics.
    """
    path = Path(file_path)
    if not path.exists():
        return {
            "full_text": "",
            "page_count": 0,
            "pages": [],
            "has_text": False,
            "is_image": False,
            "char_count": 0,
            "word_count": 0,
        }

    ext = path.suffix.lower()
    is_image = ext in [".jpg", ".jpeg", ".png"]

    try:
        document = fitz.open(str(path))
    except Exception as exc:
        return {
            "full_text": "",
            "page_count": 0,
            "pages": [],
            "has_text": False,
            "is_image": is_image,
            "char_count": 0,
            "word_count": 0,
            "error": str(exc),
        }

    pages_data: List[Dict[str, Any]] = []
    full_text_parts: List[str] = []

    for idx, page in enumerate(document):
        page_text = page.get_text()
        full_text_parts.append(page_text)
        words = [w for w in page_text.split() if w.strip()]
        pages_data.append({
            "page_number": idx + 1,
            "text": page_text,
            "char_count": len(page_text),
            "word_count": len(words),
        })

    document.close()

    combined_text = "".join(full_text_parts)
    all_words = [w for w in combined_text.split() if w.strip()]

    return {
        "full_text": combined_text,
        "page_count": len(pages_data),
        "pages": pages_data,
        "has_text": len(combined_text.strip()) > 0,
        "is_image": is_image,
        "char_count": len(combined_text),
        "word_count": len(all_words),
    }