import React, { useEffect, useState } from 'react';
import {
  Typography,
  Paper,
  Box,
  Card,
  CardContent,
  Grid,
  Chip,
  Alert as MuiAlert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material';
import api from '../services/api';

const User = () => {
  const [currentUser, setCurrentUser] = useState(null);
  const [userCars, setUserCars] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchUserData();
  }, []);

  const fetchUserData = async () => {
    try {
      // Get current user
      const userResponse = await api.get('/auth/me');
      setCurrentUser(userResponse.data);

      // Get user's cars
      const carsResponse = await api.get('/cars/');
      const myCars = carsResponse.data.filter(
        (car) => car.owner_id === userResponse.data.id
      );
      setUserCars(myCars);

      // Get alerts for user's cars
      const carIds = myCars.map((car) => car.id);
      if (carIds.length > 0) {
        const alertsResponse = await api.get('/alerts/');
        const myAlerts = alertsResponse.data.filter((alert) =>
          carIds.includes(alert.car_id)
        );
        setAlerts(myAlerts);
      }
    } catch (error) {
      console.error('Failed to fetch user data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'error',
      high: 'warning',
      medium: 'info',
      low: 'default',
    };
    return colors[severity] || 'default';
  };

  const getStatusColor = (status) => {
    const colors = {
      new: 'error',
      acknowledged: 'warning',
      resolved: 'success',
    };
    return colors[status] || 'default';
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
        <Typography>Loading...</Typography>
      </Box>
    );
  }

  return (
    <div>
      <Typography variant="h4" gutterBottom>
        My Dashboard
      </Typography>

      <Grid container spacing={3}>
        {/* User Info */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Profile
              </Typography>
              <Typography>
                <strong>Name:</strong> {currentUser?.username}
              </Typography>
              <Typography>
                <strong>Email:</strong> {currentUser?.email}
              </Typography>
              <Typography>
                <strong>Role:</strong> {currentUser?.role}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Stats */}
        <Grid item xs={12} md={8}>
          <Grid container spacing={2}>
            <Grid item xs={6} sm={3}>
              <Card>
                <CardContent>
                  <Typography variant="h4">{userCars.length}</Typography>
                  <Typography color="textSecondary">My Cars</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card>
                <CardContent>
                  <Typography variant="h4">{alerts.length}</Typography>
                  <Typography color="textSecondary">Total Alerts</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card>
                <CardContent>
                  <Typography variant="h4" color="error">
                    {alerts.filter((a) => a.status === 'new').length}
                  </Typography>
                  <Typography color="textSecondary">New Alerts</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card>
                <CardContent>
                  <Typography variant="h4" color="warning.main">
                    {
                      alerts.filter(
                        (a) => a.severity === 'critical' || a.severity === 'high'
                      ).length
                    }
                  </Typography>
                  <Typography color="textSecondary">Critical/High</Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Grid>

        {/* My Cars List */}
        <Grid item xs={12}>
          <Paper>
            <Box sx={{ p: 2 }}>
              <Typography variant="h6" gutterBottom>
                My Cars
              </Typography>
            </Box>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>VIN</TableCell>
                    <TableCell>Make & Model</TableCell>
                    <TableCell>Year</TableCell>
                    <TableCell>License Plate</TableCell>
                    <TableCell>Subscription</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Connection</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {userCars.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={7} align="center">
                        <Typography color="textSecondary">
                          No cars assigned to you yet
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ) : (
                    userCars.map((car) => (
                      <TableRow key={car.id}>
                        <TableCell>
                          <Typography variant="body2" sx={{ fontFamily: 'monospace', fontSize: '0.75rem' }}>
                            {car.vin}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2">
                            <strong>{car.make}</strong> {car.model}
                          </Typography>
                        </TableCell>
                        <TableCell>{car.year}</TableCell>
                        <TableCell>
                          <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                            {car.license_plate}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          {car.subscription_plan && car.subscription_plan !== 'none' ? (
                            <Chip 
                              label={car.subscription_plan.toUpperCase()} 
                              color={
                                car.subscription_plan === 'premium' ? 'secondary' : 
                                car.subscription_plan === 'standard' ? 'primary' : 
                                'default'
                              }
                              size="small" 
                            />
                          ) : (
                            <Chip label="None" size="small" variant="outlined" />
                          )}
                        </TableCell>
                        <TableCell>
                          <Chip 
                            label={car.is_active ? 'Active' : 'Inactive'} 
                            color={car.is_active ? 'success' : 'default'} 
                            size="small" 
                          />
                        </TableCell>
                        <TableCell>
                          <Chip 
                            label={car.is_connected ? 'Connected' : 'Offline'} 
                            color={car.is_connected ? 'success' : 'error'} 
                            size="small" 
                          />
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>

        {/* Alert Locations Map with Car Icon */}
        {alerts.filter((a) => a.latitude && a.longitude).length > 0 && (
          <Grid item xs={12}>
            <Paper sx={{ p: 2 }}>
              <Typography variant="h6" gutterBottom>
                Alert Locations Map
              </Typography>
              <Box sx={{ width: '100%', height: 500, border: '1px solid #ddd', borderRadius: 1, position: 'relative' }}>
                <iframe
                  width="100%"
                  height="100%"
                  style={{ border: 0 }}
                  loading="lazy"
                  src={`https://maps.google.com/maps?q=${alerts[0].latitude},${alerts[0].longitude}&t=m&z=15&output=embed&iwloc=near`}
                />
                <Box sx={{ 
                  position: 'absolute', 
                  top: 10, 
                  left: 10, 
                  bgcolor: 'white', 
                  p: 1, 
                  borderRadius: 1,
                  boxShadow: 2,
                  fontSize: '2rem'
                }}>
                  🚗
                </Box>
              </Box>
              <Typography variant="caption" color="textSecondary" sx={{ mt: 1, display: 'block' }}>
                🚗 Alert detected at: {alerts[0].latitude.toFixed(4)}, {alerts[0].longitude.toFixed(4)} - {alerts[0].location_address}
              </Typography>
            </Paper>
          </Grid>
        )}

        {/* Recent Alerts Table */}
        <Grid item xs={12}>
          <Paper>
            <Box sx={{ p: 2 }}>
              <Typography variant="h6" gutterBottom>
                Recent Alerts
              </Typography>
            </Box>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Car</TableCell>
                    <TableCell>Alert Type</TableCell>
                    <TableCell>Title</TableCell>
                    <TableCell>Severity</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Confidence</TableCell>
                    <TableCell>Location</TableCell>
                    <TableCell>Time</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {alerts.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={8} align="center">
                        <Typography color="textSecondary">
                          No alerts found
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ) : (
                    alerts.slice(0, 10).map((alert) => {
                      const car = userCars.find((c) => c.id === alert.car_id);
                      return (
                        <TableRow key={alert.id}>
                          <TableCell>
                            {car?.make} {car?.model}
                            <br />
                            <Typography variant="caption" color="textSecondary">
                              {car?.vin}
                            </Typography>
                          </TableCell>
                          <TableCell>{alert.alert_type}</TableCell>
                          <TableCell>{alert.title}</TableCell>
                          <TableCell>
                            <Chip
                              label={alert.severity}
                              color={getSeverityColor(alert.severity)}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={alert.status}
                              color={getStatusColor(alert.status)}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            {alert.confidence_score
                              ? `${(alert.confidence_score * 100).toFixed(1)}%`
                              : 'N/A'}
                          </TableCell>
                          <TableCell>
                            {alert.latitude && alert.longitude ? (
                              <Box>
                                <a 
                                  href={`https://www.google.com/maps?q=${alert.latitude},${alert.longitude}`}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  style={{ textDecoration: 'none' }}
                                >
                                  <Chip 
                                    label="View on Map 🗺️" 
                                    color="primary" 
                                    size="small" 
                                    clickable
                                    sx={{ cursor: 'pointer' }}
                                  />
                                </a>
                                <Typography variant="caption" sx={{ fontFamily: 'monospace', display: 'block', mt: 0.5 }}>
                                  {alert.latitude.toFixed(4)}, {alert.longitude.toFixed(4)}
                                </Typography>
                                {alert.location_address && (
                                  <Typography variant="caption" color="textSecondary">
                                    {alert.location_address}
                                  </Typography>
                                )}
                              </Box>
                            ) : (
                              <Typography variant="caption" color="textSecondary">
                                No location
                              </Typography>
                            )}
                          </TableCell>
                          <TableCell>
                            {new Date(alert.created_at).toLocaleString()}
                          </TableCell>
                        </TableRow>
                      );
                    })
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>
      </Grid>
    </div>
  );
};

export default User;
