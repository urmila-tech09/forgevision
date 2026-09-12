import React from "react";
import { NavLink } from "react-router-dom";

function Sidebar() {
  return (
    <aside className="sidebar">

      <NavLink to="/">
        Home
      </NavLink>

      <NavLink to="/upload">
        Verify
      </NavLink>

      <NavLink to="/history">
        History
      </NavLink>

      <NavLink to="/insights">
        Insights
      </NavLink>

      <NavLink to="/about">
        About
      </NavLink>

    </aside>
  );
}

export default Sidebar;