import React from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { Button } from "@mui/material";
import logo1 from "../assets/logo1.png"; // ✅ Adjust the path if needed

const Navbar = () => {
  const navigate = useNavigate();

  return (
    <div className="flex items-center justify-between px-6 py-4 border-b border-gray-300 shadow-sm sticky top-0 bg-white z-50">
      {/* Logo */}
      <img
        onClick={() => navigate("/")}
        className="w-16 h-10 object-contain cursor-pointer"
        src={logo1}
        alt="Logo"
      />

      {/* Center Menu */}
      <div className="flex gap-6 items-center justify-center">
        <Button
          component={NavLink}
          to="/"
          style={{ textTransform: "none" }}
          sx={{ color: "#333" }}
        >
          Home
        </Button>
        <Button
          component={NavLink}
          to="/contact"
          style={{ textTransform: "none" }}
          sx={{ color: "#333" }}
        >
          Contact
        </Button>
      </div>

      {/* Right Side - Admin Login and User Login */}
      <div className="flex gap-4">
        <Button
          component={NavLink}
          to="/admin-login"
          style={{ textTransform: "none" }}
          sx={{
            color: "white",
            backgroundColor: "#1976d2",
            '&:hover': {
              backgroundColor: "#1565c0"
            }
          }}
        >
          Admin Login
        </Button>
        <Button
          component={NavLink}
          to="/login"
          style={{ textTransform: "none" }}
          sx={{ color: "#333" }}
        >
          User Login
        </Button>
      </div>
    </div>
  );
};

export default Navbar;
