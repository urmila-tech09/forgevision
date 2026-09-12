import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function AdminLogin() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = (event) => {
    event.preventDefault();

    if (!email || !password) {
      alert("Please enter email and password.");
      return;
    }

    // Temporary frontend login
    // Backend authentication will be connected later.
    localStorage.setItem("forgevision_admin", "true");

    alert("Admin login successful!");

    navigate("/admin/dashboard");
  };

  return (
    <main className="auth-page">
      <section className="auth-card">

        <div className="section-label">
          ADMIN ACCESS
        </div>

        <h1>
          Admin
          <br />
          <span>Login</span>
        </h1>

        <p className="auth-description">
          Sign in to access the ForgeVision administration workspace.
        </p>

        <form onSubmit={handleLogin} className="auth-form">

          <div className="form-group">
            <label htmlFor="admin-email">
              Email Address
            </label>

            <input
              id="admin-email"
              type="email"
              placeholder="admin@forgevision.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="admin-password">
              Password
            </label>

            <input
              id="admin-password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </div>

          <button
            type="submit"
            className="auth-button"
          >
            Login as Admin
            <span>→</span>
          </button>

        </form>

        <div className="auth-footer">
          <p>
            Don't have an admin account?
          </p>

          <Link to="/admin/signup">
            Create Admin Account
          </Link>
        </div>

        <div className="auth-back">
          <Link to="/">
            ← Back to ForgeVision
          </Link>
        </div>

      </section>
    </main>
  );
}

export default AdminLogin;