import React, { useState } from "react";

function Upload() {
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploaded, setUploaded] = useState(false);

  const handleFile = (selectedFile) => {
    if (!selectedFile) return;

    const allowedTypes = [
      "application/pdf",
      "image/jpeg",
      "image/png",
    ];

    if (!allowedTypes.includes(selectedFile.type)) {
      alert("Please upload a PDF, JPG, or PNG file.");
      return;
    }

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
  };

  const handleVerify = () => {
    if (!file) {
      alert("Please upload a document first.");
      return;
    }

    alert(
      "Document uploaded successfully. Verification will be connected to the backend next."
    );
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
          Upload a document and let ForgeVision examine
          multiple verification signals for a structured
          authenticity assessment.
        </p>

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
              <div className="upload-icon">
                ↑
              </div>

              <h2>
                Drop your document here
              </h2>

              <p>
                or choose a file from your device
              </p>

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
                Supported formats: PDF, JPG, PNG
              </span>
            </>
          ) : (
            <div className="uploaded-content">

              <div className="success-icon">
                ✓
              </div>

              <div className="success-message">
                <span>UPLOAD SUCCESSFUL</span>

                <h2>
                  File Uploaded Successfully
                </h2>

                <p>
                  Your document is ready for verification.
                </p>
              </div>

            </div>
          )}

        </div>


        {/* File details */}
        {file && (
          <div className="file-details-card">

            <div className="file-details-header">
              <div>
                <span className="details-label">
                  FILE DETAILS
                </span>

                <h3>
                  {file.name}
                </h3>
              </div>

              <button
                type="button"
                className="remove-file"
                onClick={removeFile}
              >
                ×
              </button>
            </div>

            <div className="file-details-grid">

              <div>
                <span>File Type</span>
                <strong>
                  {file.type === "application/pdf"
                    ? "PDF"
                    : file.type === "image/jpeg"
                    ? "JPG"
                    : "PNG"}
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
                  Uploaded
                </strong>
              </div>

            </div>

          </div>
        )}


        <div className="verification-note">
          <span>◆</span>

          Your document will be evaluated through multiple
          verification layers.
        </div>


        <button
          className="verify-button"
          onClick={handleVerify}
          type="button"
        >
          {file
            ? "Continue to Verification"
            : "Verify Document"}

          <span>→</span>
        </button>

      </section>


      <section className="upload-info">

        <div className="info-card">
          <span className="info-number">01</span>

          <h3>Upload</h3>

          <p>
            Select a document in PDF, JPG, or PNG format.
          </p>
        </div>

        <div className="info-card">
          <span className="info-number">02</span>

          <h3>Multi-Level Analysis</h3>

          <p>
            ForgeVision examines multiple document signals
            during verification.
          </p>
        </div>

        <div className="info-card">
          <span className="info-number">03</span>

          <h3>Assessment</h3>

          <p>
            Receive a structured breakdown of the
            verification findings.
          </p>
        </div>

      </section>

    </main>
  );
}

export default Upload;