import React, { useEffect, useState } from 'react';
import { Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip } from '@mui/material';
import api from '../services/api';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    const fetchAlerts = async () => {
      try {
        const response = await api.get('/alerts');
        setAlerts(response.data);
      } catch (error) {
        console.error('Failed to fetch alerts:', error);
      }
    };
    fetchAlerts();
  }, []);

  const getSeverityColor = (severity) => {
    const colors = { critical: 'error', high: 'warning', medium: 'info', low: 'default' };
    return colors[severity] || 'default';
  };

  return (
    <div>
      <Typography variant="h4" gutterBottom>Alerts</Typography>
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Type</TableCell>
              <TableCell>Title</TableCell>
              <TableCell>Severity</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Time</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {alerts.map((alert) => (
              <TableRow key={alert.id}>
                <TableCell>{alert.alert_type}</TableCell>
                <TableCell>{alert.title}</TableCell>
                <TableCell><Chip label={alert.severity} color={getSeverityColor(alert.severity)} size="small" /></TableCell>
                <TableCell><Chip label={alert.status} size="small" /></TableCell>
                <TableCell>{new Date(alert.created_at).toLocaleString()}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </div>
  );
};

export default Alerts;
