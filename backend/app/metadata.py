import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional
import fitz  # PyMuPDF


# Known tools commonly associated with manual document modification
GRAPHIC_EDITORS = [
    "photoshop",
    "illustrator",
    "canva",
    "gimp",
    "coreldraw",
    "inkscape",
]

ONLINE_EDITORS = [
    "ilovepdf",
    "smallpdf",
    "sejda",
    "pdfescape",
    "pdf24",
    "sodapdf",
]


def parse_pdf_date(date_str: Optional[str]) -> Optional[datetime]:
    """
    Parses a PDF date string such as "D:20260908174402+05'30'" or "D:20260902172521Z"
    into a Python datetime object with UTC normalization.
    """
    if not date_str or not isinstance(date_str, str):
        return None
        
    cleaned = date_str.strip()
    if cleaned.startswith("D:"):
        cleaned = cleaned[2:]
        
    # Match YYYYMMDDHHmmSS
    match = re.match(r"^(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?(\d{2})?", cleaned)
    if not match:
        return None
        
    year = int(match.group(1))
    month = int(match.group(2)) if match.group(2) else 1
    day = int(match.group(3)) if match.group(3) else 1
    hour = int(match.group(4)) if match.group(4) else 0
    minute = int(match.group(5)) if match.group(5) else 0
    second = int(match.group(6)) if match.group(6) else 0
    
    try:
        dt = datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def extract_metadata(file_path: Path) -> Dict[str, Any]:
    """
    Extracts structural metadata from a PDF file using PyMuPDF and analyzes it
    for suspicious indicators (tampering software, date anomalies, stripped metadata).
    
    Returns a structured dictionary containing raw metadata, parsed timestamps,
    and a list of evidence findings.
    """
    path = Path(file_path)
    if not path.exists():
        return {
            "file_type": "UNKNOWN",
            "page_count": 0,
            "raw_metadata": {},
            "findings": [
                {
                    "category": "metadata",
                    "indicator": "file_not_found",
                    "description": f"Target file '{path.name}' does not exist.",
                    "risk_points": 0,
                    "severity": "low",
                }
            ],
            "risk_score_contribution": 0,
        }

    ext = path.suffix.lower()
    
    # Non-PDF files (images)
    if ext in [".jpg", ".jpeg", ".png"]:
        return {
            "file_type": ext.upper().lstrip("."),
            "page_count": 1,
            "raw_metadata": {"format": ext.upper().lstrip(".")},
            "findings": [
                {
                    "category": "metadata",
                    "indicator": "image_format_document",
                    "description": "Document is an image format without standard PDF metadata.",
                    "risk_points": 5,
                    "severity": "low",
                }
            ],
            "risk_score_contribution": 5,
        }

    # Process PDF file
    try:
        doc = fitz.open(str(path))
    except Exception as exc:
        return {
            "file_type": "PDF",
            "page_count": 0,
            "raw_metadata": {},
            "findings": [
                {
                    "category": "metadata",
                    "indicator": "corrupted_or_locked_pdf",
                    "description": f"Unable to open PDF structure: {str(exc)}",
                    "risk_points": 25,
                    "severity": "high",
                }
            ],
            "risk_score_contribution": 25,
        }

    raw_meta = doc.metadata or {}
    page_count = len(doc)
    is_encrypted = doc.is_encrypted
    doc.close()

    findings: List[Dict[str, Any]] = []

    # 1. Analyze Producer and Creator strings
    producer = (raw_meta.get("producer") or "").lower()
    creator = (raw_meta.get("creator") or "").lower()
    combined_software = f"{producer} {creator}"

    # Check for graphic editing software
    for tool in GRAPHIC_EDITORS:
        if tool in combined_software:
            findings.append({
                "category": "metadata",
                "indicator": "graphic_editor_detected",
                "description": f"Document was processed or modified using graphics software ({tool.title()}).",
                "risk_points": 15,
                "severity": "medium",
            })
            break

    # Check for online PDF editors
    for tool in ONLINE_EDITORS:
        if tool in combined_software:
            findings.append({
                "category": "metadata",
                "indicator": "online_editor_detected",
                "description": f"Document was modified using an online PDF utility ({tool}).",
                "risk_points": 10,
                "severity": "medium",
            })
            break

    # 2. Date consistency and anomaly analysis
    creation_raw = raw_meta.get("creationDate")
    mod_raw = raw_meta.get("modDate")
    
    creation_dt = parse_pdf_date(creation_raw)
    mod_dt = parse_pdf_date(mod_raw)

    now_utc = datetime.now(timezone.utc)

    # Check for future dates (with 24h grace period for timezone differences)
    if creation_dt and (creation_dt - now_utc).total_seconds() > 86400:
        findings.append({
            "category": "metadata",
            "indicator": "future_creation_date",
            "description": f"Metadata creation date ({creation_dt.strftime('%Y-%m-%d')}) is in the future.",
            "risk_points": 20,
            "severity": "high",
        })

    if mod_dt and (mod_dt - now_utc).total_seconds() > 86400:
        findings.append({
            "category": "metadata",
            "indicator": "future_mod_date",
            "description": f"Metadata modification date ({mod_dt.strftime('%Y-%m-%d')}) is in the future.",
            "risk_points": 20,
            "severity": "high",
        })

    # Check if modified significantly after creation (> 1 hour)
    if creation_dt and mod_dt:
        diff_seconds = (mod_dt - creation_dt).total_seconds()
        if diff_seconds > 3600:  # More than 1 hour difference
            days_diff = diff_seconds / 86400
            time_desc = f"{days_diff:.1f} days" if days_diff >= 1 else f"{diff_seconds / 3600:.1f} hours"
            findings.append({
                "category": "metadata",
                "indicator": "modified_after_creation",
                "description": f"Document modified {time_desc} after original generation.",
                "risk_points": 10,
                "severity": "medium",
            })

    # 3. Check for completely stripped metadata
    informative_fields = [
        raw_meta.get("author"),
        raw_meta.get("creator"),
        raw_meta.get("producer"),
        raw_meta.get("creationDate"),
    ]
    if all(not f for f in informative_fields):
        findings.append({
            "category": "metadata",
            "indicator": "metadata_stripped",
            "description": "Standard document metadata fields (author, creator, producer, dates) are absent.",
            "risk_points": 10,
            "severity": "medium",
        })

    # 4. Check for encryption
    if is_encrypted:
        findings.append({
            "category": "metadata",
            "indicator": "encrypted_pdf",
            "description": "Document has active security restrictions or encryption flags.",
            "risk_points": 5,
            "severity": "low",
        })

    # Calculate total risk points contributed by metadata
    risk_points = sum(f["risk_points"] for f in findings)

    return {
        "file_type": "PDF",
        "page_count": page_count,
        "raw_metadata": {
            "format": raw_meta.get("format", ""),
            "title": raw_meta.get("title", ""),
            "author": raw_meta.get("author", ""),
            "subject": raw_meta.get("subject", ""),
            "creator": raw_meta.get("creator", ""),
            "producer": raw_meta.get("producer", ""),
            "creation_date": creation_dt.isoformat() if creation_dt else creation_raw,
            "modification_date": mod_dt.isoformat() if mod_dt else mod_raw,
            "is_encrypted": is_encrypted,
        },
        "findings": findings,
        "risk_score_contribution": risk_points,
    }
