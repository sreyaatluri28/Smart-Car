import React from 'react';
import { AppBar, Toolbar, Typography, IconButton, Drawer, List, ListItem, ListItemIcon, ListItemText, ListItemButton } from '@mui/material';
import { Menu as MenuIcon, Dashboard as DashboardIcon, DirectionsCar, Devices, Warning, Logout, AudioFile, Person } from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import api from '../services/api';

const Navigation = ({ onLogout }) => {
  const [open, setOpen] = React.useState(false);
  const [currentUser, setCurrentUser] = React.useState(null);
  const navigate = useNavigate();
  const location = useLocation();

  React.useEffect(() => {
    fetchCurrentUser();
  }, []);

  const fetchCurrentUser = async () => {
    try {
      const response = await api.get('/auth/me');
      setCurrentUser(response.data);
    } catch (error) {
      console.error('Failed to fetch current user:', error);
    }
  };

  const getMenuItems = () => {
    const userRole = currentUser?.role?.toLowerCase();
    
    // Admin menu
    if (userRole === 'admin') {
      return [
        { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard', roles: ['admin'] },
        { text: 'Cars', icon: <DirectionsCar />, path: '/cars', roles: ['admin'] },
        { text: 'Devices', icon: <Devices />, path: '/devices', roles: ['admin'] },
        { text: 'Audio Upload', icon: <AudioFile />, path: '/audio', roles: ['admin'] },
        { text: 'Alerts', icon: <Warning />, path: '/alerts', roles: ['admin'] },
      ];
    }
    
    // Car owner menu - only My Dashboard
    if (userRole === 'car_owner') {
      return [
        { text: 'My Dashboard', icon: <Person />, path: '/user', roles: ['car_owner'] },
      ];
    }
    
    // IOT Team menu
    if (userRole === 'iot_team') {
      return [
        { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard', roles: ['iot_team'] },
        { text: 'Devices', icon: <Devices />, path: '/devices', roles: ['iot_team'] },
      ];
    }
    
    // Service Staff menu
    if (userRole === 'service_staff') {
      return [
        { text: 'Dashboard', icon: <DashboardIcon />, path: '/dashboard', roles: ['service_staff'] },
        { text: 'Alerts', icon: <Warning />, path: '/alerts', roles: ['service_staff'] },
      ];
    }
    
    // Default empty menu
    return [];
  };

  const menuItems = getMenuItems();

  return (
    <>
      <AppBar 
        position="fixed" 
        elevation={0}
        sx={{ 
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          backdropFilter: 'blur(10px)',
          borderBottom: '1px solid rgba(255,255,255,0.1)',
        }}
      >
        <Toolbar sx={{ py: 1 }}>
          <IconButton 
            edge="start" 
            color="inherit" 
            onClick={() => setOpen(!open)} 
            sx={{ 
              mr: 2,
              '&:hover': {
                backgroundColor: 'rgba(255,255,255,0.1)',
              }
            }}
          >
            <MenuIcon />
          </IconButton>
          <Typography 
            variant="h6" 
            sx={{ 
              flexGrow: 1, 
              fontWeight: 700,
              letterSpacing: '-0.02em',
              display: 'flex',
              alignItems: 'center',
              gap: 1,
            }}
          >
            <span style={{ fontSize: '1.5rem' }}>🚗</span>
            Smart Car Audio Surveillance
          </Typography>
          {currentUser && (
            <Typography 
              variant="body2" 
              sx={{ 
                mr: 2, 
                px: 2, 
                py: 0.5, 
                borderRadius: 2,
                backgroundColor: 'rgba(255,255,255,0.15)',
                fontWeight: 500,
              }}
            >
              {currentUser.full_name || currentUser.username}
            </Typography>
          )}
          <IconButton 
            color="inherit" 
            onClick={onLogout}
            sx={{
              '&:hover': {
                backgroundColor: 'rgba(255,255,255,0.1)',
              }
            }}
          >
            <Logout />
          </IconButton>
        </Toolbar>
      </AppBar>
      <Drawer 
        open={open} 
        onClose={() => setOpen(false)}
        PaperProps={{
          sx: {
            width: 280,
            background: 'linear-gradient(180deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
          }
        }}
      >
        <List sx={{ width: 280, mt: 2, px: 2 }}>
          <ListItem sx={{ mb: 3, mt: 2 }}>
            <Typography variant="h6" sx={{ fontWeight: 700, color: 'white' }}>
              Menu
            </Typography>
          </ListItem>
          {menuItems.map((item) => (
            <ListItem key={item.text} disablePadding sx={{ mb: 1 }}>
              <ListItemButton 
                selected={location.pathname === item.path} 
                onClick={() => { navigate(item.path); setOpen(false); }}
                sx={{
                  borderRadius: 2,
                  color: 'white',
                  '&.Mui-selected': {
                    backgroundColor: 'rgba(255,255,255,0.25)',
                    '&:hover': {
                      backgroundColor: 'rgba(255,255,255,0.3)',
                    }
                  },
                  '&:hover': {
                    backgroundColor: 'rgba(255,255,255,0.15)',
                  },
                  transition: 'all 0.2s ease-in-out',
                }}
              >
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  {item.icon}
                </ListItemIcon>
                <ListItemText 
                  primary={item.text} 
                  primaryTypographyProps={{ fontWeight: 500 }}
                />
              </ListItemButton>
            </ListItem>
          ))}
        </List>
      </Drawer>
    </>
  );
};

export default Navigation;
