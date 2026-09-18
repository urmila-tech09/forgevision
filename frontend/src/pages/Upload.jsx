import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Upload() {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploaded, setUploaded] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [scanStep, setScanStep] = useState("");
  const [errorMessage, setErrorMessage] = useState(null);

  const handleFile = (selectedFile) => {
    if (!selectedFile) return;

    const allowedTypes = [
      "application/pdf",
      "image/jpeg",
      "image/png",
    ];

    if (!allowedTypes.includes(selectedFile.type)) {
      setErrorMessage("Please upload a PDF, JPG, or PNG file.");
      return;
    }

    setErrorMessage(null);
    setFile(selectedFile);
    setUploaded(true);
  };

  const handleInputChange = (event) => {
    const selectedFile = event.target.files?.[0];
    handleFile(selectedFile);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);

    const droppedFile = event.dataTransfer.files?.[0];
    handleFile(droppedFile);
  };

  const removeFile = () => {
    setFile(null);
    setUploaded(false);
    setErrorMessage(null);
  };

  const handleVerify = async () => {
    if (!file) {
      setErrorMessage("Please upload a document first.");
      return;
    }

    setIsAnalyzing(true);
    setErrorMessage(null);
    setScanStep("Uploading document to ForgeVision pipeline...");

    const formData = new FormData();
    formData.append("file", file);

    try {
      setScanStep("Extracting text, metadata, consistency & visual signals...");
      const response = await fetch("http://127.0.0.1:8000/verify", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errJson = await response.json().catch(() => ({}));
        throw new Error(errJson.detail || `Server returned error (${response.status})`);
      }

      setScanStep("Calculating evidence-weighted risk score & synthesizing report...");
      const result = await response.json();

      // Persist latest analysis in session storage
      sessionStorage.setItem("forgevision_result", JSON.stringify(result));

      // Navigate to Analysis dashboard
      navigate("/analysis", { state: { result } });
    } catch (err) {
      setErrorMessage(
        err.message || "Could not connect to ForgeVision backend. Please verify FastAPI server is running on port 8000."
      );
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <main className="upload-page">
      <section className="upload-hero">
        <div className="section-label">
          DOCUMENT VERIFICATION
        </div>

        <h1>
          Verify Your
          <br />
          <span>Document</span>
        </h1>

        <p className="upload-description">
          Upload an academic certificate, transcript, or official document.
          ForgeVision examines multiple independent verification layers for an
          explainable authenticity assessment.
        </p>

        {errorMessage && (
          <div className="upload-error-banner">
            <span>⚠</span>
            <p>{errorMessage}</p>
          </div>
        )}

        <div
          className={`upload-box ${
            isDragging ? "dragging" : ""
          } ${uploaded ? "uploaded" : ""}`}
          onDragOver={(event) => {
            event.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
        >
          {!file ? (
            <>
              <div className="upload-icon">↑</div>

              <h2>Drop your document here</h2>

              <p>or choose a file from your device</p>

              <label className="choose-file-button">
                Choose Document
                <input
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={handleInputChange}
                  hidden
                />
              </label>

              <span className="file-types">
                Supported formats: PDF, JPG, PNG (up to 15 MB)
              </span>
            </>
          ) : (
            <div className="uploaded-content">
              <div className="success-icon">✓</div>

              <div className="success-message">
                <span>UPLOAD SUCCESSFUL</span>
                <h2>File Ready for Verification</h2>
                <p>Ready to run multi-layer forensic analysis.</p>
              </div>
            </div>
          )}
        </div>

        {/* File details card */}
        {file && (
          <div className="file-details-card">
            <div className="file-details-header">
              <div>
                <span className="details-label">FILE DETAILS</span>
                <h3>{file.name}</h3>
              </div>

              <button
                type="button"
                className="remove-file"
                onClick={removeFile}
                disabled={isAnalyzing}
              >
                ×
              </button>
            </div>

            <div className="file-details-grid">
              <div>
                <span>File Type</span>
                <strong>
                  {file.type === "application/pdf"
                    ? "PDF Document"
                    : file.type === "image/jpeg"
                    ? "JPEG Image"
                    : "PNG Image"}
                </strong>
              </div>

              <div>
                <span>File Size</span>
                <strong>
                  {(file.size / 1024 / 1024).toFixed(2)} MB
                </strong>
              </div>

              <div>
                <span>Status</span>
                <strong className="status-success">
                  {isAnalyzing ? "Analyzing..." : "Ready to Verify"}
                </strong>
              </div>
            </div>
          </div>
        )}

        <div className="verification-note">
          <span>◆</span>
          Evaluates metadata, text patterns, cross-field consistency, and visual stamps/signatures.
        </div>

        <button
          className="verify-button"
          onClick={handleVerify}
          type="button"
          disabled={isAnalyzing}
        >
          {isAnalyzing ? (
            <>
              <span className="button-spinner"></span>
              {scanStep || "Analyzing Document..."}
            </>
          ) : file ? (
            <>
              Run ForgeVision Analysis
              <span>→</span>
            </>
          ) : (
            <>
              Select Document First
              <span>→</span>
            </>
          )}
        </button>
      </section>

      <section className="upload-info">
        <div className="info-card">
          <span className="info-number">01</span>
          <h3>Upload & Ingest</h3>
          <p>Secure input validation, sanitization, and format inspection.</p>
        </div>

        <div className="info-card">
          <span className="info-number">02</span>
          <h3>Multi-Layer Audit</h3>
          <p>PyMuPDF extraction, OpenCV vision checks, and consistency rules.</p>
        </div>

        <div className="info-card">
          <span className="info-number">03</span>
          <h3>Evidence Assessment</h3>
          <p>Traceable risk scoring, indicator itemization, and AI explanation.</p>
        </div>
      </section>
    </main>
  );
}

export default Upload;