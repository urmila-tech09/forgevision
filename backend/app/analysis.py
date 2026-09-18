import re
from typing import Dict, Any, List, Optional


# Patterns indicating academic or official credential types
DOC_TYPE_KEYWORDS = {
    "Participation Certificate": [
        "participation", "participated", "participate", "hackathon",
        "workshop", "webinar", "conference", "symposium", "seminar"
    ],
    "Degree Certificate": [
        "degree", "bachelor", "master", "doctor of", "diploma",
        "conferred upon", "graduated", "academic year"
    ],
    "Internship Certificate": [
        "internship", "intern", "trainee", "tenure", "stipend"
    ],
    "Experience Certificate": [
        "experience", "employment", "relieving", "designation", "service"
    ],
    "Marksheet / Academic Transcript": [
        "marksheet", "grade card", "transcript", "statement of marks",
        "cgpa", "sgpa", "semester", "total marks", "marks obtained"
    ],
}

# Suspicious template placeholder strings
PLACEHOLDER_PATTERNS = [
    r"\blorem\s+ipsum\b",
    r"\[(?:candidate\s+name|your\s+name|name|student\s+name)\]",
    r"\[(?:date|insert\s+date|dd/mm/yyyy)\]",
    r"\[(?:institution|university|college|organization)\]",
    r"\bjohn\s+doe\b",
    r"\bsample\s+certificate\b",
    r"\bdemo\s+certificate\b",
    r"\byour\s+company\s+name\b",
    r"\bcertificate\s+template\b",
]


def classify_document_type(text: str, filename: str = "") -> str:
    """
    Infers credential type. Prioritizes body text keywords to allow independent
    cross-checking between filename and text content.
    """
    clean_text = (text or "").lower()

    for doc_type, keywords in DOC_TYPE_KEYWORDS.items():
        if any(kw in clean_text for kw in keywords):
            return doc_type

    # Fallback to filename if text has no classification keywords
    filename_clean = filename.lower()
    for doc_type, keywords in DOC_TYPE_KEYWORDS.items():
        if any(kw in filename_clean for kw in keywords):
            return doc_type

    return "General Credential Document"


def extract_candidate_name(text: str) -> Optional[str]:
    """
    Extracts the recipient/candidate name using structural regex patterns,
    explicit field labels, and capitalization cues.
    """
    clean = text.strip()

    # Pattern 1: Explicit field label (e.g. "Candidate Name: Alice Smith" or "Student Name: Bob")
    label_pattern = re.search(
        r"(?:candidate(?:\s*name)?|student(?:\s*name)?|recipient(?:\s*name)?|name)\s*[:=-]\s*([A-Z][A-Za-z\s.]+?)(?:\n|,|$)",
        clean,
        re.IGNORECASE,
    )
    if label_pattern:
        cand = label_pattern.group(1).strip()
        if len(cand) >= 3 and not any(w in cand.lower() for w in ["signature", "date", "roll", "reg", "marks"]):
            return cand

    # Pattern 2: "This is to certify that [Name] ..."
    cert_pattern = re.search(
        r"(?:certify that|presented to|awarded to|conferred on|given to)\s+([A-Z][A-Za-z\s.]+?)(?:\s+(?:from|of|has|for|in|who)|,|\n|$)",
        clean,
        re.IGNORECASE,
    )
    if cert_pattern:
        candidate = cert_pattern.group(1).strip()
        candidate = re.sub(r"\s+(?:has|from|of|who)$", "", candidate, flags=re.IGNORECASE)
        if len(candidate) >= 3:
            return candidate

    # Pattern 3: Uppercase standalone name in the first few lines
    lines = [line.strip() for line in clean.splitlines() if line.strip()]
    for line in lines[:5]:
        lower = line.lower()
        if any(kw in lower for kw in [
            "certificate", "participation", "completion", "achievement", "award",
            "statement", "marks", "grade", "official", "transcript", "page", "university", "college"
        ]):
            continue
        if re.match(r"^[A-Z][A-Z\s.]{2,35}$", line):
            return line

    return None


def extract_institution(text: str, candidate_name: Optional[str] = None) -> Optional[str]:
    """
    Extracts issuing organization, university, or college.
    """
    search_text = text
    if candidate_name:
        search_text = search_text.replace(candidate_name, "")

    # Pattern 1: Explicit organizer / issuer
    org_pattern = re.search(
        r"(?:organised by|organized by|issued by|conducted by)\s+([A-Z][A-Za-z0-9\s(),.-]+?)(?:\.|\n|$)",
        search_text,
        re.IGNORECASE,
    )
    if org_pattern:
        return org_pattern.group(1).strip()

    # Pattern 2: College / University / Institute mention
    inst_pattern = re.search(
        r"(?:from|at)\s+([A-Z][A-Za-z0-9\s(),.-]*?(?:College|University|Institute|School|Academy)[A-Za-z0-9\s(),.-]*?)(?:\s+has|\.|\n|$)",
        search_text,
        re.IGNORECASE,
    )
    if inst_pattern:
        cleaned = re.sub(r"^(?:from|at)\s+", "", inst_pattern.group(1).strip(), flags=re.IGNORECASE)
        return cleaned.strip()

    return None


