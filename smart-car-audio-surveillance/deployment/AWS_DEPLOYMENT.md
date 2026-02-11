# AWS EC2 Deployment Guide

## Prerequisites

1. **AWS Account** with EC2 access
2. **EC2 Instance** (Recommended: t3.large or larger)
   - Ubuntu 22.04 LTS
   - At least 4GB RAM
   - 30GB+ storage
3. **Security Group** configured:
   - Port 22 (SSH)
   - Port 80 (HTTP)
   - Port 443 (HTTPS)
   - Port 8000 (Backend API)
   - Port 8001 (ML Service)
   - Port 8002 (IOT Manager)

## Step-by-Step Deployment

### 1. Launch EC2 Instance

```bash
# From AWS Console:
# - Choose Ubuntu 22.04 LTS AMI
# - Select t3.large instance type
# - Configure security group as above
# - Create and download key pair
```

### 2. Connect to EC2 Instance

```bash
chmod 400 your-key.pem
ssh -i your-key.pem ubuntu@your-ec2-public-ip
```

### 3. Run Deployment Script

```bash
# Download deployment script
wget https://raw.githubusercontent.com/YOUR_REPO/deployment/deploy.sh

# Make it executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

### 4. Configure Environment Variables

Edit `.env` file with production values:

```bash
nano .env
```

Required production settings:
- `SECRET_KEY`: Generate strong secret key
- `JWT_SECRET_KEY`: Generate strong JWT secret
- `DATABASE_URL`: PostgreSQL connection string
- `AWS_ACCESS_KEY_ID`: Your AWS access key
- `AWS_SECRET_ACCESS_KEY`: Your AWS secret key
- `AWS_S3_BUCKET`: Your S3 bucket name
- `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`: Email settings
- `TWILIO_*`: SMS notification settings (optional)

### 5. SSL Certificate (Optional but Recommended)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com

# Certificate will auto-renew
```

### 6. Start Services

```bash
cd smart-car-audio-surveillance
docker-compose up -d
```

### 7. Verify Deployment

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f

# Test endpoints
curl http://your-ec2-ip/health
curl http://your-ec2-ip:8000/health
curl http://your-ec2-ip:8001/health
curl http://your-ec2-ip:8002/health
```

## Accessing the Application

- **Frontend Dashboard**: `http://your-ec2-ip` or `https://your-domain.com`
- **Backend API Docs**: `http://your-ec2-ip:8000/docs`
- **ML Service**: `http://your-ec2-ip:8001`
- **IOT Manager**: `http://your-ec2-ip:8002`

## Database Setup

### Create Initial Admin User

```bash
docker-compose exec backend python -c "
from sqlalchemy.orm import Session
from config.database import SessionLocal, engine
from models.user import User, UserRole
from auth.utils import get_password_hash

db = SessionLocal()
admin = User(
    email='admin@example.com',
    username='admin',
    full_name='System Administrator',
    hashed_password=get_password_hash('admin123'),
    role=UserRole.ADMIN,
    is_active=True,
    is_verified=True
)
db.add(admin)
db.commit()
print('Admin user created!')
"
```

## Monitoring & Maintenance

### View Service Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ml_service
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Update Application

```bash
cd smart-car-audio-surveillance
git pull
docker-compose build
docker-compose up -d
```

### Backup Database

```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U postgres smart_car_db > backup_$(date +%Y%m%d).sql

# MongoDB backup
docker-compose exec mongodb mongodump --out /backup
```

### Restore Database

```bash
# PostgreSQL restore
cat backup.sql | docker-compose exec -T postgres psql -U postgres smart_car_db

# MongoDB restore
docker-compose exec mongodb mongorestore /backup
```

## Troubleshooting

### Services Not Starting

```bash
# Check logs
docker-compose logs

# Rebuild images
docker-compose build --no-cache
docker-compose up -d
```

### Database Connection Issues

```bash
# Check PostgreSQL status
docker-compose exec postgres psql -U postgres -c "SELECT 1"

# Check MongoDB status
docker-compose exec mongodb mongo --eval "db.adminCommand('ping')"
```

### Permission Issues

```bash
# Fix directory permissions
sudo chown -R $USER:$USER smart-car-audio-surveillance
```

## Security Best Practices

1. **Change default passwords** immediately
2. **Use SSL/TLS** for all connections
3. **Enable firewall** on EC2 instance
4. **Regular updates** of system and containers
5. **Monitor logs** for suspicious activity
6. **Backup regularly** (database and configurations)
7. **Use IAM roles** for AWS services instead of access keys
8. **Implement rate limiting** in production
9. **Enable CloudWatch** for monitoring
10. **Use secrets manager** for sensitive data

## Scaling Considerations

### Horizontal Scaling

- Use **AWS Load Balancer** to distribute traffic
- Deploy multiple backend/frontend instances
- Use **RDS** for managed PostgreSQL
- Use **ElastiCache** for managed Redis

### Vertical Scaling

- Upgrade to larger EC2 instance types (t3.xlarge, t3.2xlarge)
- Increase storage as needed
- Optimize Docker container resources

## Cost Optimization

- Use **Reserved Instances** for predictable workloads
- Enable **Auto Scaling** for variable demand
- Use **S3 Lifecycle** policies for old audio files
- Monitor with **AWS Cost Explorer**
- Use **Spot Instances** for ML processing

## Support

For issues and questions:
- Check logs: `docker-compose logs`
- Review documentation in `/docs`
- Contact support: support@smartcar-audio.com
