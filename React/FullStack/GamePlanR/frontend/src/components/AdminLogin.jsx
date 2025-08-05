import React, { useState } from 'react';
import { TextField, Button, Paper, Typography, Box, Alert } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { setUserToken } from '../features/authSlice';
import { setUserInfo } from '../features/userSlice';
import { storeToken } from '../services/LocalStorageService';

const AdminLogin = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      const response = await fetch('http://127.0.0.1:8000/api/user/admin-login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (!response.ok) {
        let errorMessage = 'Login failed. Please try again.';
        
        if (data.error) {
          errorMessage = data.error;
        } else if (data.errors) {
          if (typeof data.errors === 'object') {
            errorMessage = Object.entries(data.errors)
              .map(([field, message]) => {
                if (Array.isArray(message)) {
                  return `${field}: ${message.join(', ')}`;
                }
                if (typeof message === 'object') {
                  return `${field}: ${Object.values(message).join(', ')}`;
                }
                return `${field}: ${message}`;
              })
              .join('\\n');
          } else {
            errorMessage = data.errors;
          }
        }
        
        setError(errorMessage);
        return;
      }

      console.log('Login Response:', data);

      // Store tokens
      storeToken(data.token);
      
      // Clear any existing user info
      localStorage.removeItem('userRole');
      localStorage.removeItem('userName');
      localStorage.removeItem('userEmail');
      localStorage.removeItem('userIsAdmin');
      
      // Update Redux state with token
      dispatch(setUserToken({
        access_token: data.token.access
      }));
      
      const userInfo = {
        email: data.user.email,
        name: data.user.name,
        is_admin: data.user.is_admin // Use the value from backend
      };

      // Store user info in Redux
      dispatch(setUserInfo(userInfo));

      // Store user info in localStorage
      localStorage.setItem('userEmail', data.user.email);
      localStorage.setItem('userName', data.user.name);
      localStorage.setItem('userIsAdmin', data.user.is_admin.toString());
      
      // Debug log
      console.log('Setting admin info:', userInfo);

      setSuccess('Login successful! Redirecting...');
      
      // Redirect to admin dashboard
      setTimeout(() => {
        navigate('/admin-dashboard');
      }, 1500);

    } catch (error) {
      console.error('Login error:', error);
      setError('An error occurred during login. Please try again.');
    }
  };

  return (
    <Box
      sx={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        minHeight: '100vh',
        backgroundColor: '#f5f5f5'
      }}
    >
      <Paper
        elevation={3}
        sx={{
          p: 4,
          width: '100%',
          maxWidth: 400,
          backgroundColor: 'white'
        }}
      >
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h5" component="h1">
            Admin Login
          </Typography>
          <Button
            variant="outlined"
            color="primary"
            onClick={() => navigate('/admin-register')}
          >
            Register
          </Button>
        </Box>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        {success && <Alert severity="success" sx={{ mb: 2 }}>{success}</Alert>}

        <form onSubmit={handleSubmit}>
          <TextField
            fullWidth
            margin="normal"
            label="Email"
            name="email"
            type="email"
            value={formData.email}
            onChange={handleChange}
            required
          />
          <TextField
            fullWidth
            margin="normal"
            label="Password"
            name="password"
            type="password"
            value={formData.password}
            onChange={handleChange}
            required
          />
          <Box sx={{ mt: 2 }}>
          <Button
            variant="contained"
            color="primary"
            fullWidth
            type="submit"
            disabled={loading}
            sx={{ mb: 2 }}
          >
            {loading ? 'Logging in...' : 'Login'}
          </Button>
          <Box sx={{ textAlign: 'center' }}>
            <Typography variant="body2" color="textSecondary">
              Don't have an admin account?{' '}
              <Button
                color="primary"
                onClick={() => navigate('/admin-register')}
                sx={{ textTransform: 'none' }}
              >
                Register here
              </Button>
            </Typography>
          </Box>
        </Box>
        </form>
      </Paper>
    </Box>
  );
};

export default AdminLogin;
