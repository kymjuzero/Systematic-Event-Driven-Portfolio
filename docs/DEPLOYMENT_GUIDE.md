# BAI Funds Financial Analytics Dashboard - Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying the BAI Funds Financial Analytics Dashboard using Docker with optimized multi-stage builds and BuildKit integration.

## Prerequisites

### System Requirements

**Minimum Requirements:**
- CPU: 2 cores
- RAM: 4GB
- Storage: 20GB
- Network: Stable internet connection

**Recommended Requirements:**
- CPU: 4+ cores
- RAM: 8GB+
- Storage: 50GB+ SSD
- Network: High-speed internet connection

### Software Dependencies

**Required:**
- Docker 20.10+ with BuildKit enabled
- Docker Compose 2.0+

**Optional (for development):**
- Node.js 18+
- Python 3.11+
- Git

### Network Requirements

**Ports:**
- 5000: Backend API port
- 80: HTTP (Frontend via Nginx)
- 443: HTTPS (with Nginx)

**Firewall Rules:**
- Allow inbound traffic on ports 80, 443, 5000
- Allow outbound traffic for package downloads
- Allow internal communication between containers

## Docker Architecture

### Multi-Stage Build Strategy

The application uses optimized multi-stage Docker builds:

```
Frontend Build:
├── deps stage: Install npm dependencies with cache mounts
├── builder stage: Build production assets
└── production stage: Nginx with built assets

Backend Build:
├── deps stage: Install Python dependencies with cache mounts
└── runtime stage: Minimal runtime with only necessary components
```

### BuildKit Features

- **Cache Mounts**: Persistent dependency caching across builds
- **Parallel Builds**: Faster multi-service builds
- **Inline Caching**: Optimized layer reuse
- **Syntax 1.4**: Advanced Dockerfile features

## Deployment Methods

### Method 1: Docker Compose Deployment (Recommended)

The fastest and most reliable way to deploy using optimized Docker builds.

#### Step 1: Verify Environment
```bash
# Check Docker version
docker --version
docker-compose --version

# Enable BuildKit (if not already enabled)
export DOCKER_BUILDKIT=1

# Verify Docker daemon is running
docker info
```

#### Step 2: Deploy
```bash
# Navigate to project directory
cd BAI Funds-Financial-Dashboard-Complete

# Start all services
docker-compose up -d

# Check deployment status
docker-compose ps

# View logs
docker-compose logs -f
```

#### Step 3: Verify Deployment
```bash
# Check health endpoints
curl http://localhost:5000/api/health
curl http://localhost:80

# Check container status
docker-compose ps

# View resource usage
docker stats
```

### Method 2: Individual Service Deployment

For more control over individual services.

#### Frontend Deployment
```bash
# Build frontend only
docker-compose build frontend

# Start frontend service
docker-compose up -d frontend

# Check frontend logs
docker-compose logs -f frontend
```

#### Backend Deployment
```bash
# Build backend only
docker-compose build backend

# Start backend service
docker-compose up -d backend

# Check backend logs
docker-compose logs -f backend
```

### Method 3: Production Docker Compose

For production environments with additional services.

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  frontend:
    build: 
      context: ./frontend
      dockerfile: Dockerfile
      args:
        BUILDKIT_INLINE_CACHE: 1
    ports:
      - "80:80"
    restart: unless-stopped
    environment:
      - NODE_ENV=production

  backend:
    build: 
      context: ./backend
      dockerfile: Dockerfile
      args:
        BUILDKIT_INLINE_CACHE: 1
    ports:
      - "5000:5000"
    restart: unless-stopped
    environment:
      - FLASK_ENV=production
      - FLASK_DEBUG=false
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/data:/app/data

  # Add Redis for caching
  redis:
    image: redis:7-alpine
    restart: unless-stopped
    volumes:
      - redis_data:/data

  # Add PostgreSQL for data persistence
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: baifunds
      POSTGRES_USER: baifunds_user
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  redis_data:
  postgres_data:
```

### Method 4: Kubernetes Deployment

For production environments requiring high availability and scalability.

#### Prerequisites
- Kubernetes cluster (1.20+)
- kubectl configured
- Helm 3+ (optional)

#### Step 1: Prepare Namespace
```bash
# Create namespace
kubectl create namespace bai-funds-financial

