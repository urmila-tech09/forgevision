import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import fitz  # PyMuPDF
import cv2
import numpy as np


def analyze_visual_features(
    file_path: Union[str, Path],
    document_text: str = ""
) -> Dict[str, Any]:
    """
    Performs computer vision and visual artifact analysis on the document:
    1. Renders high-fidelity page image buffer using PyMuPDF and OpenCV
    2. Detects and decodes QR codes / barcodes
    3. Cross-references QR payload with document text and credential IDs
    4. Inspects embedded image resolutions (detects pixelated or low-res logos)
    5. Analyzes stamp / seal regions (circular contours, ink saturation)
    6. Verifies signature presence in designated signatory zones
    """
    path = Path(file_path)
    if not path.exists():
        return {
            "qr_code": {"detected": False, "payload": None},
            "embedded_images": {"count": 0, "details": []},
            "stamp_seal": {"detected": False, "details": None},
            "signature": {"detected": False, "edge_density": 0.0},
            "findings": [],
            "risk_score_contribution": 0,
        }

    findings: List[Dict[str, Any]] = []

    try:
        doc = fitz.open(str(path))
        if len(doc) == 0:
            doc.close()
            return {
                "qr_code": {"detected": False, "payload": None},
                "embedded_images": {"count": 0, "details": []},
                "stamp_seal": {"detected": False, "details": None},
                "signature": {"detected": False, "edge_density": 0.0},
                "findings": [],
                "risk_score_contribution": 0,
            }

        page = doc[0]
        pix = page.get_pixmap(dpi=150)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)

        # -------------------------------------------------------------
        # 1. Embedded Raster Images Inspection
        # -------------------------------------------------------------
        raw_images = page.get_images()
        image_details: List[Dict[str, Any]] = []
        has_low_res_asset = False

        for item in raw_images:
            xref = item[0]
            try:
                base_img = doc.extract_image(xref)
                w, h = base_img["width"], base_img["height"]
                image_details.append({
                    "width": w,
                    "height": h,
                    "format": base_img["ext"],
                })
                # Check for suspicious low-resolution thumbnail icons/logos
                if (w < 70 or h < 70) and (w * h < 4900):
                    has_low_res_asset = True
            except Exception:
                continue

        if has_low_res_asset:
            findings.append({
                "category": "visual",
                "indicator": "low_resolution_embedded_asset",
                "description": "Document contains pixelated or low-resolution image assets, often indicative of copied logos.",
                "risk_points": 10,
                "severity": "medium",
            })

        # -------------------------------------------------------------
        # 2. QR Code / Barcode Detection & Cross-Verification
        # -------------------------------------------------------------
        detector = cv2.QRCodeDetector()
        qr_data, bbox, _ = detector.detectAndDecode(img)
        qr_detected = bool(qr_data and str(qr_data).strip())
        qr_payload = str(qr_data).strip() if qr_detected else None

        # Check if text claims a QR code should be present
        claims_qr = bool(re.search(r"\b(?:scan\s+qr|verify\s+via\s+qr|qr\s+code)\b", document_text, re.IGNORECASE))
        if claims_qr and not qr_detected:
            findings.append({
                "category": "visual",
                "indicator": "missing_claimed_qr_code",
                "description": "Document text explicitly references a verification QR code, but none was visually detected.",
                "risk_points": 15,
                "severity": "medium",
            })

        # If QR code is found, cross-reference payload with document context
        if qr_detected and qr_payload:
            # Check if payload is a URL
            is_url = qr_payload.startswith("http://") or qr_payload.startswith("https://")
            # If document text contains a credential ID (e.g. CIT-P-3710680), check if QR payload relates to it
            id_match = re.search(r"\b(?:CIT-[A-Z]-\d+|[A-Z0-9]{4,}-[A-Z0-9]{4,})\b", document_text)
            if id_match:
                extracted_id = id_match.group(0)
                # If QR code has an ID string that doesn't match
                if not is_url and len(qr_payload) > 5 and extracted_id not in qr_payload:
                    findings.append({
                        "category": "visual",
                        "indicator": "qr_credential_id_mismatch",
                        "description": f"Decoded QR code data ('{qr_payload[:30]}') conflicts with document credential ID ('{extracted_id}').",
                        "risk_points": 20,
                        "severity": "high",
                    })

        # -------------------------------------------------------------
        # 3. Stamp & Seal Region Analysis
        # -------------------------------------------------------------
        # Detect circular geometry via Hough Circles
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        blurred = cv2.GaussianBlur(gray, (9, 9), 2)
        circles = cv2.HoughCircles(
            blurred, cv2.HOUGH_GRADIENT, dp=1.2, minDist=80,
            param1=60, param2=40, minRadius=25, maxRadius=120
        )
        circular_stamp_detected = circles is not None and len(circles[0]) > 0

        # Detect ink saturation (stamps typically use blue, purple, or red ink)
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        sat = hsv[:, :, 1]
        saturated_pixels = np.sum(sat > 100)
        saturation_ratio = float(saturated_pixels / (img.shape[0] * img.shape[1]))

        stamp_detected = circular_stamp_detected or (saturation_ratio > 0.12)

        # -------------------------------------------------------------
        # 4. Signature Zone Verification (Lower 30% of page)
        # -------------------------------------------------------------
        h, w, _ = img.shape
        bottom_zone = img[int(h * 0.70):, :]
        gray_bottom = cv2.cvtColor(bottom_zone, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray_bottom, 50, 150)
        edge_density = float(np.sum(edges > 0) / (edges.shape[0] * edges.shape[1]))

        # Check if text calls for a signature
        requires_sig = bool(re.search(
            r"\b(?:authorized\s+signatory|signature|controller\s+of\s+examinations|director|principal|dean)\b",
            document_text,
            re.IGNORECASE,
        ))

        signature_detected = edge_density > 0.008

        if requires_sig and edge_density < 0.003:
            findings.append({
                "category": "visual",
                "indicator": "blank_signature_area",
                "description": "Document specifies a designated signatory or authorized official, but the signature area appears empty.",
                "risk_points": 15,
                "severity": "medium",
            })

        # -------------------------------------------------------------
        # 5. Unusual Aspect Ratio Check
        # -------------------------------------------------------------
        aspect_ratio = float(w / h) if h > 0 else 1.0
        # Standard landscape A4 is ~1.414, portrait is ~0.707
        if aspect_ratio > 2.5 or aspect_ratio < 0.4:
            findings.append({
                "category": "visual",
                "indicator": "abnormal_page_aspect_ratio",
                "description": f"Page aspect ratio ({aspect_ratio:.2f}) diverges significantly from standard certificate dimensions.",
                "risk_points": 10,
                "severity": "low",
            })

        doc.close()

        total_risk = sum(f["risk_points"] for f in findings)

        return {
            "qr_code": {
                "detected": qr_detected,
                "payload": qr_payload,
                "is_url": bool(qr_payload and (qr_payload.startswith("http://") or qr_payload.startswith("https://"))),
            },
            "embedded_images": {
                "count": len(raw_images),
                "details": image_details,
            },
            "stamp_seal": {
                "detected": stamp_detected,
                "has_circular_geometry": circular_stamp_detected,
                "saturation_ratio": round(saturation_ratio, 4),
            },
            "signature": {
                "detected": signature_detected,
                "signature_zone_density": round(edge_density, 4),
            },
            "aspect_ratio": round(aspect_ratio, 3),
            "findings": findings,
            "risk_score_contribution": total_risk,
        }

    except Exception as exc:
        return {
            "qr_code": {"detected": False, "payload": None},
            "embedded_images": {"count": 0, "details": []},
            "stamp_seal": {"detected": False, "details": None},
            "signature": {"detected": False, "edge_density": 0.0},
            "findings": [
                {
                    "category": "visual",
                    "indicator": "vision_processing_error",
                    "description": f"Visual feature extraction encountered an error: {str(exc)}",
                    "risk_points": 5,
                    "severity": "low",
                }
            ],
            "risk_score_contribution": 5,
        }
