import React from "react";
function FeatureCard({
  icon,
  title,
  description,
  featured = false
}) {
  return (
    <div
      className={`feature-card ${
        featured ? "feature-card-featured" : ""
      }`}
    >

      <div className="feature-icon">
        {icon}
      </div>

      <h3>{title}</h3>

      <p>{description}</p>

    </div>
  );
}

export default FeatureCard;