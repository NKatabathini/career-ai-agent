# Career AI Agent - Production Deployment Guide

## Overview

This guide covers deploying the Career AI Agent to production using GitHub Container Registry (GHCR) and Docker Compose.

## Prerequisites

1. GitHub account with repository access
2. Docker installed (version 24+)
3. PostgreSQL knowledge
4. Domain name (recommended)
5. SSL certificate (recommended)

## Step 1: Prepare GitHub Container Registry

### 1.1 Create a Personal Access Token (PAT)

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Grant these scopes:
   - `write:packages` - Push container images
   - `read:packages` - Pull container images
   - `delete:packages` - Delete container images
4. Copy the token and save it securely

### 1.2 Configure Local Docker Login

```bash
echo YOUR_PAT | docker login ghcr.io -u YOUR_USERNAME --password-stdin
```

## Step 2: Build and Push Docker Image

### 2.1 Automatic (GitHub Actions)

The CI/CD pipeline in `.github/workflows/publish-docker.yml` automatically:
- Builds the Docker image on every push to `main` or `production`
- Tags with branch name, commit SHA, and version (for git tags)
- Pushes to `ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend`

**First-time setup:**
1. Push changes to GitHub: `git push origin main`
2. Navigate to your repository → Actions tab
3. Workflow should automatically trigger
4. Once complete, image is available at GHCR

### 2.2 Manual Build

```bash
# Navigate to backend directory
cd backend

# Build with production Dockerfile
docker build -f Dockerfile.prod -t ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:latest .

# Push to GHCR
docker push ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:latest
```

## Step 3: Deploy to Production Server

### 3.1 Prepare Production Server

```bash
# SSH into production server
ssh user@your-production-server.com

# Install Docker if not already installed
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repository or download files
git clone https://github.com/YOUR_USERNAME/career-ai-agent.git
cd career-ai-agent
```

### 3.2 Configure Environment

```bash
# Copy and customize production environment
cp .env.prod .env

# Edit with your production values
nano .env
```

**Required settings:**
```env
POSTGRES_PASSWORD=<generate-strong-password>
OPENAI_API_KEY=<your-key-if-available>
ANTHROPIC_API_KEY=<your-key-if-available>
GROQ_API_KEY=<your-key-if-available>
BACKEND_IMAGE=ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:latest
```

### 3.3 Start Services

```bash
# Login to GHCR (if image is private)
echo YOUR_PAT | docker login ghcr.io -u YOUR_USERNAME --password-stdin

# Start services using production compose file
docker compose -f docker-compose.prod.yml up -d

# Verify services are healthy
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f career-backend
```

### 3.4 Verify Deployment

```bash
# Check API health
curl http://localhost:8000/api/health

# Check candidate profile
curl http://localhost:8000/api/candidate

# View logs
docker compose -f docker-compose.prod.yml logs career-backend
```

## Step 4: Configure Reverse Proxy (Optional but Recommended)

### Using Nginx with SSL

```bash
# Install Nginx
sudo apt-get install -y nginx certbot python3-certbot-nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/career-ai
```

**Configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support if needed
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location /docs {
        proxy_pass http://localhost:8000/docs;
    }

    location /redoc {
        proxy_pass http://localhost:8000/redoc;
    }
}
```

Enable and start:
```bash
sudo ln -s /etc/nginx/sites-available/career-ai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate
sudo certbot certonly --nginx -d your-domain.com -d www.your-domain.com
```

## Step 5: Maintenance & Monitoring

### View Logs

```bash
# Real-time logs
docker compose -f docker-compose.prod.yml logs -f career-backend

# Last 100 lines
docker compose -f docker-compose.prod.yml logs --tail=100 career-backend

# Specific time range
docker compose -f docker-compose.prod.yml logs --since 2024-01-01 career-backend
```

### Database Backup

```bash
# Create backup
docker compose -f docker-compose.prod.yml exec career-postgres pg_dump -U postgres career_ai > backup-$(date +%Y%m%d).sql

