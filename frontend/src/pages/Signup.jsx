import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function Signup() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: "",
  });

  const handleChange = (event) => {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  };

  const handleSubmit = (event) => {
    event.preventDefault();

    if (
      !form.name ||
      !form.email ||
      !form.password ||
      !form.confirmPassword
    ) {
      alert("Please fill all fields.");
      return;
    }

    if (form.password !== form.confirmPassword) {
      alert("Passwords do not match.");
      return;
    }

    const user = {
      name: form.name,
      email: form.email,
    };

    localStorage.setItem(
      "forgevision_registered_user",
      JSON.stringify(user)
    );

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
          FORGEVISION
        </div>

        <h1>
          Create Your
          <br />
          <span>Account</span>
        </h1>

        <p className="auth-description">
          Create an account to verify documents and manage
          your verification activity.
        </p>

        <form
          className="auth-form"
          onSubmit={handleSubmit}
        >

          <div className="form-group">
            <label>Full Name</label>

            <input
              type="text"
              name="name"
              placeholder="Enter your name"
              value={form.name}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Email Address</label>

            <input
              type="email"
              name="email"
              placeholder="Enter your email"
              value={form.email}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Password</label>

            <input
              type="password"
              name="password"
              placeholder="Create a password"
              value={form.password}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Confirm Password</label>

            <input
              type="password"
              name="confirmPassword"
              placeholder="Confirm your password"
              value={form.confirmPassword}
              onChange={handleChange}
            />
          </div>

          <button
            type="submit"
            className="auth-button"
          >
            Create Account
            <span>→</span>
          </button>

        </form>

        <p className="auth-switch">
          Already have an account?{" "}
          <Link to="/login">
            Login
          </Link>
        </p>

        <div className="admin-link">
          Are you an administrator?{" "}
          <Link to="/admin/signup">
            Admin Registration
          </Link>
        </div>

      </div>

    </main>
  );
}

export default Signup;