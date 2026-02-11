
import React, { useEffect, useState } from 'react';
import { Grid, Typography, Box, Card, CardContent, Avatar, LinearProgress, Chip, Button, Divider, List, ListItem, ListItemIcon, ListItemText } from '@mui/material';
import {
  DirectionsCar,
  Devices,
  Warning,
  CheckCircle,
  Security,
  Notifications,
  Speed,
  Cloud,
  VerifiedUser,
  LocationOn,
  GraphicEq,
  TrendingUp,
  Shield,
  FlashOn,
  Timeline,
  AutoGraph,
  CameraAlt,
  Storage,
  NetworkCheck,
  Psychology,
  Hearing,
  NotificationImportant,
  Build,
  Star,
  CheckCircleOutline
} from '@mui/icons-material';
import api from '../services/api';

const HeroSection = () => (
  <Box
    sx={{
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      borderRadius: 4,
      p: { xs: 4, md: 6 },
      mb: 4,
      color: 'white',
      position: 'relative',
      overflow: 'hidden',
      boxShadow: '0 20px 60px rgba(102, 126, 234, 0.4)',
      '&::before': {
        content: '""',
        position: 'absolute',
        top: '-50%',
        right: '-10%',
        width: '500px',
        height: '500px',
        background: 'rgba(255,255,255,0.1)',
        borderRadius: '50%',
      }
    }}
  >
    <Grid container spacing={4} alignItems="center">
      <Grid item xs={12} md={8}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <Security sx={{ fontSize: 40, mr: 2 }} />
          <Typography variant="overline" sx={{ fontSize: '0.9rem', letterSpacing: 2, fontWeight: 600 }}>
            NEXT-GENERATION VEHICLE SAFETY PLATFORM
          </Typography>
        </Box>
        <Typography variant="h3" fontWeight={800} mb={2} sx={{ lineHeight: 1.2 }}>
          Smart Car Audio Surveillance System
        </Typography>
        <Typography variant="h6" sx={{ opacity: 0.95, mb: 3, maxWidth: 700, lineHeight: 1.6 }}>
          Transform your fleet management with AI-powered audio detection, real-time alerts, and intelligent monitoring that keeps your vehicles and passengers safe 24/7.
        </Typography>
        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
          <Chip
            icon={<FlashOn />}
            label="Real-Time Detection"
            sx={{ bgcolor: 'rgba(255,255,255,0.25)', color: 'white', fontWeight: 600, px: 1 }}
          />
          <Chip
            icon={<Psychology />}
            label="AI-Powered Analytics"
            sx={{ bgcolor: 'rgba(255,255,255,0.25)', color: 'white', fontWeight: 600, px: 1 }}
          />
          <Chip
            icon={<Cloud />}
            label="Cloud-Based"
            sx={{ bgcolor: 'rgba(255,255,255,0.25)', color: 'white', fontWeight: 600, px: 1 }}
          />
        </Box>
      </Grid>
      <Grid item xs={12} md={4}>
        <Box
          sx={{
            textAlign: 'center',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            height: '100%',
          }}
        >
          <Box
            sx={{
              bgcolor: 'rgba(255,255,255,0.15)',
              borderRadius: '50%',
              p: 4,
              backdropFilter: 'blur(10px)',
            }}
          >
            <DirectionsCar sx={{ fontSize: 120 }} />
          </Box>
        </Box>
      </Grid>
    </Grid>
  </Box>
);

const StatCard = ({ title, value, icon, gradient, subtitle }) => (
  <Card
    sx={{
      height: '100%',
      background: gradient,
      color: 'white',
      position: 'relative',
      overflow: 'hidden',
      transition: 'all 0.3s ease',
      '&:hover': {
        transform: 'translateY(-8px)',
        boxShadow: '0 20px 40px rgba(0,0,0,0.2)',
      },
      '&::before': {
        content: '""',
        position: 'absolute',
        top: 0,
        right: 0,
        width: '150px',
        height: '150px',
        background: 'rgba(255,255,255,0.1)',
        borderRadius: '50%',
        transform: 'translate(50%, -50%)',
      }
    }}
  >
    <CardContent sx={{ position: 'relative', zIndex: 1, p: 3 }}>
      <Box display="flex" justifyContent="space-between" alignItems="flex-start">
        <Box flex={1}>
          <Typography variant="body2" sx={{ opacity: 0.9, fontWeight: 600, mb: 1, textTransform: 'uppercase', letterSpacing: 1 }}>
            {title}
          </Typography>
          <Typography variant="h3" sx={{ fontWeight: 700, mb: 0.5 }}>
            {value}
          </Typography>
          {subtitle && (
            <Typography variant="caption" sx={{ opacity: 0.85 }}>
              {subtitle}
            </Typography>
          )}
        </Box>
        <Avatar
          sx={{
            width: 56,
            height: 56,
            bgcolor: 'rgba(255,255,255,0.2)',
            boxShadow: '0 4px 14px rgba(0,0,0,0.15)',
          }}
        >
          {icon}
        </Avatar>
      </Box>
    </CardContent>
  </Card>
);

