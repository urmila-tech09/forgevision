import React from "react";
import { Link } from "react-router-dom";

function Home() {
  return (
    <main className="home-page">

      {/* ================= HERO ================= */}

      <section className="hero">
        <div className="hero-background-shape"></div>

        <div className="hero-content">

          <div className="hero-label">
            DOCUMENT TRUST, REIMAGINED
          </div>

          <h1>
            Verify Document Authenticity
            <br />
            <span>with Intelligence</span>
          </h1>

          <p>
            ForgeVision uses multiple verification layers to identify
            suspicious inconsistencies and provide an evidence-based
            document authenticity assessment.
          </p>

          <div className="hero-buttons">

            <Link
              to="/signup"
              className="primary-button"
            >
              Get Started
            </Link>

            <Link
              to="/about"
              className="secondary-button"
            >
              Learn More
            </Link>

          </div>

        </div>
      </section>


      {/* ================= HOW IT WORKS ================= */}

      <section className="how-section">

        <div className="section-heading">

          <div className="section-label">
            THE PROCESS
          </div>

          <h2>
            How It Works
          </h2>

          <p>
            From document upload to a structured authenticity assessment.
          </p>

        </div>


        <div className="steps-container">

          <div className="step-card">

            <span className="step-number">
              01
            </span>

            <div className="step-icon">
              ▤
            </div>

            <h3>
              Upload Document
            </h3>

            <p>
              Upload your document in PDF, JPG, or PNG format
              for analysis.
            </p>

          </div>


          <div className="step-card">

            <span className="step-number">
              02
            </span>

            <div className="step-icon">
              ⌕
            </div>

            <h3>
              Multi-Level Analysis
            </h3>

            <p>
              ForgeVision examines metadata, visual patterns,
              text consistency, and other document signals.
            </p>

          </div>


          <div className="step-card">

            <span className="step-number">
              03
            </span>

            <div className="step-icon">
              ✓
            </div>

            <h3>
              Get Results
            </h3>

            <p>
              Receive an authenticity assessment with a clear
              verification breakdown.
            </p>

          </div>

        </div>

      </section>


      {/* ================= WHY FORGEVISION ================= */}

      <section className="why-section">

        <div className="section-heading">

          <div className="section-label">
            WHY FORGEVISION
          </div>

          <h2>
            Built for Deeper Verification
          </h2>

          <p>
            Designed around multiple signals instead of relying
            on a single yes-or-no decision.
          </p>

        </div>


        <div className="feature-container">

          <div className="feature-card feature-card-featured">

            <div className="feature-icon">
              ◈
            </div>

            <h3>
              Advanced Fraud Detection
            </h3>

            <p>
              Multi-layer analysis combining metadata inspection,
              visual pattern recognition, and text consistency
              verification.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon">
              ϟ
            </div>

            <h3>
              Fast Assessment
            </h3>

            <p>
              Get a structured authenticity assessment quickly,
              with individual verification signals made visible.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon">
              □
            </div>

            <h3>
              Secure & Private
            </h3>

            <p>
              Documents are handled with privacy in mind
              throughout the verification workflow.
            </p>

          </div>


          <div className="feature-card">

            <div className="feature-icon">
              ▥
            </div>

            <h3>
              Detailed Reports
            </h3>

            <p>
              Receive granular indicators covering metadata,
              visual integrity, text consistency, and other
              signals.
            </p>

          </div>

        </div>

      </section>


      {/* ================= USE CASES ================= */}

      <section className="industry-section">

        <div className="section-heading">

          <div className="section-label">
            USE CASES
          </div>

          <h2>
            Trusted Across Industries
          </h2>

          <p>
            Document authenticity matters wherever trust and
            verification are important.
          </p>

        </div>


        <div className="industry-container">

          <div className="industry-card">

            <div className="industry-icon">
              ⌂
            </div>

            <h3>
              Educational Institutions
            </h3>

            <p>
              Verify academic transcripts, certificates,
              and diplomas to identify potential credential fraud.
            </p>

          </div>


          <div className="industry-card">

            <div className="industry-icon">
              ▥
            </div>

            <h3>
              Corporate HR
            </h3>

            <p>
              Authenticate employee documents, offer letters,
              and professional certifications during hiring.
            </p>

          </div>


          <div className="industry-card">

            <div className="industry-icon">
              ▣
            </div>

            <h3>
              Financial Services
            </h3>

            <p>
              Validate identity documents, financial statements,
              and regulatory documents.
            </p>

          </div>

        </div>

      </section>


      {/* ================= CTA ================= */}

      <section className="cta-section">

        <div className="cta-card">

          <div className="section-label">
            READY WHEN YOU ARE
          </div>

          <h2>
            Ready to Verify Your Documents?
          </h2>

          <p>
            Experience fast, multi-level document verification
            and fraud assessment with ForgeVision.
          </p>

          <div className="hero-buttons">

            <Link
              to="/signup"
              className="primary-button"
            >
              Get Started Free
            </Link>

            <Link
              to="/about"
              className="secondary-button"
            >
              Learn More
            </Link>

          </div>

        </div>

      </section>


      {/* ================= FOOTER ================= */}

      <footer className="footer">

        <p>
          © 2026 ForgeVision. Document trust, reimagined.
        </p>

      </footer>

    </main>
  );
}

export default Home;