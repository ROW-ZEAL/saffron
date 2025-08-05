import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { unSetUserToken } from '../features/authSlice';
import { unsetUserInfo } from '../features/userSlice';
import { removeToken } from '../services/LocalStorageService';
import { AppBar, Toolbar, Button, Menu, MenuItem, IconButton, Box } from '@mui/material';
import AccountCircleIcon from '@mui/icons-material/AccountCircle';
import NotificationsIcon from '@mui/icons-material/Notifications';
import logo1 from '../assets/logo1.png';

const UserNavbar = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const [profileAnchorEl, setProfileAnchorEl] = useState(null);

  const handleLogout = () => {
    dispatch(unsetUserInfo({ name: '', email: '' }));
    dispatch(unSetUserToken({ access_token: null }));
    removeToken();
    navigate('/login');
  };

  const handleProfileMenuOpen = (event) => {
    setProfileAnchorEl(event.currentTarget);
  };

  const handleProfileMenuClose = () => {
    setProfileAnchorEl(null);
  };

  return (
    <AppBar position="static" color="default" elevation={1}>
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        {/* Logo */}
        <img
          onClick={() => navigate('/')}
          style={{ width: '64px', height: '40px', objectFit: 'contain', cursor: 'pointer' }}
          src={logo1}
          alt="Logo"
        />

        {/* Main Navigation Links */}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            component={NavLink}
            to="/"
            sx={{ color: 'text.primary' }}
          >
            Home
          </Button>
          <Button
            component={NavLink}
            to="/dashboard"
            sx={{ color: 'text.primary' }}
          >
            Dashboard
          </Button>
          <Button
            component={NavLink}
            to="/venues"
            sx={{ color: 'text.primary' }}
          >
            Venues
          </Button>
          <Button
            component={NavLink}
            to="/bookings"
            sx={{ color: 'text.primary' }}
          >
            Bookings
          </Button>
        </Box>

        {/* Right Section */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <IconButton color="inherit">
            <NotificationsIcon />
          </IconButton>
          
          <IconButton
            onClick={handleProfileMenuOpen}
            color="inherit"
          >
            <AccountCircleIcon />
          </IconButton>

          <Menu
            anchorEl={profileAnchorEl}
            open={Boolean(profileAnchorEl)}
            onClose={handleProfileMenuClose}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'right',
            }}
            transformOrigin={{
              vertical: 'top',
              horizontal: 'right',
            }}
          >
            <MenuItem onClick={() => { navigate('/profile'); handleProfileMenuClose(); }}>
              View Profile
            </MenuItem>
            <MenuItem onClick={() => { navigate('/booking-history'); handleProfileMenuClose(); }}>
              Booking History
            </MenuItem>
            <MenuItem onClick={() => { navigate('/favorites'); handleProfileMenuClose(); }}>
              Favorites
            </MenuItem>
            <MenuItem onClick={() => { navigate('/reviews'); handleProfileMenuClose(); }}>
              Reviews & Ratings
            </MenuItem>
            <MenuItem onClick={() => { navigate('/notifications'); handleProfileMenuClose(); }}>
              Notifications
            </MenuItem>
            <MenuItem onClick={handleLogout}>
              Logout
            </MenuItem>
          </Menu>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default UserNavbar;
