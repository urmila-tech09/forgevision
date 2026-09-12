import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function AdminSignup() {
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

    const admin = {
      name: form.name,
      email: form.email,
    };

    localStorage.setItem(
      "forgevision_registered_admin",
      JSON.stringify(admin)
    );

    localStorage.setItem(
      "forgevision_admin",
      JSON.stringify(admin)
    );

    navigate("/admin/dashboard");
  };

  return (
    <main className="auth-page">

      <div className="auth-container">

        <div className="auth-label">
          ADMIN ACCESS
        </div>

        <h1>
          Create
          <br />
          <span>Admin Account</span>
        </h1>

        <p className="auth-description">
          Register an administrator account for ForgeVision
          management and verification oversight.
        </p>

        <form
          className="auth-form"
          onSubmit={handleSubmit}
        >

          <div className="form-group">
            <label>Administrator Name</label>

            <input
              type="text"
              name="name"
              placeholder="Enter administrator name"
              value={form.name}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Admin Email</label>

            <input
              type="email"
              name="email"
              placeholder="Enter admin email"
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
              placeholder="Confirm password"
              value={form.confirmPassword}
              onChange={handleChange}
            />
          </div>

          <button
            type="submit"
            className="auth-button"
          >
            Create Admin Account
            <span>→</span>
          </button>

        </form>

        <p className="auth-switch">
          Already an admin?{" "}
          <Link to="/admin/login">
            Admin Login
          </Link>
        </p>

        <div className="admin-link">
          Regular user?{" "}
          <Link to="/signup">
            User Registration
          </Link>
        </div>

      </div>

    </main>
  );
}

export default AdminSignup;