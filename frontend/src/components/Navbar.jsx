import React from "react";
import { Link, useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();

  const user = localStorage.getItem("forgevision_user");
  const admin = localStorage.getItem("forgevision_admin");

  const handleLogout = () => {
    localStorage.removeItem("forgevision_user");
    localStorage.removeItem("forgevision_admin");
    navigate("/");
  };

  return (
    <header className="navbar">

      {/* Logo */}
      <Link to="/" className="logo">
        <span className="logo-diamond">◆</span>
        ForgeVision
      </Link>

      {/* Center navigation */}
      <nav className="nav-center">
        <Link to="/">Home</Link>
        <a href="/#how-it-works">How It Works</a>
      </nav>

      {/* Right actions */}
      <div className="nav-actions">

        {user || admin ? (
          <>
            <Link
              to={admin ? "/admin/dashboard" : "/upload"}
              className="nav-dashboard"
            >
              {admin ? "Admin Dashboard" : "Dashboard"}
            </Link>

            <button
              className="nav-login"
              onClick={handleLogout}
            >
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="nav-login">
              Login
            </Link>

            <Link to="/signup" className="nav-signup">
              Sign Up
            </Link>
          </>
        )}

      </div>

    </header>
  );
}

export default Navbar;