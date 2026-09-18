import React, { useState, useEffect } from "react";
import { useLocation, Link } from "react-router-dom";

function Analysis() {
  const location = useLocation();
  const [result, setResult] = useState(null);

  useEffect(() => {
    // Read from React Router state first, or fallback to sessionStorage
    if (location.state?.result) {
      setResult(location.state.result);
    } else {
      const saved = sessionStorage.getItem("forgevision_result");
      if (saved) {
        try {
          setResult(JSON.parse(saved));
        } catch (e) {
          console.error("Failed to parse saved verification result", e);
        }
      }
    }
  }, [location.state]);

  const handleDownloadReport = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `forgevision_audit_${result.filename || "report"}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // If no document was uploaded yet
  if (!result) {
    return (
      <main className="analysis-page">
        <section className="analysis-empty-state">
          <div className="section-label">AWAITING VERIFICATION</div>
          <h1>No Document Analysis on Record</h1>
          <p>
            Upload an academic certificate, transcript, or credential to view
            its comprehensive multi-level evidence assessment and risk report.
          </p>
          <Link to="/upload" className="verify-button">
            Go to Upload <span>→</span>
          </Link>
        </section>
      </main>
    );
  }

  const {
    document_type = "Credential Document",
    original_filename,
    filename,
    risk_score = 0,
    risk_level = "Low",
    category_scores = {},
    findings = [],
    recommendation,
    explanation,
    detected_fields = {},
    details = {},
  } = result;

  const levelClass =
    risk_level.toLowerCase() === "high"
      ? "risk-high"
      : risk_level.toLowerCase() === "medium"
      ? "risk-medium"
      : "risk-low";

  return (
    <main className="analysis-page">
      {/* ================= HEADER ================= */}
      <div className="analysis-header">
        <div className="section-label">FORENSIC VERIFICATION REPORT</div>
        <div className="analysis-title-row">
          <div>
            <h1>{document_type}</h1>
            <p className="analysis-subtitle">
              File: <span>{original_filename || filename}</span>
            </p>
          </div>

          <div className="analysis-actions-top">
            <button
              type="button"
              className="export-button"
              onClick={handleDownloadReport}
            >
              Export JSON Report
            </button>
            <Link to="/upload" className="reupload-button">
              + Verify Another
            </Link>
          </div>
        </div>
      </div>

      {/* ================= HERO RISK ASSESSMENT CARD ================= */}
      <section className={`analysis-hero-card ${levelClass}`}>
        <div className="risk-gauge-container">
          <div className="risk-score-circle">
            <span className="risk-score-number">{risk_score}</span>
            <span className="risk-score-max">/ 100</span>
          </div>

          <div className="risk-badge-block">
            <span className={`risk-level-badge ${levelClass}`}>
              {risk_level.toUpperCase()} RISK
            </span>
            <h2>Evidence-Based Fraud Assessment</h2>
            <p className="recommendation-text">{recommendation}</p>
          </div>
        </div>

        <div className="methodology-note">
          <span>◆</span>
          ForgeVision computes risk by synthesizing structural metadata, text
          patterns, cross-field consistency, and computer vision indicators. It
          does not make binary authentic/fake claims.
        </div>
      </section>

      {/* ================= EXTRACTED CREDENTIAL ATTRIBUTES ================= */}
      <section className="analysis-section">
        <div className="section-label">DOCUMENT ATTRIBUTES</div>
        <h2 className="section-title">Detected Credential Information</h2>

        <div className="attributes-grid">
          <div className="attribute-card">
            <span className="attr-label">Recipient / Candidate Name</span>
            <strong className="attr-value">
              {detected_fields.candidate_name || "Not Detected"}
            </strong>
          </div>

          <div className="attribute-card">
            <span className="attr-label">Issuing Institution / Entity</span>
            <strong className="attr-value">
              {detected_fields.institution || "Not Detected"}
            </strong>
          </div>

          <div className="attribute-card">
            <span className="attr-label">Stated Issue / Event Date</span>
            <strong className="attr-value">
              {detected_fields.date || "Not Specified"}
            </strong>
          </div>

          <div className="attribute-card">
            <span className="attr-label">Credential Serial / ID</span>
            <strong className="attr-value">
              {detected_fields.credential_id || "Not Found"}
            </strong>
          </div>

          <div className="attribute-card">
            <span className="attr-label">Document Structure</span>
            <strong className="attr-value">
              {details.metadata_analysis?.file_type || "PDF"} (
              {details.metadata_analysis?.page_count || 1} Page)
            </strong>
          </div>

          <div className="attribute-card">
            <span className="attr-label">Digital Producer Software</span>
            <strong className="attr-value">
              {details.metadata_analysis?.raw_metadata?.producer ||
                details.metadata_analysis?.raw_metadata?.creator ||
                "Standard PDF Generator"}
            </strong>
          </div>
        </div>
      </section>

      {/* ================= 4 PILLARS OF EVIDENCE ================= */}
      <section className="analysis-section">
        <div className="section-label">MULTI-LAYER SIGNAL AUDIT</div>
        <h2 className="section-title">Verification Pillar Sub-Scores</h2>

        <div className="pillars-grid">
          {/* Pillar 1: Metadata */}
          <div className="pillar-card">
            <div className="pillar-top">
              <span className="pillar-name">Metadata Integrity</span>
              <span
                className={`pillar-score ${
                  category_scores.metadata > 0 ? "elevated" : "clean"
                }`}
              >
                +{category_scores.metadata || 0} pts
              </span>
            </div>
            <p className="pillar-desc">
              Checks digital creation timestamps, modification divergence, and
              tampering software (e.g. Photoshop, Canva, online utilities).
            </p>
            <div className="pillar-meta">
              <span>Status:</span>
              <strong>
                {category_scores.metadata === 0
                  ? "Clean"
                  : "Indicators Identified"}
              </strong>
            </div>
          </div>

          {/* Pillar 2: Text Analysis */}
          <div className="pillar-card">
            <div className="pillar-top">
              <span className="pillar-name">Text & Field Analysis</span>
              <span
                className={`pillar-score ${
                  category_scores.text > 0 ? "elevated" : "clean"
                }`}
              >
                +{category_scores.text || 0} pts
              </span>
            </div>
            <p className="pillar-desc">
              Extracts required academic fields, checks for placeholder
              templates (e.g. Lorem Ipsum), and flags missing credentials.
            </p>
            <div className="pillar-meta">
              <span>Status:</span>
              <strong>
                {category_scores.text === 0
                  ? "Complete"
                  : "Field Warnings"}
              </strong>
            </div>
          </div>

          {/* Pillar 3: Consistency */}
          <div className="pillar-card">
            <div className="pillar-top">
              <span className="pillar-name">Cross-Field Consistency</span>
              <span
                className={`pillar-score ${
                  category_scores.consistency > 0 ? "elevated" : "clean"
                }`}
              >
                +{category_scores.consistency || 0} pts
              </span>
            </div>
            <p className="pillar-desc">
              Cross-checks filename identity against certificate body, verifies
              date chronology, and audits marksheet arithmetic calculations.
            </p>
            <div className="pillar-meta">
              <span>Status:</span>
              <strong>
                {category_scores.consistency === 0
                  ? "Aligned"
                  : "Inconsistencies Detected"}
              </strong>
            </div>
          </div>

          {/* Pillar 4: Visual & QR */}
          <div className="pillar-card">
            <div className="pillar-top">
              <span className="pillar-name">Computer Vision & QR</span>
              <span
                className={`pillar-score ${
                  category_scores.visual > 0 ? "elevated" : "clean"
                }`}
              >
                +{category_scores.visual || 0} pts
              </span>
            </div>
            <p className="pillar-desc">
              Detects and decodes QR codes, checks for official stamp/seal
              contours, and audits signature edge density in designated zones.
            </p>
            <div className="pillar-meta">
              <span>Status:</span>
              <strong>
                {details.visual_analysis?.qr_code?.detected
                  ? "QR Decoded"
                  : "Visual Checks Passed"}
              </strong>
            </div>
          </div>
        </div>
      </section>

      {/* ================= DETAILED FINDINGS AUDIT TRAIL ================= */}
      <section className="analysis-section">
        <div className="section-label">EVIDENCE LOG</div>
        <h2 className="section-title">
          Itemized Forensic Findings ({findings.length})
        </h2>

        {findings.length === 0 ? (
          <div className="clean-findings-card">
            <div className="clean-icon">✓</div>
            <div>
              <h3>No Suspicious Indicators Detected</h3>
              <p>
                All structural metadata, extracted text fields, cross-field
                relationships, and visual graphics conform to standard
                credential benchmarks.
              </p>
            </div>
          </div>
        ) : (
          <div className="findings-list">
            {findings.map((finding, idx) => (
              <div
                key={idx}
                className={`finding-item severity-${finding.severity || "low"}`}
              >
                <div className="finding-header">
                  <div className="finding-meta-left">
                    <span className="finding-category">
                      {finding.category.toUpperCase()}
                    </span>
                    <span className="finding-indicator">
                      {finding.indicator}
                    </span>
                  </div>

                  <div className="finding-points">
                    +{finding.risk_points} pts
                  </div>
                </div>

                <p className="finding-description">{finding.description}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* ================= EXPLAINABLE RATIONALE CARD ================= */}
      <section className="analysis-section">
        <div className="section-label">SYNTHESIS & EXPLANATION</div>
        <h2 className="section-title">ForgeVision Academic Assessment Rationale</h2>

        <div className="explanation-card">
          <div className="explanation-header">
            <span className="ai-badge">ForgeVision Evidence Synthesis</span>
            <span className="explanation-tag">Objective Evaluation</span>
          </div>

          <p className="explanation-content">{explanation}</p>
        </div>
      </section>

      {/* ================= FOOTER ACTIONS ================= */}
      <div className="analysis-footer">
        <Link to="/upload" className="verify-button">
          Verify Another Document <span>→</span>
        </Link>
      </div>
    </main>
  );
}

export default Analysis;