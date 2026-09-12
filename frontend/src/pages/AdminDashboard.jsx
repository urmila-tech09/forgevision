import React from "react";
import { Link } from "react-router-dom";

function AdminDashboard() {
  return (
    <main className="dashboard-page">
      <section className="dashboard-hero">
        <div className="section-label">
          ADMINISTRATION
        </div>

        <h1>
          ForgeVision
          <br />
          <span>Admin Dashboard</span>
        </h1>

        <p>
          Manage document verification activity and
          system insights from one workspace.
        </p>
      </section>

      <section className="dashboard-grid">

        <div className="dashboard-card">
          <span>01</span>
          <h3>Document Verification</h3>
          <p>
            Monitor documents submitted for verification.
          </p>
        </div>

        <div className="dashboard-card">
          <span>02</span>
          <h3>Verification Activity</h3>
          <p>
            Review verification activity and assessment records.
          </p>
        </div>

        <div className="dashboard-card">
          <span>03</span>
          <h3>System Insights</h3>
          <p>
            View high-level insights from the verification workflow.
          </p>
        </div>

      </section>

      <div className="dashboard-actions">
        <Link to="/" className="secondary-button">
          Back to Home
        </Link>
      </div>
    </main>
  );
}

export default AdminDashboard;