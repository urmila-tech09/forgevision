import React from "react";
function About() {

  return (
    <section className="page-section about-page">

      <div className="page-heading">

        <div className="section-label">
          ABOUT FORGEVISION
        </div>

        <h1>
          Document Trust Through
          Layered Verification
        </h1>

        <p>
          ForgeVision is a research-driven project
          exploring how multiple document signals
          can be combined to assess potential fraud.
        </p>

      </div>


      <div className="about-card">

        <h2>
          Why Multiple Layers?
        </h2>

        <p>
          A document can appear genuine while
          containing suspicious metadata, altered
          visual regions, or inconsistent text.
          ForgeVision is designed to examine these
          signals together.
        </p>

        <p>
          The goal is not simply to produce a
          yes-or-no answer, but to provide a
          structured assessment supported by
          multiple verification signals.
        </p>

        <p className="about-note">
          ForgeVision provides an assessment based
          on available verification evidence and
          does not claim absolute or 100% certainty.
        </p>

      </div>

    </section>
  );
}

export default About;