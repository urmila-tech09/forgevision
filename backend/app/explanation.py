import os
import json
import urllib.request
from typing import Dict, Any, List


def generate_deterministic_explanation(
    scoring_result: Dict[str, Any],
    document_type: str = "Credential",
    filename: str = ""
) -> str:
    """
    Generates a structured, academic, evidence-based explanation summarizing
    the findings and risk level without hallucinating or making unfounded claims.
    """
    risk_score = scoring_result.get("risk_score", 0)
    risk_level = scoring_result.get("risk_level", "Low")
    findings: List[Dict[str, Any]] = scoring_result.get("all_findings", [])
    cat_scores = scoring_result.get("category_scores", {})

    doc_label = document_type or "Document"
    file_label = f"'{filename}'" if filename else "The uploaded document"

    # Case 1: No suspicious indicators (Clean document)
    if not findings:
        return (
            f"{file_label}, classified as a {doc_label}, showed no suspicious indicators "
            f"across digital metadata, text completeness, cross-field consistency, or visual features. "
            f"All independent verification layers align with expected norms, resulting in an overall "
            f"risk assessment of {risk_score}/100 ({risk_level} Risk)."
        )

    # Case 2: Findings detected
    active_categories: List[str] = [
        cat.title() for cat, pts in cat_scores.items() if pts > 0
    ]
    categories_str = ", ".join(active_categories)

    # Highlight top 3 most significant findings
    top_findings = findings[:3]
    finding_summaries = [f"• {f.get('description')}" for f in top_findings]
    findings_bullet_str = "\n".join(finding_summaries)

    narrative = (
        f"{file_label} was evaluated as a {doc_label} with an aggregated risk assessment "
        f"of {risk_score}/100 ({risk_level} Risk). Elevated risk signals were identified "
        f"in the following evidence layers: {categories_str}.\n\n"
        f"Key Contributing Observations:\n{findings_bullet_str}\n\n"
        f"Assessment Conclusion: {scoring_result.get('recommendation')}"
    )

    return narrative


def generate_llm_explanation(
    scoring_result: Dict[str, Any],
    document_type: str = "Credential",
    filename: str = ""
) -> str:
    """
    Optional LLM integration: If an LLM API key (e.g. GEMINI_API_KEY) is configured,
    calls the LLM to format the structured evidence into a concise academic review.
    Falls back gracefully to deterministic explanation if no key is set or on network failure.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return generate_deterministic_explanation(scoring_result, document_type, filename)

    # Prepare strictly bounded prompt preventing hallucinations
    findings_brief = [
        f"[{f.get('category')}] {f.get('description')} (+{f.get('risk_points')} pts)"
        for f in scoring_result.get("all_findings", [])
    ]

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "You are an academic forensic document verification assistant for ForgeVision. "
                            "Write a concise, 2-3 paragraph objective summary explaining the following evidence. "
                            "Strict rules: Never claim 100% fraud or absolute certainty. Explain only the provided evidence. "
                            f"Document Name: {filename}\n"
                            f"Document Type: {document_type}\n"
                            f"Risk Score: {scoring_result.get('risk_score')}/100 ({scoring_result.get('risk_level')} Risk)\n"
                            f"Evidence Findings:\n{json.dumps(findings_brief, indent=2)}"
                        )
                    }
                ]
            }
        ]
    }

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            candidate_text = result["candidates"][0]["content"]["parts"][0]["text"]
            return candidate_text.strip()
    except Exception:
        # Seamless deterministic fallback on any error/timeout
        return generate_deterministic_explanation(scoring_result, document_type, filename)


def explain_findings(
    scoring_result: Dict[str, Any],
    document_type: str = "Credential",
    filename: str = ""
) -> str:
    """
    Main entry point for generating document authenticity explanations.
    """
    return generate_llm_explanation(scoring_result, document_type, filename)