# Set as default
kubectl config set-context --current --namespace=bai-funds-financial
```

#### Step 2: Deploy Application
```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get deployments
kubectl get pods
kubectl get services
```

## Environment Configuration

### Environment Variables

Create a `.env` file with the following variables:

```bash
# Application Configuration
FLASK_ENV=production
FLASK_DEBUG=false
PORT=5000
PYTHONPATH=/app

# Security Configuration
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=https://financial-dashboard.bai-funds.ca

# Database Configuration (if using database)
DATABASE_URL=postgresql://user:password@localhost:5432/baifunds

# File Upload Configuration
MAX_CONTENT_LENGTH=52428800  # 50MB
UPLOAD_FOLDER=/app/uploads

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=/app/logs/application.log

# Monitoring Configuration
SENTRY_DSN=your-sentry-dsn-here
PROMETHEUS_ENABLED=true

# Cache Configuration
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600

# Docker Build Configuration
BUILDKIT_INLINE_CACHE=1
DOCKER_BUILDKIT=1
```

### Docker Compose Configuration

Example `docker-compose.override.yml` for custom configurations:

```yaml
version: '3.8'

services:
  frontend:
    environment:
      - NODE_ENV=production
    volumes:
      - ./nginx-custom.conf:/etc/nginx/nginx.conf
    ports:
      - "8080:80"  # Custom port mapping
    
  backend:
    environment:
      - FLASK_ENV=production
      - LOG_LEVEL=DEBUG
    volumes:
      - ./custom-config:/app/config
      - ./logs:/app/logs
    ports:
      - "5001:5000"  # Custom port mapping
```

## Production Deployment

### Security Hardening

#### 1. SSL/TLS Configuration
```bash
# Generate SSL certificates (using Let's Encrypt)
certbot certonly --webroot -w /var/www/html -d financial-dashboard.bai-funds.ca

# Update Nginx configuration
cp nginx-ssl.conf /etc/nginx/sites-available/financial-dashboard
nginx -t && systemctl reload nginx
```

#### 2. Firewall Configuration
```bash
# Configure UFW firewall
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw enable
```

#### 3. Security Headers
Update Nginx configuration with security headers:
```nginx
add_header X-Frame-Options DENY;
add_header X-Content-Type-Options nosniff;
add_header X-XSS-Protection "1; mode=block";
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';";
```

### Performance Optimization

#### 1. Resource Limits
```yaml
# Docker Compose resource limits
services:
  frontend:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M

  backend:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

#### 2. Caching Configuration
```python
# Redis caching configuration
CACHE_CONFIG = {
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': 'redis://redis:6379/0',
    'CACHE_DEFAULT_TIMEOUT': 3600
}
```

#### 3. Database Optimization
```sql
-- PostgreSQL optimization
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
SELECT pg_reload_conf();
```

### Monitoring and Logging

#### 1. Application Monitoring
```yaml
# Prometheus monitoring
services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

#### 2. Log Aggregation
```yaml
# ELK Stack for log aggregation
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.8.0
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data

  logstash:
    image: docker.elastic.co/logstash/logstash:8.8.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf

  kibana:
    image: docker.elastic.co/kibana/kibana:8.8.0
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

### Backup and Recovery

#### 1. Data Backup
```bash
#!/bin/bash
# backup.sh - Automated backup script

BACKUP_DIR="/backups/$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"

# Backup uploaded files
tar -czf "$BACKUP_DIR/uploads.tar.gz" ./backend/uploads/

# Backup data files
tar -czf "$BACKUP_DIR/data.tar.gz" ./backend/data/

# Backup database (if using PostgreSQL)
docker-compose exec postgres pg_dump -U baifunds_user baifunds > "$BACKUP_DIR/database.sql"

# Backup configuration
cp -r .env "$BACKUP_DIR/"
cp -r docker-compose*.yml "$BACKUP_DIR/"

# Upload to cloud storage (optional)
aws s3 sync "$BACKUP_DIR" s3://bai-funds-backups/financial-dashboard/
```

