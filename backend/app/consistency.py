import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional


MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9,
    "oct": 10, "nov": 11, "dec": 12
}

NON_NAME_WORDS = {
    "certificate", "participation", "degree", "diploma", "internship", "experience",
    "final", "copy", "original", "scan", "doc", "document", "pdf", "file", "verified",
    "official", "marksheet", "transcript", "test", "adobe", "hackathon", "sample"
}


def parse_text_date_to_datetime(date_str: Optional[str]) -> Optional[datetime]:
    """
    Parses natural language date strings from certificate text into datetime objects.
    Examples: '7th September, 2026', 'September 7, 2026', '2026-09-07', '07/09/2026'.
    """
    if not date_str or not isinstance(date_str, str):
        return None

    cleaned = date_str.strip().lower()

    # Pattern: '7th September, 2026' or '7 September 2026'
    m1 = re.match(r"^(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]+),?\s+(\d{4})$", cleaned)
    if m1 and m1.group(2) in MONTHS:
        try:
            return datetime(int(m1.group(3)), MONTHS[m1.group(2)], int(m1.group(1)))
        except ValueError:
            pass

    # Pattern: 'September 7, 2026'
    m2 = re.match(r"^([a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})$", cleaned)
    if m2 and m2.group(1) in MONTHS:
        try:
            return datetime(int(m2.group(3)), MONTHS[m2.group(1)], int(m2.group(2)))
        except ValueError:
            pass

    # Pattern: 'YYYY-MM-DD'
    m3 = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", cleaned)
    if m3:
        try:
            return datetime(int(m3.group(1)), int(m3.group(2)), int(m3.group(3)))
        except ValueError:
            pass

    # Pattern: 'DD/MM/YYYY'
    m4 = re.match(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$", cleaned)
    if m4:
        try:
            return datetime(int(m4.group(3)), int(m4.group(2)), int(m4.group(1)))
        except ValueError:
            pass

    return None


def extract_potential_names_from_filename(filename: str) -> List[str]:
    """
    Extracts candidate name tokens from a filename, filtering out common document words.
    Example: 'Urmila_Sharma_-_Participation_Certificate.pdf' -> ['urmila', 'sharma']
    """
    stem = Path(filename).stem
    tokens = re.split(r"[_\s\-.]+", stem.lower())
    name_tokens = [t for t in tokens if len(t) >= 3 and t not in NON_NAME_WORDS and not t.isdigit()]
    return name_tokens


def check_marksheet_arithmetic(text: str) -> List[Dict[str, Any]]:
    """
    Checks for arithmetic inconsistencies in marksheets (obtained > total, percentage discrepancies).
    Supports both fraction format ('450 / 500') and separate field lines ('Marks Obtained: 450', 'Total Marks: 500').
    """
    findings: List[Dict[str, Any]] = []
    obtained: Optional[float] = None
    total: Optional[float] = None

    # Check 1: Fraction format (e.g. 450 / 500 or 450 out of 500)
    frac_match = re.search(
        r"(?:marks\s*obtained|obtained\s*marks|marks)?\s*[:=-]?\s*(\d{1,4})\s*(?:/|out of)\s*(\d{1,4})",
        text,
        re.IGNORECASE,
    )
    if frac_match:
        obtained = float(frac_match.group(1))
        total = float(frac_match.group(2))
    else:
        # Check 2: Separate field lines
        obt_match = re.search(
            r"(?:marks\s*obtained|obtained\s*marks|secured\s*marks)\s*[:=-]?\s*(\d{1,4})",
            text,
            re.IGNORECASE,
        )
        tot_match = re.search(
            r"(?:total\s*marks|maximum\s*marks|max\s*marks)\s*[:=-]?\s*(\d{1,4})",
            text,
            re.IGNORECASE,
        )
        if obt_match and tot_match:
            obtained = float(obt_match.group(1))
            total = float(tot_match.group(1))

    if obtained is not None and total is not None and total > 0:
        if obtained > total:
            findings.append({
                "category": "consistency",
                "indicator": "impossible_marks_value",
                "description": f"Marks obtained ({int(obtained)}) exceeds maximum total marks ({int(total)}).",
                "risk_points": 25,
                "severity": "high",
            })
        else:
            pct_match = re.search(r"(\d{1,3}(?:\.\d{1,2})?)\s*%", text)
            if pct_match:
                stated_pct = float(pct_match.group(1))
                calc_pct = (obtained / total) * 100
                if abs(stated_pct - calc_pct) > 2.0:
                    findings.append({
                        "category": "consistency",
                        "indicator": "percentage_calculation_mismatch",
                        "description": f"Stated percentage ({stated_pct:.1f}%) conflicts with calculated ratio ({obtained:.0f}/{total:.0f} = {calc_pct:.1f}%).",
                        "risk_points": 20,
                        "severity": "high",
                    })

    return findings


def check_consistency(
    filename: str,
    extracted_text: str,
    text_analysis: Dict[str, Any],
    metadata_analysis: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Cross-checks relationships between independent data sources:
    1. Candidate name in text vs. filename / metadata author
    2. Document text issue date vs. digital metadata creation timestamp
    3. Document category in filename vs. extracted document text
    4. Mathematical arithmetic in marksheets / grades
    """
    findings: List[Dict[str, Any]] = []
    checks_performed: List[str] = [
        "name_alignment",
        "date_alignment",
        "title_content_alignment",
        "marks_arithmetic",
    ]

    detected_fields = text_analysis.get("detected_fields", {})
    candidate_name = detected_fields.get("candidate_name")
    text_date_str = detected_fields.get("date")
    doc_type = text_analysis.get("document_type", "")

    raw_meta = metadata_analysis.get("raw_metadata", {})
    meta_creation_str = raw_meta.get("creation_date")

    # -------------------------------------------------------------
    # 1. Candidate Name vs Filename Check
    # -------------------------------------------------------------
    if candidate_name:
        candidate_tokens = set(re.findall(r"\b[A-Za-z]{3,}\b", candidate_name.lower()))
        filename_tokens = set(extract_potential_names_from_filename(filename))

        # Only check if filename actually contains candidate-like name tokens (>= 2 tokens)
        if len(filename_tokens) >= 2:
            overlap = candidate_tokens.intersection(filename_tokens)
            if not overlap:
                findings.append({
                    "category": "consistency",
                    "indicator": "filename_candidate_name_mismatch",
                    "description": f"Candidate name in document ('{candidate_name}') does not match person name in filename ('{' '.join(sorted(filename_tokens)).title()}').",
                    "risk_points": 15,
                    "severity": "medium",
                })

    # -------------------------------------------------------------
    # 2. Date Alignment: Text Issue Date vs Metadata Creation Timestamp
    # -------------------------------------------------------------
    text_dt = parse_text_date_to_datetime(text_date_str)
    meta_dt = None

    if meta_creation_str:
        # metadata creation date can be ISO string like '2026-09-08T17:44:02+00:00'
        try:
            cleaned_meta = meta_creation_str.split("T")[0]
            parts = [int(p) for p in cleaned_meta.split("-")]
            if len(parts) == 3:
                meta_dt = datetime(parts[0], parts[1], parts[2])
        except Exception:
            pass

    if text_dt and meta_dt:
        days_diff = (meta_dt - text_dt).days

        # Case A: Certificate text claims issue date in past, but digital PDF generated > 1 year later
        if days_diff > 365:
            years_diff = days_diff / 365.25
            findings.append({
                "category": "consistency",
                "indicator": "text_metadata_date_divergence",
                "description": f"Document text states issue date ({text_dt.strftime('%d %b %Y')}), but PDF file was digitally created on {meta_dt.strftime('%d %b %Y')} ({years_diff:.1f} years later).",
                "risk_points": 15,
                "severity": "medium",
            })
        # Case B: Certificate text issue date is post-dated well after digital file creation (> 30 days)
        elif days_diff < -30:
            future_days = abs(days_diff)
            findings.append({
                "category": "consistency",
                "indicator": "postdated_certificate_anomaly",
                "description": f"Document text date ({text_dt.strftime('%d %b %Y')}) is {future_days} days after digital PDF generation ({meta_dt.strftime('%d %b %Y')}).",
                "risk_points": 20,
                "severity": "high",
            })

    # -------------------------------------------------------------
    # 3. Document Title / Category vs Content Consistency
    # -------------------------------------------------------------
    filename_lower = filename.lower()
    if "degree" in filename_lower and doc_type == "Participation Certificate":
        findings.append({
            "category": "consistency",
            "indicator": "title_content_mismatch",
            "description": "Filename claims 'Degree', but document text content indicates a 'Participation Certificate'.",
            "risk_points": 20,
            "severity": "high",
        })
    elif "marksheet" in filename_lower and doc_type in ["Participation Certificate", "Internship Certificate"]:
        findings.append({
            "category": "consistency",
            "indicator": "title_content_mismatch",
            "description": f"Filename claims 'Marksheet', but document text indicates a '{doc_type}'.",
            "risk_points": 20,
            "severity": "high",
        })

    # -------------------------------------------------------------
    # 4. Marksheet Arithmetic Checks
    # -------------------------------------------------------------
    arithmetic_findings = check_marksheet_arithmetic(extracted_text)
    findings.extend(arithmetic_findings)

    total_risk = sum(f["risk_points"] for f in findings)

    return {
        "checks_performed": checks_performed,
        "findings": findings,
        "risk_score_contribution": total_risk,
    }