# Restore backup
docker compose -f docker-compose.prod.yml exec -T career-postgres psql -U postgres career_ai < backup-20240101.sql
```

### Update Application

```bash
# Update code and pull latest image
git pull
docker pull ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:latest

# Restart services
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml up -d

# Verify health
curl https://your-domain.com/api/health
```

### Monitor Resources

```bash
# Check container resource usage
docker stats career-backend career-postgres

# Check disk space
df -h

# Check memory
free -h
```

## Deployment Checklist

- [ ] GitHub PAT created and stored securely
- [ ] Repository pushed to GitHub
- [ ] GitHub Actions workflow completed successfully
- [ ] Production server prepared
- [ ] Docker and docker-compose installed
- [ ] `.env` configured with production values
- [ ] Database password is strong and unique
- [ ] API keys added (OpenAI/Anthropic/Groq if available)
- [ ] BACKEND_IMAGE updated with your GHCR path
- [ ] Services started and health checks pass
- [ ] API endpoints accessible and working
- [ ] SSL certificate installed (if using domain)
- [ ] Nginx reverse proxy configured (if using domain)
- [ ] Backup strategy established
- [ ] Monitoring/logging configured

## Troubleshooting

### Image Pull Failed

```bash
# Verify Docker is logged in
docker login ghcr.io

# Verify image exists
docker search ghcr.io/YOUR_USERNAME/career-ai-agent

# Check image visibility (may need to make public on GitHub)
```

### Database Connection Failed

```bash
# Check PostgreSQL logs
docker compose -f docker-compose.prod.yml logs career-postgres

# Verify credentials in .env
# Check network connectivity
docker compose -f docker-compose.prod.yml exec career-backend \
    python -c "from app.config import settings; print(settings.database_url)"
```

### Port Already in Use

```bash
# Find process using port 8000
sudo lsof -i :8000

# Or change port in .env
API_PORT=8001
```

### Services Not Healthy

```bash
# Check health status
docker compose -f docker-compose.prod.yml exec career-backend curl http://localhost:8000/api/health

# Check application logs
docker compose -f docker-compose.prod.yml logs --tail=50 career-backend
```

## Security Best Practices

1. **Secrets Management**
   - Never commit `.env` to Git
   - Use strong, unique database password
   - Rotate API keys regularly
   - Store PATs securely

2. **Network Security**
   - Use HTTPS/SSL in production
   - Configure firewall rules
   - Restrict database port access
   - Use VPN for sensitive operations

3. **Container Security**
   - Keep Docker images updated
   - Scan images for vulnerabilities
   - Run containers as non-root
   - Use read-only filesystems where possible

4. **Data Protection**
   - Regular backups (automated if possible)
   - Encryption at rest for sensitive data
   - Access logging and monitoring
   - Compliance with regulations

## Scaling Considerations

### Horizontal Scaling
- Add multiple backend instances with load balancer
- Use managed database service (AWS RDS, Azure Database)
- Implement Redis for caching

### Vertical Scaling
- Increase `WORKERS` in `.env`
- Upgrade server resources
- Optimize database indexes

## Support & Rollback

### Quick Rollback
```bash
# Stop current version
docker compose -f docker-compose.prod.yml down

# Deploy previous version
export BACKEND_IMAGE=ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:previous-tag
docker compose -f docker-compose.prod.yml up -d
```

### Version Tags
Use semantic versioning for releases:
```bash
git tag -a v1.0.0 -m "Production release"
git push origin v1.0.0
# GitHub Actions will automatically build and tag image as v1.0.0
```

## Next Steps

1. Configure your production domain
2. Set up monitoring and alerting
3. Establish backup procedures
4. Document runbooks for your team
5. Plan scaling strategy
6. Set up CI/CD for feature branches

---

**Deployment Status**: Ready for production ✅

For questions or issues, refer to the main README.md or check GitHub Issues.
