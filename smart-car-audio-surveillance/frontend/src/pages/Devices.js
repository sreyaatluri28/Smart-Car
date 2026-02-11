import React, { useEffect, useState } from 'react';
import { 
  Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip,
  Button, Dialog, DialogTitle, DialogContent, DialogActions, TextField, MenuItem,
  IconButton, Tooltip, Box, Alert
} from '@mui/material';
import { Wifi, Settings, PowerSettingsNew } from '@mui/icons-material';
import api from '../services/api';

const Devices = () => {
  const [devices, setDevices] = useState([]);
  const [wifiDialogOpen, setWifiDialogOpen] = useState(false);
  const [controlDialogOpen, setControlDialogOpen] = useState(false);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [wifiConfig, setWifiConfig] = useState({ ssid: '', password: '', security_type: 'WPA2', auto_connect: true });
  const [controlCommand, setControlCommand] = useState('start_recording');
  const [message, setMessage] = useState({ type: '', text: '' });

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      const response = await api.get('/devices');
      setDevices(response.data);
    } catch (error) {
      console.error('Failed to fetch devices:', error);
    }
  };

  const handleWifiConfigure = async () => {
    try {
      await api.post(`/devices/${selectedDevice.id}/wifi/configure`, wifiConfig);
      setMessage({ type: 'success', text: 'Wi-Fi configured successfully!' });
      setWifiDialogOpen(false);
      fetchDevices();
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to configure Wi-Fi' });
    }
  };

  const handleDeviceControl = async () => {
    try {
      await api.post(`/devices/${selectedDevice.id}/control`, { 
        command: controlCommand,
        parameters: controlCommand === 'start_recording' ? { duration_seconds: 300, quality: 'high' } : {}
      });
      setMessage({ type: 'success', text: `Command '${controlCommand}' sent successfully!` });
      setControlDialogOpen(false);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || 'Failed to send command' });
    }
  };

  return (
    <div>
      <Typography variant="h4" gutterBottom>IOT Devices</Typography>
      
      {message.text && (
        <Alert severity={message.type} onClose={() => setMessage({ type: '', text: '' })} sx={{ mb: 2 }}>
          {message.text}
        </Alert>
      )}

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Device ID</TableCell>
              <TableCell>Name</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>IP Address</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {devices.map((device) => (
              <TableRow key={device.id}>
                <TableCell>{device.device_id}</TableCell>
                <TableCell>{device.device_name}</TableCell>
                <TableCell>{device.device_type}</TableCell>
                <TableCell>
                  <Chip label={device.status} color={device.status === 'online' ? 'success' : 'default'} size="small" />
                </TableCell>
                <TableCell>{device.ip_address || 'N/A'}</TableCell>
                <TableCell>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Tooltip title="Configure Wi-Fi">
                      <IconButton 
                        size="small" 
                        color="primary"
                        onClick={() => { setSelectedDevice(device); setWifiDialogOpen(true); }}
                      >
                        <Wifi />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Device Control">
                      <IconButton 
                        size="small" 
                        color="secondary"
                        onClick={() => { setSelectedDevice(device); setControlDialogOpen(true); }}
                        disabled={device.status !== 'online'}
                      >
                        <Settings />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Wi-Fi Configuration Dialog */}
      <Dialog open={wifiDialogOpen} onClose={() => setWifiDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Configure Wi-Fi for {selectedDevice?.device_name}</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="SSID (Network Name)"
            value={wifiConfig.ssid}
            onChange={(e) => setWifiConfig({ ...wifiConfig, ssid: e.target.value })}
            margin="normal"
          />
          <TextField
            fullWidth
            label="Password"
            type="password"
            value={wifiConfig.password}
            onChange={(e) => setWifiConfig({ ...wifiConfig, password: e.target.value })}
            margin="normal"
          />
          <TextField
            fullWidth
            select
            label="Security Type"
            value={wifiConfig.security_type}
            onChange={(e) => setWifiConfig({ ...wifiConfig, security_type: e.target.value })}
            margin="normal"
          >
            <MenuItem value="WPA2">WPA2</MenuItem>
            <MenuItem value="WPA3">WPA3</MenuItem>
            <MenuItem value="WEP">WEP</MenuItem>
          </TextField>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setWifiDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleWifiConfigure} variant="contained" color="primary">
            Configure Wi-Fi
          </Button>
        </DialogActions>
      </Dialog>

      {/* Device Control Dialog */}
      <Dialog open={controlDialogOpen} onClose={() => setControlDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Control {selectedDevice?.device_name}</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            select
            label="Command"
            value={controlCommand}
            onChange={(e) => setControlCommand(e.target.value)}
            margin="normal"
          >
            <MenuItem value="start_recording">Start Recording</MenuItem>
            <MenuItem value="stop_recording">Stop Recording</MenuItem>
            <MenuItem value="reboot">Reboot Device</MenuItem>
            <MenuItem value="update_firmware">Update Firmware</MenuItem>
          </TextField>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setControlDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleDeviceControl} variant="contained" color="secondary">
            Send Command
          </Button>
        </DialogActions>
      </Dialog>
    </div>
  );
};

export default Devices;
