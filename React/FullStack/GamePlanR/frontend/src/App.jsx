import { Navigate, Route, Routes } from "react-router-dom";
import { useSelector } from "react-redux";
import { createTheme, ThemeProvider } from "@mui/material";

// Pages & Components
import LoginReg from "./pages/auth/LoginReg";
import ResetPassword from "./pages/auth/ResetPassword";
import SendPasswordResetEmail from "./pages/auth/SendPasswordResetEmail"; // fixed trailing space
import Contact from "./pages/Contact";
import Dashboard from "./pages/Dashboard";
import Home from "./pages/Home";
import Layout from "./pages/Layout";
import AdminRegistration from "./components/AdminRegistration";
import AdminRequestList from "./components/AdminRequestList";
import AdminLogin from "./components/AdminLogin";
import AdminDashboard from "./components/AdminDashboard";

import { selectUserInfo } from "./features/userSlice";

// Create MUI theme
const theme = createTheme();

function App() {
  const access_token = useSelector((state) => state?.auth?.access_token);
  const userInfo = useSelector(selectUserInfo);

  const isAuthenticated = !!access_token;
  const isAdmin = userInfo?.is_admin === true;

  console.log("Auth State:", { access_token, isAuthenticated, userInfo, isAdmin });

  return (
    <ThemeProvider theme={theme}>
      <Routes>
        <Route path="/" element={<Layout />}>
          {/* Public Routes */}
          <Route
            index
            element={
              !isAuthenticated ? (
                <LoginReg />
              ) : isAdmin ? (
                <Navigate to="/admin-dashboard" />
              ) : (
                <Navigate to="/dashboard" />
              )
            }
          />
          <Route path="contact" element={<Contact />} />
          <Route
            path="login"
            element={
              !isAuthenticated ? (
                <LoginReg />
              ) : isAdmin ? (
                <Navigate to="/admin-dashboard" />
              ) : (
                <Navigate to="/dashboard" />
              )
            }
          />
          <Route path="sendpasswordresetemail" element={<SendPasswordResetEmail />} />
          <Route path="api/user/reset/:id/:token" element={<ResetPassword />} />

          {/* User Dashboard */}
          <Route
            path="dashboard"
            element={
              isAuthenticated ? (
                isAdmin ? (
                  <Navigate to="/admin-dashboard" />
                ) : (
                  <Dashboard />
                )
              ) : (
                <Navigate to="/login" />
              )
            }
          />

          {/* Admin Routes */}
          <Route path="admin-register" element={<AdminRegistration />} />
          <Route
            path="admin-login"
            element={
              !isAuthenticated ? (
                <AdminLogin />
              ) : isAdmin ? (
                <Navigate to="/admin-dashboard" />
              ) : (
                <Navigate to="/dashboard" />
              )
            }
          />
          <Route
            path="admin-requests"
            element={
              isAuthenticated && isAdmin ? (
                <AdminRequestList />
              ) : !isAuthenticated ? (
                <Navigate to="/admin-login" />
              ) : (
                <Navigate to="/dashboard" />
              )
            }
          />
          <Route
            path="admin-dashboard"
            element={
              isAuthenticated && isAdmin ? (
                <AdminDashboard />
              ) : !isAuthenticated ? (
                <Navigate to="/admin-login" />
              ) : (
                <Navigate to="/dashboard" />
              )
            }
          />
        </Route>

        {/* Fallback Route */}
        <Route path="*" element={<h1>Error 404 - Page Not Found</h1>} />
      </Routes>
    </ThemeProvider>
  );
}

export default App;