const FeatureCard = ({ icon, title, description, gradient, features }) => (
  <Card
    sx={{
      height: '100%',
      background: 'white',
      border: '1px solid #e5e7eb',
      transition: 'all 0.3s ease',
      '&:hover': {
        boxShadow: '0 12px 24px rgba(0,0,0,0.12)',
        transform: 'translateY(-6px)',
      }
    }}
  >
    <CardContent sx={{ p: 3 }}>
      <Box display="flex" alignItems="flex-start" mb={2}>
        <Avatar
          sx={{
            width: 56,
            height: 56,
            background: gradient,
            mr: 2,
            boxShadow: `0 4px 14px ${gradient}40`,
          }}
        >
          {icon}
        </Avatar>
        <Box flex={1}>
          <Typography variant="h6" fontWeight={700} mb={1} color="text.primary">
            {title}
          </Typography>
          <Typography variant="body2" color="textSecondary" lineHeight={1.7}>
            {description}
          </Typography>
        </Box>
      </Box>
      {features && features.length > 0 && (
        <Box mt={2} pt={2} borderTop="1px solid #e5e7eb">
          <List dense disablePadding>
            {features.map((feature, idx) => (
              <ListItem key={idx} disablePadding sx={{ py: 0.5 }}>
                <ListItemIcon sx={{ minWidth: 32 }}>
                  <CheckCircleOutline sx={{ fontSize: 18, color: '#667eea' }} />
                </ListItemIcon>
                <ListItemText
                  primary={feature}
                  primaryTypographyProps={{
                    variant: 'body2',
                    color: 'textSecondary',
                  }}
                />
              </ListItem>
            ))}
          </List>
        </Box>
      )}
    </CardContent>
  </Card>
);

const SystemHealthCard = ({ systemHealth }) => {
  const healthColor = systemHealth?.status === 'healthy' ? '#10b981' :
                      systemHealth?.status === 'warning' ? '#f59e0b' : '#ef4444';

  return (
    <Card
      sx={{
        background: 'linear-gradient(135deg, #667eea15 0%, #764ba215 100%)',
        border: `2px solid ${healthColor}`,
        height: '100%',
      }}
    >
      <CardContent sx={{ p: 3 }}>
        <Box display="flex" alignItems="center" mb={3}>
          <Shield sx={{ mr: 1.5, color: healthColor, fontSize: 32 }} />
          <Typography variant="h6" fontWeight={700}>
            System Health Monitor
          </Typography>
        </Box>
        <Box mb={3}>
          <Chip
            label={systemHealth?.status?.toUpperCase() || 'UNKNOWN'}
            sx={{
              bgcolor: healthColor,
              color: 'white',
              fontWeight: 700,
              fontSize: '0.875rem',
              px: 2,
              py: 2.5,
            }}
          />
        </Box>
        <Box mb={3}>
          <Box display="flex" justifyContent="space-between" mb={1}>
            <Typography variant="body2" fontWeight={600}>Vehicle Connectivity</Typography>
            <Typography variant="body2" fontWeight={700} color="primary">
              {systemHealth?.car_connectivity_percent || 0}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={systemHealth?.car_connectivity_percent || 0}
            sx={{
              height: 8,
              borderRadius: 1,
              bgcolor: '#e5e7eb',
              '& .MuiLinearProgress-bar': {
                borderRadius: 1,
                background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
              }
            }}
          />
        </Box>
        <Box mb={3}>
          <Box display="flex" justifyContent="space-between" mb={1}>
            <Typography variant="body2" fontWeight={600}>Device Connectivity</Typography>
            <Typography variant="body2" fontWeight={700} color="primary">
              {systemHealth?.device_connectivity_percent || 0}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={systemHealth?.device_connectivity_percent || 0}
            sx={{
              height: 8,
              borderRadius: 1,
              bgcolor: '#e5e7eb',
              '& .MuiLinearProgress-bar': {
                borderRadius: 1,
                background: 'linear-gradient(90deg, #4facfe 0%, #00f2fe 100%)',
              }
            }}
          />
        </Box>
        <Grid container spacing={2}>
          <Grid item xs={6}>
            <Box
              sx={{
                bgcolor: '#fef2f2',
                borderRadius: 2,
                p: 2,
                textAlign: 'center',
                border: '1px solid #fee2e2',
              }}
            >
              <Typography variant="h4" fontWeight={700} color="#dc2626">
                {systemHealth?.unresolved_alerts || 0}
              </Typography>
              <Typography variant="caption" color="textSecondary" fontWeight={600}>
                PENDING ALERTS
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6}>
            <Box
              sx={{
                bgcolor: '#fef3c7',
                borderRadius: 2,
                p: 2,
                textAlign: 'center',
                border: '1px solid #fde68a',
              }}
            >
              <Typography variant="h4" fontWeight={700} color="#d97706">
                {systemHealth?.critical_unresolved || 0}
              </Typography>
              <Typography variant="caption" color="textSecondary" fontWeight={600}>
                CRITICAL ISSUES
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );
};

