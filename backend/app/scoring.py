from typing import Dict, Any, List


def calculate_risk_score(
    metadata_analysis: Dict[str, Any],
    text_analysis: Dict[str, Any],
    consistency_analysis: Dict[str, Any],
    visual_analysis: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Aggregates evidence findings from all four independent analysis layers,
    computes a bounded risk score (0 - 100), determines the risk classification
    (LOW, MEDIUM, HIGH), and produces an itemized traceable breakdown.
    """
    # Collect all findings across layers
    meta_findings = metadata_analysis.get("findings", [])
    text_findings = text_analysis.get("findings", [])
    consistency_findings = consistency_analysis.get("findings", [])
    visual_findings = visual_analysis.get("findings", [])

    all_findings: List[Dict[str, Any]] = (
        meta_findings + text_findings + consistency_findings + visual_findings
    )

    # Calculate category sub-scores
    cat_scores = {
        "metadata": sum(f.get("risk_points", 0) for f in meta_findings),
        "text": sum(f.get("risk_points", 0) for f in text_findings),
        "consistency": sum(f.get("risk_points", 0) for f in consistency_findings),
        "visual": sum(f.get("risk_points", 0) for f in visual_findings),
    }

    raw_score = sum(cat_scores.values())

    # Bound risk score between 0 and 100
    risk_score = min(100, max(0, raw_score))

    # Determine risk level based on academic rubric
    if risk_score < 30:
        risk_level = "Low"
        recommendation = (
            "Document evidence aligns with authentic credential norms. "
            "Standard procedural acceptance is suggested."
        )
    elif risk_score < 70:
        risk_level = "Medium"
        recommendation = (
            "Moderate risk indicators and inconsistencies were detected. "
            "Manual review and institutional cross-verification are recommended."
        )
    else:
        risk_level = "High"
        recommendation = (
            "Substantial fraud indicators and critical discrepancies were detected. "
            "This document requires rigorous formal investigation before acceptance."
        )

    # Sort findings by risk contribution descending
    sorted_findings = sorted(all_findings, key=lambda f: f.get("risk_points", 0), reverse=True)

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "category_scores": cat_scores,
        "all_findings": sorted_findings,
        "total_findings_count": len(all_findings),
        "recommendation": recommendation,
    }
