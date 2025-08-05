import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { unSetUserToken } from '../features/authSlice';
import { unsetUserInfo } from '../features/userSlice';
import { removeToken } from '../services/LocalStorageService';
import { AppBar, Toolbar, Button, Menu, MenuItem, Box } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import logo1 from '../assets/logo1.png';

const AdminNavbar = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const [venueAnchorEl, setVenueAnchorEl] = useState(null);
  const [bookingAnchorEl, setBookingAnchorEl] = useState(null);
  const [analyticsAnchorEl, setAnalyticsAnchorEl] = useState(null);

  const handleLogout = () => {
    dispatch(unsetUserInfo({ name: '', email: '' }));
    dispatch(unSetUserToken({ access_token: null }));
    removeToken();
    navigate('/login');
  };

  // Menu handlers
  const handleVenueMenuOpen = (event) => setVenueAnchorEl(event.currentTarget);
  const handleVenueMenuClose = () => setVenueAnchorEl(null);
  
  const handleBookingMenuOpen = (event) => setBookingAnchorEl(event.currentTarget);
  const handleBookingMenuClose = () => setBookingAnchorEl(null);
  
  const handleAnalyticsMenuOpen = (event) => setAnalyticsAnchorEl(event.currentTarget);
  const handleAnalyticsMenuClose = () => setAnalyticsAnchorEl(null);

  return (
    <AppBar position="static" color="default" elevation={1}>
      <Toolbar sx={{ justifyContent: 'space-between' }}>
        {/* Logo */}
        <img
          onClick={() => navigate('/admin-dashboard')}
          style={{ width: '64px', height: '40px', objectFit: 'contain', cursor: 'pointer' }}
          src={logo1}
          alt="Logo"
        />

        {/* Main Navigation Links */}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            component={NavLink}
            to="/admin-dashboard"
            sx={{ color: 'text.primary' }}
          >
            Dashboard
          </Button>

          {/* Venue Management Dropdown */}
          <Button
            onClick={handleVenueMenuOpen}
            sx={{ color: 'text.primary' }}
            endIcon={<ExpandMoreIcon />}
          >
            Venue Management
          </Button>
          <Menu
            anchorEl={venueAnchorEl}
            open={Boolean(venueAnchorEl)}
            onClose={handleVenueMenuClose}
          >
            <MenuItem onClick={() => { navigate('/manage-venues'); handleVenueMenuClose(); }}>
              Manage Venues
            </MenuItem>
            <MenuItem onClick={() => { navigate('/slot-management'); handleVenueMenuClose(); }}>
              Slot Management
            </MenuItem>
            <MenuItem onClick={() => { navigate('/discounts'); handleVenueMenuClose(); }}>
              Discounts & Offers
            </MenuItem>
          </Menu>

          {/* Bookings Dropdown */}
          <Button
            onClick={handleBookingMenuOpen}
            sx={{ color: 'text.primary' }}
            endIcon={<ExpandMoreIcon />}
          >
            Bookings
          </Button>
          <Menu
            anchorEl={bookingAnchorEl}
            open={Boolean(bookingAnchorEl)}
            onClose={handleBookingMenuClose}
          >
            <MenuItem onClick={() => { navigate('/booking-requests'); handleBookingMenuClose(); }}>
              Booking Requests
            </MenuItem>
            <MenuItem onClick={() => { navigate('/admin-booking-history'); handleBookingMenuClose(); }}>
              Booking History
            </MenuItem>
          </Menu>

          <Button
            component={NavLink}
            to="/user-management"
            sx={{ color: 'text.primary' }}
          >
            User Management
          </Button>

          {/* Analytics Dropdown */}
          <Button
            onClick={handleAnalyticsMenuOpen}
            sx={{ color: 'text.primary' }}
            endIcon={<ExpandMoreIcon />}
          >
            Analytics
          </Button>
          <Menu
            anchorEl={analyticsAnchorEl}
            open={Boolean(analyticsAnchorEl)}
            onClose={handleAnalyticsMenuClose}
          >
            <MenuItem onClick={() => { navigate('/revenue-reports'); handleAnalyticsMenuClose(); }}>
              Revenue Reports
            </MenuItem>
            <MenuItem onClick={() => { navigate('/occupancy-trends'); handleAnalyticsMenuClose(); }}>
              Occupancy & Trends
            </MenuItem>
            <MenuItem onClick={() => { navigate('/payments'); handleAnalyticsMenuClose(); }}>
              Payments
            </MenuItem>
          </Menu>
        </Box>

        {/* Logout Button */}
        <Button
          onClick={handleLogout}
          sx={{ color: 'error.main' }}
        >
          Logout
        </Button>
      </Toolbar>
    </AppBar>
  );
};

export default AdminNavbar;
