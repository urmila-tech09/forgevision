import React from "react";
function Insights() {

  const insights = [
    {
      number: "01",
      title: "Metadata",
      text: "File properties and metadata can reveal inconsistencies related to a document's origin or editing history."
    },
    {
      number: "02",
      title: "Visual Patterns",
      text: "Visual analysis can identify unusual layouts, image regions, fonts, or structural anomalies."
    },
    {
      number: "03",
      title: "Text Consistency",
      text: "Extracted text can be examined for formatting, consistency, and logical relationships across the document."
    }
  ];

  return (
    <section className="page-section">

      <div className="page-heading">

        <div className="section-label">
          INSIGHTS
        </div>

        <h1>
          Verification Insights
        </h1>

        <p>
          Understand the signals that contribute
          to a document authenticity assessment.
        </p>

      </div>


      <div className="insights-grid">

        {insights.map((item) => (

          <div
            className="insight-card"
            key={item.number}
          >

            <span>
              {item.number}
            </span>

            <h3>
              {item.title}
            </h3>

            <p>
              {item.text}
            </p>

          </div>

        ))}

      </div>

    </section>
  );
}

export default Insights;