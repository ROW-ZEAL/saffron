import { CssBaseline, CircularProgress, Box } from "@mui/material";
import { Outlet } from "react-router-dom";
import { useSelector, useDispatch } from 'react-redux';
import { useEffect, useState } from 'react';
import { setUserInfo, selectUserInfo } from '../features/userSlice';
import Navbar from "../components/Navbar";
import UserNavbar from "../components/UserNavbar";
import AdminNavbar from "../components/AdminNavbar";
import Footer from "../components/Footer";

const Layout = () => {
  const dispatch = useDispatch();
  const access_token = useSelector(state => state?.auth?.access_token);
  const userInfo = useSelector(selectUserInfo);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initializeUserInfo = async () => {
      setLoading(true);
      try {
        if (access_token) {
          const storedName = localStorage.getItem('userName');
          const storedEmail = localStorage.getItem('userEmail');
          const storedIsAdmin = localStorage.getItem('userIsAdmin') === 'true';

          if (!storedName || !storedEmail) {
            throw new Error('Missing user information in local storage');
          }

          dispatch(setUserInfo({
            name: storedName,
            email: storedEmail,
            is_admin: storedIsAdmin,
          }));
        }
      } catch (error) {
        console.error('Error initializing user info:', error);
        // Clear invalid state
        localStorage.removeItem('userName');
        localStorage.removeItem('userEmail');
        localStorage.removeItem('userIsAdmin');
      } finally {
        setLoading(false);
      }
    };

    initializeUserInfo();
  }, [access_token, dispatch]);

  useEffect(() => {
    console.log('Current userInfo:', userInfo);
  }, [userInfo]);

  const renderNavbar = () => {
    if (!access_token || !userInfo) return <Navbar />;
    return userInfo.is_admin ? <AdminNavbar /> : <UserNavbar />;
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <>
      <CssBaseline />
      <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
        {renderNavbar()}
        <Box component="main" sx={{ flexGrow: 1, mt: 3 }}>
          <Outlet />
        </Box>
        <Footer />
      </Box>
    </>
  );
};

export default Layout;
