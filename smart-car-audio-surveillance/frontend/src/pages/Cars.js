import React, { useEffect, useState } from 'react';
import { 
  Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip,
  Button, Dialog, DialogTitle, DialogContent, DialogActions, TextField, MenuItem,
  IconButton, Tooltip, Box, Alert, Grid, Select, FormControl, InputLabel, Card, CardContent,
  Switch, FormControlLabel
} from '@mui/material';
import { Subscriptions, Settings, FilterList, AssignmentInd } from '@mui/icons-material';
import api from '../services/api';

const Cars = () => {
  const [cars, setCars] = useState([]);
  const [filteredCars, setFilteredCars] = useState([]);
  const [users, setUsers] = useState([]);
  const [currentUser, setCurrentUser] = useState(null);
  const [filters, setFilters] = useState({
    make: 'all',
    status: 'all',
    connection: 'all',
    subscription: 'all',
    year: 'all'
  });
  const [subscribeDialogOpen, setSubscribeDialogOpen] = useState(false);
  const [configureDialogOpen, setConfigureDialogOpen] = useState(false);
  const [assignDialogOpen, setAssignDialogOpen] = useState(false);
  const [selectedCar, setSelectedCar] = useState(null);
  const [subscription, setSubscription] = useState({ service_type: 'audio_monitoring', plan: 'premium', auto_renew: true });
  const [configuration, setConfiguration] = useState({ 
    surveillance_enabled: true, 
    audio_monitoring_enabled: true,
    alert_notifications_enabled: true,
    recording_quality: 'high',
    storage_retention_days: 30
  });
  const [assignData, setAssignData] = useState({
    owner_id: '',
    subscription_plan: 'basic',
    is_active: true,
    audio_surveillance_enabled: false
  });
  const [message, setMessage] = useState({ type: '', text: '' });

  useEffect(() => {
    fetchCars();
    fetchUsers();
    fetchCurrentUser();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [cars, filters]);

  const fetchCars = async () => {
    try {
      const response = await api.get('/cars', {
        params: { _t: new Date().getTime() } // Cache buster
      });
      setCars(response.data);
    } catch (error) {
      console.error('Failed to fetch cars:', error);
      setMessage({ type: 'error', text: 'Failed to load cars' });
    }
  };

  const fetchUsers = async () => {
    try {
      const response = await api.get('/auth/users');
      setUsers(response.data.filter(u => u.role?.toLowerCase() === 'car_owner'));
    } catch (error) {
      console.error('Failed to fetch users:', error);
    }
  };

  const fetchCurrentUser = async () => {
    try {
      const response = await api.get('/auth/me');
      setCurrentUser(response.data);
    } catch (error) {
      console.error('Failed to fetch current user:', error);
    }
  };

  const applyFilters = () => {
    let filtered = [...cars];

    if (filters.make !== 'all') {
      filtered = filtered.filter(car => car.make === filters.make);
    }
    if (filters.status !== 'all') {
      filtered = filtered.filter(car => filters.status === 'active' ? car.is_active : !car.is_active);
    }
    if (filters.connection !== 'all') {
      filtered = filtered.filter(car => filters.connection === 'connected' ? car.is_connected : !car.is_connected);
    }
    if (filters.subscription !== 'all') {
      filtered = filtered.filter(car => {
        const plan = car.subscription_plan?.toLowerCase() || 'none';
        
        if (filters.subscription === 'premium') return plan === 'premium';
        if (filters.subscription === 'standard') return plan === 'standard';
        if (filters.subscription === 'basic') return plan === 'basic';
        if (filters.subscription === 'none') return plan === 'none' || !car.subscription_plan;
        
        return false;
      });
    }
    if (filters.year !== 'all') {
      filtered = filtered.filter(car => car.year.toString() === filters.year);
    }

    setFilteredCars(filtered);
  };

  const getUniqueValues = (field) => {
    return [...new Set(cars.map(car => car[field]))].sort();
  };

  const handleSubscribe = async () => {
    try {
      await api.post('/cars/services/subscribe', { car_id: selectedCar.id, ...subscription });
      setMessage({ type: 'success', text: `Successfully subscribed to ${subscription.service_type} service!` });
      setSubscribeDialogOpen(false);
      fetchCars();
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to subscribe' });
    }
  };

  const handleConfigure = async () => {
    try {
      await api.put(`/cars/${selectedCar.id}/configure`, configuration);
      setMessage({ type: 'success', text: 'Car service configuration updated successfully!' });
      setConfigureDialogOpen(false);
      fetchCars();
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to configure' });
    }
  };

  const handleAssignCar = async () => {
    try {
      const updateData = {
        owner_id: assignData.owner_id ? parseInt(assignData.owner_id) : null,
        subscription_plan: assignData.subscription_plan,
        is_active: assignData.is_active,
        is_connected: assignData.audio_surveillance_enabled, // Link connection to audio surveillance
        configuration: {
          ...selectedCar.configuration,
          audio_surveillance_enabled: assignData.audio_surveillance_enabled
        }
      };
      
      await api.put(`/cars/${selectedCar.id}`, updateData);
      
      const isAssigned = assignData.owner_id;
      const wasAssigned = selectedCar.owner_id;
      
      let successMessage = 'Car updated successfully!';
      if (!wasAssigned && isAssigned) {
        successMessage = 'Car assigned successfully!';
      } else if (wasAssigned && !isAssigned) {
        successMessage = 'Car unassigned successfully!';
      } else if (wasAssigned && isAssigned) {
        successMessage = 'Car assignment updated successfully!';
      }
      
      setMessage({ type: 'success', text: successMessage });
      setAssignDialogOpen(false);
      
      // Force refresh with cache buster
      await fetchCars();
      
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to update car' });
    }
  };

  const handleUnassignCar = async () => {
    try {
      const updateData = {
        owner_id: null,
        subscription_plan: 'basic',
        is_active: false,
        is_connected: false, // Disconnect when unassigning
        configuration: {
          ...selectedCar.configuration,
          audio_surveillance_enabled: false
        }
      };
      
      await api.put(`/cars/${selectedCar.id}`, updateData);
      setMessage({ type: 'success', text: 'Car unassigned successfully!' });
      setAssignDialogOpen(false);
      
      // Force refresh
      await fetchCars();
      
      setTimeout(() => setMessage({ type: '', text: '' }), 5000);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to unassign car' });
    }
  };

  return (
    <div>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4">Smart Cars</Typography>
        <Chip 
          icon={<FilterList />} 
          label={`${filteredCars.length} of ${cars.length} cars`} 
          color="primary" 
        />
      </Box>
      
      {message.text && (
        <Alert severity={message.type} onClose={() => setMessage({ type: '', text: '' })} sx={{ mb: 2 }}>
          {message.text}
        </Alert>
      )}

      {/* Filter Section */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <FilterList sx={{ mr: 1, verticalAlign: 'middle' }} />
            Filter Options
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={2.4}>
              <FormControl fullWidth size="small">
                <InputLabel>Make</InputLabel>
                <Select
                  value={filters.make}
                  label="Make"
                  onChange={(e) => setFilters({ ...filters, make: e.target.value })}
                >
                  <MenuItem value="all">All Makes</MenuItem>
                  {getUniqueValues('make').map(make => (
                    <MenuItem key={make} value={make}>{make}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={2.4}>
              <FormControl fullWidth size="small">
                <InputLabel>Status</InputLabel>
                <Select
                  value={filters.status}
                  label="Status"
                  onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                >
                  <MenuItem value="all">All Status</MenuItem>
                  <MenuItem value="active">Active</MenuItem>
                  <MenuItem value="inactive">Inactive</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={2.4}>
              <FormControl fullWidth size="small">
                <InputLabel>Connection</InputLabel>
                <Select
                  value={filters.connection}
                  label="Connection"
                  onChange={(e) => setFilters({ ...filters, connection: e.target.value })}
                >
                  <MenuItem value="all">All</MenuItem>
                  <MenuItem value="connected">Connected</MenuItem>
                  <MenuItem value="offline">Offline</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={2.4}>
              <FormControl fullWidth size="small">
                <InputLabel>Subscription</InputLabel>
                <Select
                  value={filters.subscription}
                  label="Subscription"
                  onChange={(e) => setFilters({ ...filters, subscription: e.target.value })}
                >
                  <MenuItem value="all">All Plans</MenuItem>
                  <MenuItem value="subscribed">Subscribed</MenuItem>
                  <MenuItem value="unsubscribed">No Subscription</MenuItem>
                  <MenuItem value="premium">Premium</MenuItem>
                  <MenuItem value="standard">Standard</MenuItem>
                  <MenuItem value="basic">Basic</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={2.4}>
              <FormControl fullWidth size="small">
                <InputLabel>Year</InputLabel>
                <Select
                  value={filters.year}
                  label="Year"
                  onChange={(e) => setFilters({ ...filters, year: e.target.value })}
                >
                  <MenuItem value="all">All Years</MenuItem>
                  {getUniqueValues('year').map(year => (
                    <MenuItem key={year} value={year.toString()}>{year}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Cars Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell><strong>VIN</strong></TableCell>
              <TableCell><strong>Make/Model</strong></TableCell>
              <TableCell><strong>Year</strong></TableCell>
              <TableCell><strong>Color</strong></TableCell>
              <TableCell><strong>License</strong></TableCell>
              <TableCell><strong>Subscription</strong></TableCell>
              <TableCell><strong>Status</strong></TableCell>
              <TableCell><strong>Connection</strong></TableCell>
              <TableCell><strong>Actions</strong></TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredCars.length === 0 ? (
              <TableRow>
                <TableCell colSpan={9} align="center">
                  <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
                    No cars found matching the selected filters
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              filteredCars.map((car) => {
                // Get subscription plan directly from car object
                const subscriptionPlan = car.subscription_plan?.toLowerCase() || 'none';
                
                return (
                  <TableRow key={car.id} hover>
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
                      <Chip label={car.color} size="small" variant="outlined" />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                        {car.license_plate}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      {subscriptionPlan !== 'none' ? (
                        <Chip 
                          label={subscriptionPlan.toUpperCase()} 
                          color={
                            subscriptionPlan === 'premium' ? 'secondary' : 
                            subscriptionPlan === 'standard' ? 'primary' : 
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
                    <TableCell>
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        {currentUser?.role?.toLowerCase() === 'admin' && (
                          <Tooltip title="Assign Car to User">
                            <IconButton 
                              size="small" 
                              color="info"
                              onClick={() => { 
                                setSelectedCar(car);
                                setAssignData({
                                  owner_id: car.owner_id || '',
                                  subscription_plan: car.subscription_plan || 'basic',
                                  is_active: car.is_active !== undefined ? car.is_active : true,
                                  audio_surveillance_enabled: car.configuration?.audio_surveillance_enabled || false
                                });
                                setAssignDialogOpen(true); 
                              }}
                            >
                              <AssignmentInd />
                            </IconButton>
                          </Tooltip>
                        )}
                      </Box>
                    </TableCell>
                  </TableRow>
                );
              })
            )}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Assign Car Dialog */}
      <Dialog open={assignDialogOpen} onClose={() => setAssignDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          {selectedCar?.owner_id ? 'Update' : 'Assign'} Car Assignment - {selectedCar?.make} {selectedCar?.model} ({selectedCar?.vin})
        </DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            select
            label="Assign to User"
            value={assignData.owner_id}
            onChange={(e) => setAssignData({ ...assignData, owner_id: e.target.value })}
            margin="normal"
            helperText="Select a car owner to assign this vehicle"
          >
            <MenuItem value="">
              <em>Unassigned</em>
            </MenuItem>
            {users.map((user) => (
              <MenuItem key={user.id} value={user.id}>
                {user.username} ({user.email})
              </MenuItem>
            ))}
          </TextField>
          
          <TextField
            fullWidth
            select
            label="Subscription Plan"
            value={assignData.subscription_plan}
            onChange={(e) => setAssignData({ ...assignData, subscription_plan: e.target.value })}
            margin="normal"
          >
            <MenuItem value="basic">Basic</MenuItem>
            <MenuItem value="standard">Standard</MenuItem>
            <MenuItem value="premium">Premium</MenuItem>
          </TextField>

          <FormControlLabel
            control={
              <Switch
                checked={assignData.is_active}
                onChange={(e) => setAssignData({ ...assignData, is_active: e.target.checked })}
                color="success"
              />
            }
            label="Active Status"
            sx={{ mt: 2 }}
          />

          <FormControlLabel
            control={
              <Switch
                checked={assignData.audio_surveillance_enabled}
                onChange={(e) => setAssignData({ ...assignData, audio_surveillance_enabled: e.target.checked })}
                color="error"
              />
            }
            label="Enable Audio Surveillance"
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAssignDialogOpen(false)}>Cancel</Button>
          {selectedCar?.owner_id && (
            <Button onClick={handleUnassignCar} variant="outlined" color="warning">
              Unassign
            </Button>
          )}
          <Button onClick={handleAssignCar} variant="contained" color="info">
            {selectedCar?.owner_id ? 'Update' : 'Assign Car'}
          </Button>
        </DialogActions>
      </Dialog>
    </div>
  );
};

export default Cars;
