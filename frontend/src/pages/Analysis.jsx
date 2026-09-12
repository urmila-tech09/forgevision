import React from "react";
function Analysis() {

  const checks = [
    "Metadata Integrity",
    "Visual Consistency",
    "Text Consistency",
    "Document Signals"
  ];

  return (
    <section className="page-section">

      <div className="page-heading">

        <div className="section-label">
          ANALYSIS
        </div>

        <h1>
          Verification Analysis
        </h1>

        <p>
          Your document verification results
          will appear here.
        </p>

      </div>


      <div className="analysis-card">

        <div className="analysis-top">

          <div>

            <span className="status">
              AWAITING ANALYSIS
            </span>

            <h2>
              Multi-Level Verification
            </h2>

          </div>

          <div className="score">
            —
          </div>

        </div>


        <div className="checks">

          {checks.map((check) => (

            <div
              className="check-item"
              key={check}
            >

              <div className="check-symbol">
                •
              </div>

              <div className="check-content">

                <strong>
                  {check}
                </strong>

                <span>
                  Waiting for verification pipeline
                </span>

              </div>

              <div className="check-status">
                WAITING
              </div>

            </div>

          ))}

        </div>

      </div>

    </section>
  );
}

export default Analysis;