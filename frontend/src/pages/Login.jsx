import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function Login() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (event) => {
    event.preventDefault();

    if (!email || !password) {
      alert("Please enter your email and password.");
      return;
    }

    const registeredUser = localStorage.getItem(
      "forgevision_registered_user"
    );

    if (registeredUser) {
      const user = JSON.parse(registeredUser);

      if (user.email !== email) {
        alert("No account found with this email.");
        return;
      }
    }

    const user = {
      email,
    };

    localStorage.setItem(
      "forgevision_user",
      JSON.stringify(user)
    );

    navigate("/upload");
  };

  return (
    <main className="auth-page">

      <div className="auth-container">

        <div className="auth-label">
          WELCOME BACK
        </div>

        <h1>
          Sign In to
          <br />
          <span>ForgeVision</span>
        </h1>

        <p className="auth-description">
          Access your document verification workspace.
        </p>

        <form
          className="auth-form"
          onSubmit={handleSubmit}
        >

          <div className="form-group">
            <label>Email Address</label>

            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(event) =>
                setEmail(event.target.value)
              }
            />
          </div>

          <div className="form-group">
            <label>Password</label>

            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(event) =>
                setPassword(event.target.value)
              }
            />
          </div>

          <button
            type="submit"
            className="auth-button"
          >
            Login
            <span>→</span>
          </button>

        </form>

        <p className="auth-switch">
          Don't have an account?{" "}
          <Link to="/signup">
            Create Account
          </Link>
        </p>

        <div className="admin-link">
          Administrator?{" "}
          <Link to="/admin/login">
            Admin Login
          </Link>
        </div>

      </div>

    </main>
  );
}

export default Login;