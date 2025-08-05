import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Paper,
  Grid,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Divider,
  Button,
  IconButton,
  Menu,
  MenuItem,
} from '@mui/material';
import { useSelector } from 'react-redux';
import { selectUserInfo } from '../features/userSlice';
import MoreVertIcon from '@mui/icons-material/MoreVert';

const AdminDashboard = () => {
  const navigate = useNavigate();
  const userInfo = useSelector(selectUserInfo);
  const [anchorEl, setAnchorEl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [bookings, setBookings] = useState([]);
  const [venues, setVenues] = useState([]);
  const [stats, setStats] = useState({
    totalBookings: 0,
    totalVenues: 0,
    activeVenues: 0,
    pendingRequests: 0,
  });

  useEffect(() => {
    if (!userInfo?.is_admin) {
      navigate('/login');
      return;
    }
    // Fetch bookings, venues, and stats when component mounts
    fetchDashboardData();
  }, [userInfo, navigate]);

  const fetchDashboardData = async () => {
    setLoading(true);
    setError(null);
    try {
      // Fetch bookings
      const bookingsResponse = await fetch('http://127.0.0.1:8000/api/bookings/recent/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });
      const bookingsData = await bookingsResponse.json();
      if (bookingsResponse.ok) {
        setBookings(bookingsData.slice(0, 5)); // Show only 5 recent bookings
      }

      // Fetch venues
      const venuesResponse = await fetch('http://127.0.0.1:8000/api/venues/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      });
      const venuesData = await venuesResponse.json();
      if (venuesResponse.ok) {
        setVenues(venuesData.slice(0, 5)); // Show only 5 venues
      }

      // Set stats
      setStats({
        totalBookings: bookingsData.length,
        totalVenues: venuesData.length,
        activeVenues: venuesData.filter(venue => venue.is_active).length,
        pendingRequests: 3, // This would come from your API
      });

    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setError('Failed to load dashboard data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleMenuClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, textAlign: 'center' }}>
        <Typography>Loading dashboard...</Typography>
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Alert severity="error">{error}</Alert>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h4" component="h1">
          Welcome, {userInfo?.name || 'Admin'}
        </Typography>
        <IconButton onClick={handleMenuClick}>
          <MoreVertIcon />
        </IconButton>
        <Menu
          anchorEl={anchorEl}
          open={Boolean(anchorEl)}
          onClose={handleMenuClose}
        >
          <MenuItem onClick={handleMenuClose}>Profile</MenuItem>
          <MenuItem onClick={handleMenuClose}>Settings</MenuItem>
        </Menu>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Bookings
              </Typography>
              <Typography variant="h5">{stats.totalBookings}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Venues
              </Typography>
              <Typography variant="h5">{stats.totalVenues}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Venues
              </Typography>
              <Typography variant="h5">{stats.activeVenues}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Pending Requests
              </Typography>
              <Typography variant="h5">{stats.pendingRequests}</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Activity */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">Recent Bookings</Typography>
              <Button color="primary">View All</Button>
            </Box>
            <List>
              {bookings.map((booking, index) => (
                <React.Fragment key={booking.id}>
                  <ListItem>
                    <ListItemText
                      primary={booking.venue_name}
                      secondary={`${booking.date} - ${booking.status}`}
                    />
                  </ListItem>
                  {index < bookings.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">Venues Overview</Typography>
              <Button color="primary">View All</Button>
            </Box>
            <List>
              {venues.map((venue, index) => (
                <React.Fragment key={venue.id}>
                  <ListItem>
                    <ListItemText
                      primary={venue.name}
                      secondary={`${venue.location} - ${venue.is_active ? 'Active' : 'Inactive'}`}
                    />
                  </ListItem>
                  {index < venues.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default AdminDashboard;