def extract_date(text: str) -> Optional[str]:
    """
    Extracts dates formatted as "7th September, 2026", "2026-09-07", or "07/09/2026".
    """
    date_patterns = [
        # Example: 7th September, 2026 or 07 September 2026
        r"\b(?:\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December),?\s+\d{4})\b",
        # Example: September 7, 2026
        r"\b(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4})\b",
        # Example: 2026-09-07 or 07/09/2026
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
        r"\b(?:\d{4}[/-]\d{1,2}[/-]\d{1,2})\b",
    ]

    for pat in date_patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()

    return None


def extract_credential_id(text: str) -> Optional[str]:
    """
    Extracts certificate serial number, credential ID, or registration number.
    """
    id_patterns = [
        r"\b(?:CIT-[A-Z]-\d+)\b",
        r"\b(?:Cert(?:ificate)?\s*(?:ID|No|Number)|Reg(?:istration)?\s*(?:No|Number)|Roll\s*(?:No|Number)|Credential\s*ID)\s*[:#-]?\s*([A-Za-z0-9-]+)\b",
        r"\bID\s*[:#-]\s*([A-Za-z0-9-]+)\b",
        r"\b(?:[A-Z0-9]{3,}-[A-Z0-9]{3,}-\d+)\b",
    ]

    for pat in id_patterns:
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            # If pattern captured a group, return group(1), else return whole match
            if match.groups() and match.group(1):
                return match.group(1).strip()
            return match.group(0).strip()

    return None


def analyze_text(text: str, filename: str = "") -> Dict[str, Any]:
    """
    Performs comprehensive rule-based analysis on extracted document text:
    1. Classifies document type
    2. Extracts expected academic fields
    3. Checks for missing required fields
    4. Detects placeholder patterns or excessive repetitions
    5. Formulates evidence findings with associated risk points
    """
    clean_text = (text or "").strip()
    findings: List[Dict[str, Any]] = []

    # Check 1: Empty text
    if not clean_text:
        findings.append({
            "category": "text",
            "indicator": "no_extractable_text",
            "description": "Document contains no extractable digital text. Document may be an un-OCR'd scan or image.",
            "risk_points": 20,
            "severity": "high",
        })
        return {
            "document_type": "Unknown",
            "detected_fields": {},
            "missing_fields": ["candidate_name", "issuing_organization", "date"],
            "findings": findings,
            "risk_score_contribution": 20,
        }

    # Document type
    doc_type = classify_document_type(clean_text, filename)

    # Extract key fields
    candidate_name = extract_candidate_name(clean_text)
    institution = extract_institution(clean_text, candidate_name)
    date_str = extract_date(clean_text)
    credential_id = extract_credential_id(clean_text)

    detected_fields = {
        "candidate_name": candidate_name,
        "institution": institution,
        "date": date_str,
        "credential_id": credential_id,
    }

    missing_fields: List[str] = []

    # Check 2: Missing expected fields for academic/certification documents
    if not candidate_name:
        missing_fields.append("candidate_name")
        findings.append({
            "category": "text",
            "indicator": "missing_candidate_name",
            "description": "Unable to detect recipient or candidate name in document text.",
            "risk_points": 15,
            "severity": "medium",
        })

    if not date_str:
        missing_fields.append("date")
        findings.append({
            "category": "text",
            "indicator": "missing_document_date",
            "description": "Document does not specify an issue or participation date.",
            "risk_points": 10,
            "severity": "medium",
        })

    # Check 3: Placeholder / template text
    for pat in PLACEHOLDER_PATTERNS:
        match = re.search(pat, clean_text, re.IGNORECASE)
        if match:
            findings.append({
                "category": "text",
                "indicator": "placeholder_text_detected",
                "description": f"Template or placeholder text detected ('{match.group(0)}').",
                "risk_points": 25,
                "severity": "high",
            })
            break

    # Check 4: Suspiciously short text
    if len(clean_text) < 30:
        findings.append({
            "category": "text",
            "indicator": "insufficient_text_content",
            "description": f"Extracted text is unusually brief ({len(clean_text)} characters) for an official document.",
            "risk_points": 10,
            "severity": "medium",
        })

    # Check 5: Abnormal repetition (e.g. repeated lines >= 3 times)
    lines = [l.strip() for l in clean_text.splitlines() if len(l.strip()) > 10]
    line_counts: Dict[str, int] = {}
    for line in lines:
        line_counts[line] = line_counts.get(line, 0) + 1
    
    repeated_lines = [l for l, c in line_counts.items() if c >= 3]
    if repeated_lines:
        findings.append({
            "category": "text",
            "indicator": "abnormal_text_repetition",
            "description": f"Unusual text repetition detected across document lines ({len(repeated_lines)} repeated lines).",
            "risk_points": 10,
            "severity": "medium",
        })

    total_risk = sum(f["risk_points"] for f in findings)

    return {
        "document_type": doc_type,
        "detected_fields": detected_fields,
        "missing_fields": missing_fields,
        "findings": findings,
        "risk_score_contribution": total_risk,
    }