const TodayActivityCard = ({ stats }) => (
  <Card
    sx={{
      background: 'linear-gradient(135deg, #f093fb15 0%, #f5576c15 100%)',
      border: '1px solid #e5e7eb',
      height: '100%',
    }}
  >
    <CardContent sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" mb={3}>
        <Timeline sx={{ mr: 1.5, color: '#667eea', fontSize: 32 }} />
        <Typography variant="h6" fontWeight={700}>
          Today's Activity Dashboard
        </Typography>
      </Box>
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <Box
            sx={{
              bgcolor: 'white',
              borderRadius: 2,
              p: 3,
              border: '1px solid #e5e7eb',
              textAlign: 'center',
            }}
          >
            <Typography variant="h2" fontWeight={700} sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }} mb={1}>
              {stats?.alerts?.today || 0}
            </Typography>
            <Typography variant="body2" color="textSecondary" fontWeight={600} textTransform="uppercase" letterSpacing={1}>
              Alerts Detected Today
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={6}>
          <Box
            sx={{
              bgcolor: 'white',
              borderRadius: 2,
              p: 2,
              border: '1px solid #e5e7eb',
              textAlign: 'center',
            }}
          >
            <Typography variant="h4" fontWeight={700} color="#10b981">
              {stats?.cars?.active || 0}
            </Typography>
            <Typography variant="caption" color="textSecondary" fontWeight={600}>
              Active Vehicles
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={6}>
          <Box
            sx={{
              bgcolor: 'white',
              borderRadius: 2,
              p: 2,
              border: '1px solid #e5e7eb',
              textAlign: 'center',
            }}
          >
            <Typography variant="h4" fontWeight={700} color="#0284c7">
              {stats?.devices?.online || 0}
            </Typography>
            <Typography variant="caption" color="textSecondary" fontWeight={600}>
              Devices Online
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={12}>
          <Divider sx={{ my: 1 }} />
          <Box display="flex" justifyContent="space-between" px={1}>
            <Typography variant="body2" color="textSecondary">
              Total Alerts: <strong>{stats?.alerts?.total || 0}</strong>
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Total Devices: <strong>{stats?.devices?.total || 0}</strong>
            </Typography>
          </Box>
        </Grid>
      </Grid>
    </CardContent>
  </Card>
);

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [systemHealth, setSystemHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAllData = async () => {
      try {
        const [statsRes, healthRes] = await Promise.all([
          api.get('/dashboard/stats'),
          api.get('/dashboard/system/health'),
        ]);

        setStats(statsRes.data);
        setSystemHealth(healthRes.data);
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAllData();
  }, []);

  if (loading) return (
    <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
      <Typography variant="h6" color="textSecondary">Loading dashboard...</Typography>
    </Box>
  );

  return (
    <Box>
      <HeroSection />

      <Grid container spacing={3}>
        {/* Main Stats Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Vehicles"
            value={stats?.cars?.total || 0}
            subtitle="Registered in system"
            icon={<DirectionsCar sx={{ fontSize: 28 }} />}
            gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Connected Cars"
            value={stats?.cars?.connected || 0}
            subtitle="Currently active"
            icon={<CheckCircle sx={{ fontSize: 28 }} />}
            gradient="linear-gradient(135deg, #10b981 0%, #059669 100%)"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="IoT Devices"
            value={stats?.devices?.online || 0}
            subtitle="Online & monitoring"
            icon={<Devices sx={{ fontSize: 28 }} />}
            gradient="linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Critical Alerts"
            value={stats?.alerts?.critical || 0}
            subtitle="Needs attention"
            icon={<Warning sx={{ fontSize: 28 }} />}
            gradient="linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
          />
        </Grid>

        {/* System Health and Activity */}
        <Grid item xs={12} md={6}>
          <SystemHealthCard systemHealth={systemHealth} />
        </Grid>
        <Grid item xs={12} md={6}>
          <TodayActivityCard stats={stats} />
        </Grid>

        {/* Core Capabilities Section */}
        <Grid item xs={12}>
          <Box my={3}>
            <Typography variant="h4" fontWeight={700} mb={1}>
              Core Platform Capabilities
            </Typography>
            <Typography variant="body1" color="textSecondary">
              Advanced features that power intelligent vehicle surveillance and safety monitoring
            </Typography>
          </Box>
        </Grid>

        <Grid item xs={12} md={6} lg={3}>
          <FeatureCard
            icon={<Hearing />}
            title="Intelligent Audio Detection"
            description="Advanced machine learning models continuously analyze acoustic patterns to identify 13+ categories of critical events including collisions, sirens, distress calls, and engine anomalies."
            gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            features={[
              'Real-time audio classification',
              '98% detection accuracy',
              'Multi-event recognition',
              'Adaptive learning algorithms'
            ]}
          />
        </Grid>

        <Grid item xs={12} md={6} lg={3}>
          <FeatureCard
            icon={<NotificationImportant />}
            title="Emergency Response System"
            description="Instant alert generation and multi-channel notification delivery ensures that critical events reach the right people at the right time, enabling rapid response."
            gradient="linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
            features={[
              'Multi-channel notifications',
              'Priority-based routing',
              'Automated escalation',
              'Response time tracking'
            ]}
          />
        </Grid>

        <Grid item xs={12} md={6} lg={3}>
          <FeatureCard
            icon={<LocationOn />}
            title="GPS & Location Services"
            description="High-precision GPS tracking with geofencing capabilities provides complete visibility into vehicle locations, routes, and movement patterns across your entire fleet."
            gradient="linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
            features={[
              'Real-time GPS tracking',
              'Geofence management',
              'Route history & replay',
              'Location-based alerts'
            ]}
          />
        </Grid>

        <Grid item xs={12} md={6} lg={3}>
          <FeatureCard
            icon={<AutoGraph />}
            title="Analytics & Insights"
            description="Comprehensive data analytics and visualization tools transform raw sensor data into actionable insights for fleet optimization and safety improvements."
            gradient="linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
            features={[
              'Customizable dashboards',
              'Trend analysis & forecasting',
              'Automated reporting',
              'Performance metrics'
            ]}
          />
        </Grid>

        {/* Technology Stack Section */}
        <Grid item xs={12}>
          <Box my={3}>
            <Typography variant="h4" fontWeight={700} mb={1}>
              Enterprise-Grade Technology Infrastructure
            </Typography>
            <Typography variant="body1" color="textSecondary">
              Built on modern, scalable architecture designed for reliability and performance
            </Typography>
          </Box>
        </Grid>

        <Grid item xs={12} md={4}>
          <FeatureCard
            icon={<Psychology />}
            title="AI & Machine Learning"
            description="State-of-the-art neural networks powered by TensorFlow and YAMNet deliver industry-leading accuracy in audio event detection and classification."
            gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            features={[
              'Deep learning models',
              'Continuous model training',
              'Edge computing support',
              'Explainable AI decisions'
            ]}
          />
        </Grid>

        <Grid item xs={12} md={4}>
          <FeatureCard
            icon={<Storage />}
            title="Scalable Data Architecture"
            description="Hybrid database architecture combining PostgreSQL for relational data and MongoDB for document storage ensures optimal performance at any scale."
            gradient="linear-gradient(135deg, #10b981 0%, #059669 100%)"
            features={[
              'Multi-database architecture',
              'Automated data partitioning',
              'High-availability clustering',
              'Data backup & recovery'
            ]}
          />
        </Grid>

        <Grid item xs={12} md={4}>
          <FeatureCard
            icon={<NetworkCheck />}
            title="Real-Time Event Streaming"
            description="Apache Kafka-powered event streaming architecture processes millions of events per second with guaranteed delivery and fault tolerance."
            gradient="linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
            features={[
              'Event-driven architecture',
              'Message queue processing',
              'Stream analytics',
              'Exactly-once semantics'
            ]}
          />
        </Grid>

        {/* Security & Compliance Section */}
        <Grid item xs={12}>
          <Box my={3}>
            <Typography variant="h4" fontWeight={700} mb={1}>
              Security, Privacy & Compliance
            </Typography>
            <Typography variant="body1" color="textSecondary">
              Industry-leading security measures to protect your data and ensure regulatory compliance
            </Typography>
          </Box>
        </Grid>

        <Grid item xs={12} md={3}>
          <FeatureCard
            icon={<VerifiedUser />}
            title="Access Control"
            description="Multi-tier role-based access control ensures users only access data and features appropriate to their role within the organization."
            gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
          />
        </Grid>

        <Grid item xs={12} md={3}>
          <FeatureCard
            icon={<Security />}
            title="Data Encryption"
            description="End-to-end encryption for data in transit and at rest using industry-standard AES-256 encryption protocols."
            gradient="linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
          />
        </Grid>

        <Grid item xs={12} md={3}>
          <FeatureCard
            icon={<Cloud />}
            title="Cloud Infrastructure"
            description="Deployed on AWS with multi-region support, auto-scaling, and 99.9% uptime SLA for mission-critical operations."
            gradient="linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
          />
        </Grid>

        <Grid item xs={12} md={3}>
          <FeatureCard
            icon={<Speed />}
            title="Performance Optimization"
            description="Redis caching, CDN delivery, and optimized queries ensure sub-second response times even under heavy load."
            gradient="linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
          />
        </Grid>

        {/* Call to Action */}
        <Grid item xs={12}>
          <Card
            sx={{
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              color: 'white',
              mt: 2,
              boxShadow: '0 20px 60px rgba(102, 126, 234, 0.4)',
            }}
          >
            <CardContent sx={{ p: 5 }}>
              <Grid container spacing={4} alignItems="center">
                <Grid item xs={12} md={8}>
                  <Box display="flex" alignItems="center" mb={2}>
                    <Star sx={{ fontSize: 40, mr: 2 }} />
                    <Typography variant="h4" fontWeight={700}>
                      Start Exploring the Platform
                    </Typography>
                  </Box>
                  <Typography variant="h6" sx={{ opacity: 0.95, mb: 3, lineHeight: 1.6 }}>
                    Navigate through the sidebar to access all platform features. Manage your vehicle fleet, configure IoT devices, monitor real-time alerts, review analytics, and customize your surveillance system settings.
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
                    <Button
                      variant="contained"
                      size="large"
                      startIcon={<DirectionsCar />}
                      sx={{
                        bgcolor: 'white',
                        color: '#667eea',
                        fontWeight: 700,
                        px: 4,
                        py: 1.5,
                        '&:hover': { bgcolor: '#f3f4f6', transform: 'translateY(-2px)' },
                        transition: 'all 0.3s ease',
                      }}
                      href="/cars"
                    >
                      Manage Vehicles
                    </Button>
                    <Button
                      variant="outlined"
                      size="large"
                      startIcon={<Warning />}
                      sx={{
                        borderColor: 'white',
                        color: 'white',
                        fontWeight: 700,
                        px: 4,
                        py: 1.5,
                        '&:hover': { borderColor: 'white', bgcolor: 'rgba(255,255,255,0.15)', transform: 'translateY(-2px)' },
                        transition: 'all 0.3s ease',
                      }}
                      href="/alerts"
                    >
                      View Alerts
                    </Button>
                    <Button
                      variant="outlined"
                      size="large"
                      startIcon={<Devices />}
                      sx={{
                        borderColor: 'white',
                        color: 'white',
                        fontWeight: 700,
                        px: 4,
                        py: 1.5,
                        '&:hover': { borderColor: 'white', bgcolor: 'rgba(255,255,255,0.15)', transform: 'translateY(-2px)' },
                        transition: 'all 0.3s ease',
                      }}
                      href="/devices"
                    >
                      Configure Devices
                    </Button>
                  </Box>
                </Grid>
                <Grid item xs={12} md={4}>
                  <Box
                    sx={{
                      textAlign: 'center',
                      bgcolor: 'rgba(255,255,255,0.15)',
                      borderRadius: 3,
                      p: 4,
                      backdropFilter: 'blur(10px)',
                    }}
                  >
                    <Build sx={{ fontSize: 100, opacity: 0.9, mb: 2 }} />
                    <Typography variant="h6" fontWeight={600}>
                      Full Platform Access
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
