import React from "react";
function History() {

  return (
    <section className="page-section">

      <div className="page-heading">

        <div className="section-label">
          ACTIVITY
        </div>

        <h1>
          Verification History
        </h1>

        <p>
          Your previous document assessments
          will appear here.
        </p>

      </div>


      <div className="empty-state">

        <div className="empty-icon">
          ◷
        </div>

        <h2>
          No verification history yet
        </h2>

        <p>
          Completed document assessments
          will appear here.
        </p>

      </div>

    </section>
  );
}

export default History;