#### 2. Disaster Recovery
```bash
#!/bin/bash
# restore.sh - Disaster recovery script

BACKUP_DATE=$1
BACKUP_DIR="/backups/$BACKUP_DATE"

# Stop services
docker-compose down

# Restore uploads
tar -xzf "$BACKUP_DIR/uploads.tar.gz" -C ./backend/

# Restore data
tar -xzf "$BACKUP_DIR/data.tar.gz" -C ./backend/

# Restore database
docker-compose exec postgres psql -U baifunds_user baifunds < "$BACKUP_DIR/database.sql"

# Restore configuration
cp "$BACKUP_DIR/.env" ./
cp "$BACKUP_DIR/docker-compose*.yml" ./

# Start services
docker-compose up -d
```

## Troubleshooting

### Common Issues

#### 1. BuildKit Issues
```bash
# Enable BuildKit
export DOCKER_BUILDKIT=1

# Check BuildKit status
docker buildx ls

# Clear build cache
docker builder prune
```

#### 2. Port Conflicts
```bash
# Find process using ports
lsof -i :80    # Mac/Linux
netstat -ano | findstr :80  # Windows

# Check Docker port usage
docker-compose ps

# Change ports in docker-compose.yml
```

#### 3. Memory Issues
```bash
# Check memory usage
docker stats

# Increase Docker memory limit
# Docker Desktop: Settings > Resources > Memory

# Add swap space (Linux)
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### 4. File Upload Issues
```bash
# Check disk space
df -h

# Check file permissions
ls -la backend/uploads/

# Fix permissions
chmod 755 backend/uploads/
chown -R 1000:1000 backend/uploads/
```

### Health Checks

#### Application Health
```bash
# Basic health check
curl -f http://localhost:5000/api/health

# Detailed health check
curl -s http://localhost:5000/api/health | jq '.'
```

#### Container Health
```bash
# Check container health
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# Inspect container
docker inspect bai-funds-financial-backend
```

#### Resource Usage
```bash
# Monitor resource usage
docker stats --no-stream

# Check logs for errors
docker logs --tail=100 bai-funds-financial-backend | grep ERROR
```

### Performance Tuning

#### 1. Docker Performance
```bash
# Enable BuildKit
export DOCKER_BUILDKIT=1

# Use BuildKit cache mounts
docker build --build-arg BUILDKIT_INLINE_CACHE=1 .

# Parallel builds
docker-compose build --parallel
```

#### 2. Application Performance
```python
# Enable profiling
PROFILE = True
PROFILE_DIR = '/app/profiles'

# Optimize database queries
SQLALCHEMY_ECHO = False
SQLALCHEMY_POOL_SIZE = 10
SQLALCHEMY_MAX_OVERFLOW = 20
```

#### 3. Web Server Performance
```nginx
# Nginx performance tuning
worker_processes auto;
worker_connections 1024;

# Enable gzip compression
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css application/json application/javascript;

# Enable caching
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

## Maintenance

### Regular Maintenance Tasks

#### Daily
- Check application health
- Monitor resource usage
- Review error logs

#### Weekly
- Update security patches
- Backup data
- Review performance metrics

#### Monthly
- Update dependencies
- Security audit
- Capacity planning review

### Update Procedures

#### Application Updates
```bash
# Pull latest changes
git pull origin main

# Rebuild and deploy
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Verify update
docker-compose ps
```

#### Security Updates
```bash
# Update base images
docker pull node:18-slim
docker pull python:3.11-slim
docker pull nginx:alpine

# Rebuild with updated base
docker-compose build --no-cache
docker-compose up -d
```

#### Docker Updates
```bash
# Update Docker Compose
docker-compose --version
# Download latest from: https://github.com/docker/compose/releases

# Update Docker Engine
# Follow instructions for your OS: https://docs.docker.com/engine/install/
```

## Support and Documentation

### Getting Help
- **Documentation**: Check README.md and docs/ directory
- **Logs**: Use `docker-compose logs -f` for application logs
- **Health Check**: Monitor `/api/health` endpoint
- **Issues**: Create GitHub issues for bugs

### Additional Resources
- [Docker Documentation](https://docs.docker.com/)
- [Docker BuildKit](https://docs.docker.com/develop/dev-best-practices/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)

### Contact Information
- **Technical Support**: BAI Funds IT Support Team
- **Emergency Contact**: On-call engineer
- **Documentation Updates**: Development Team

