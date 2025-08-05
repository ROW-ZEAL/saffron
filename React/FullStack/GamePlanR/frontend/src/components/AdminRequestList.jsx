import React, { useState, useEffect } from 'react';
import { Box, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Button, Alert } from '@mui/material';

const AdminRequestList = () => {
  const [requests, setRequests] = useState([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchRequests = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/user/admin-requests/', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        if (data.errors) {
          const errorMessage = typeof data.errors === 'object' 
            ? Object.entries(data.errors)
                .map(([key, value]) => {
                  const errorValue = Array.isArray(value) ? value.join(', ') : value;
                  return `${key}: ${errorValue}`;
                })
                .join('\n')
            : data.errors;
          setError(errorMessage);
        } else {
          setError('Failed to load admin requests');
        }
        return;
      }

      setRequests(data);
      setError(''); // Clear any previous errors
    } catch (error) {
      console.error('Error fetching requests:', error);
      setError('Failed to load admin requests. Please try again.');
    }
  };

  useEffect(() => {
    fetchRequests();
  }, []);

  const handleAction = async (requestId, action) => {
    try {
      setError(''); // Clear previous errors
      setSuccess(''); // Clear previous success messages

      const response = await fetch(`http://127.0.0.1:8000/api/user/admin-request/${requestId}/${action}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      });

      const data = await response.json();

      if (!response.ok) {
        if (data.errors) {
          const errorMessage = typeof data.errors === 'object' 
            ? Object.entries(data.errors)
                .map(([key, value]) => {
                  const errorValue = Array.isArray(value) ? value.join(', ') : value;
                  return `${key}: ${errorValue}`;
                })
                .join('\n')
            : data.errors;
          setError(errorMessage);
        } else {
          setError(`Failed to ${action} request. Please try again.`);
        }
        return;
      }

      setSuccess(data.msg || `Request ${action}d successfully`);
      fetchRequests(); // Refresh the list
    } catch (error) {
      console.error(`Error ${action}ing request:`, error);
      setError(`An error occurred while ${action}ing the request. Please try again.`);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Admin Requests
      </Typography>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {success && <Alert severity="success" sx={{ mb: 2 }}>{success}</Alert>}

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Name</TableCell>
              <TableCell>Email</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Request Date</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {requests.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} align="center">
                  No admin requests found
                </TableCell>
              </TableRow>
            ) : (
              requests.map((request) => (
                <TableRow key={request.id}>
                  <TableCell>{request.user?.name || 'N/A'}</TableCell>
                  <TableCell>{request.user?.email || 'N/A'}</TableCell>
                  <TableCell>{request.status}</TableCell>
                  <TableCell>{new Date(request.request_date).toLocaleDateString()}</TableCell>
                  <TableCell>
                    {request.status === 'pending' && (
                      <Box>
                        <Button
                          variant="contained"
                          color="success"
                          onClick={() => handleAction(request.id, 'approve')}
                          sx={{ mr: 1 }}
                        >
                          Approve
                        </Button>
                        <Button
                          variant="contained"
                          color="error"
                          onClick={() => handleAction(request.id, 'reject')}
                        >
                          Reject
                        </Button>
                      </Box>
                    )}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
};

export default AdminRequestList;
