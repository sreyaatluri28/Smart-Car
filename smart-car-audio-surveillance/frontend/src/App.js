import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Container, Box } from '@mui/material';
import Dashboard from './pages/Dashboard';
import Cars from './pages/Cars';
import Devices from './pages/Devices';
import Alerts from './pages/Alerts';
import AudioUpload from './pages/AudioUpload';
import User from './pages/User';
import Login from './pages/Login';
import Navigation from './components/Navigation';
import api from './services/api';

function App() {
  const [isAuthenticated, setIsAuthenticated] = React.useState(
    !!localStorage.getItem('access_token')
  );
  const [userRole, setUserRole] = React.useState(null);

  React.useEffect(() => {
    if (isAuthenticated) {
      fetchUserRole();
    }
  }, [isAuthenticated]);

  const fetchUserRole = async () => {
    try {
      const response = await api.get('/auth/me');
      setUserRole(response.data.role?.toLowerCase());
    } catch (error) {
      console.error('Failed to fetch user role:', error);
    }
  };

  const handleLogin = () => {
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setIsAuthenticated(false);
    setUserRole(null);
  };

  if (!isAuthenticated) {
    return <Login onLogin={handleLogin} />;
  }

  // Redirect based on role
  const getDefaultRoute = () => {
    if (userRole === 'car_owner') return '/user';
    return '/dashboard';
  };

  return (
    <Box sx={{ display: 'flex' }}>
      <Navigation onLogout={handleLogout} />
      <Box component="main" sx={{ flexGrow: 1, p: 3, mt: 8 }}>
        <Container maxWidth="xl">
          <Routes>
            <Route path="/" element={<Navigate to={getDefaultRoute()} />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/cars" element={<Cars />} />
            <Route path="/devices" element={<Devices />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/audio" element={<AudioUpload />} />
            <Route path="/user" element={<User />} />
            <Route path="*" element={<Navigate to={getDefaultRoute()} />} />
          </Routes>
        </Container>
      </Box>
    </Box>
  );
}

export default App;
