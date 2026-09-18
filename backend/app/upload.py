from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.extraction import extract_text, extract_text_details
from app.metadata import extract_metadata
from app.analysis import analyze_text
from app.consistency import check_consistency
from app.vision import analyze_visual_features
from app.scoring import calculate_risk_score
from app.explanation import explain_findings
from app.utils import save_uploaded_file


router = APIRouter()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
@router.post("/verify")
async def verify_document(file: UploadFile = File(...)):
    """
    Complete Multi-Level Evidence-Driven Document Verification Endpoint:
    1. Safe upload handling & sanitization
    2. Detailed text extraction
    3. Rule-based text & credential pattern analysis
    4. Structural PDF metadata analysis
    5. Cross-field consistency verification
    6. Computer vision & QR/stamp/signature verification
    7. Evidence aggregation & traceable risk scoring
    8. Academic explainability synthesis
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided in upload")

    # Safely save file with size and extension validation
    file_path = await save_uploaded_file(file, UPLOAD_DIR)

    # 1. Text extraction
    extraction_details = extract_text_details(file_path)
    extracted_text = extraction_details["full_text"]

    # 2. Rule-based text analysis (Stage 2)
    text_analysis = analyze_text(extracted_text, file_path.name)
    doc_type = text_analysis.get("document_type", "General Credential Document")

    # 3. Structural metadata analysis (Stage 1)
    metadata_analysis = extract_metadata(file_path)

    # 4. Cross-field consistency verification (Stage 3)
    consistency_analysis = check_consistency(
        filename=file.filename,
        extracted_text=extracted_text,
        text_analysis=text_analysis,
        metadata_analysis=metadata_analysis,
    )

    # 5. Computer vision analysis (Stage 4)
    visual_analysis = analyze_visual_features(
        file_path=file_path,
        document_text=extracted_text,
    )

    # 6. Evidence-weighted risk scoring (Stage 5)
    scoring_result = calculate_risk_score(
        metadata_analysis=metadata_analysis,
        text_analysis=text_analysis,
        consistency_analysis=consistency_analysis,
        visual_analysis=visual_analysis,
    )

    # 7. Academic explainability (Stage 5)
    explanation = explain_findings(
        scoring_result=scoring_result,
        document_type=doc_type,
        filename=file.filename,
    )

    return {
        "filename": file_path.name,
        "original_filename": file.filename,
        "message": "Document analyzed and risk assessment completed",
        "document_type": doc_type,
        "detected_fields": text_analysis.get("detected_fields", {}),
        "risk_score": scoring_result["risk_score"],
        "risk_level": scoring_result["risk_level"],
        "category_scores": scoring_result["category_scores"],
        "findings": scoring_result["all_findings"],
        "total_findings_count": scoring_result["total_findings_count"],
        "recommendation": scoring_result["recommendation"],
        "explanation": explanation,
        "extracted_text": extracted_text,
        "details": {
            "text_analysis": text_analysis,
            "metadata_analysis": metadata_analysis,
            "consistency_analysis": consistency_analysis,
            "visual_analysis": visual_analysis,
        },
    }