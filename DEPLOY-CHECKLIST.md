# Production Deployment Checklist

## Pre-Deployment (Development)
- [ ] All tests passing locally
- [ ] `.env` file NOT committed to Git
- [ ] `.env.prod` is committed (template only, no secrets)
- [ ] Code reviewed and merged to `main`
- [ ] DEPLOYMENT.md reviewed

## GitHub Setup
- [ ] Personal Access Token (PAT) created with `write:packages` scope
- [ ] Token saved securely (not in any file)
- [ ] Repository is public (or container registry is accessible)
- [ ] GitHub Actions workflow is enabled

## First-Time Deployment

### 1. Build & Push Image
```bash
cd /path/to/career-ai-agent
git push origin main
# Wait for GitHub Actions to complete (~5 min)
```

Verify in: GitHub → Actions tab → See image pushed to GHCR

### 2. Production Server Setup
```bash
# SSH into production server
ssh user@your-server.com

# Install Docker (if needed)
curl -fsSL https://get.docker.com | sh

# Clone repository
git clone https://github.com/YOUR_USERNAME/career-ai-agent.git
cd career-ai-agent

# Configure environment
cp .env.prod .env
nano .env  # Edit with production values
```

**Critical .env values:**
```
POSTGRES_PASSWORD=<STRONG_PASSWORD>
BACKEND_IMAGE=ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:latest
```

### 3. Start Services
```bash
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml ps
curl http://localhost:8000/api/health
```

### 4. Configure Domain (Optional)
```bash
# Install Nginx + Let's Encrypt
sudo apt-get install -y nginx certbot python3-certbot-nginx

# Create config from template (see DEPLOYMENT.md)
sudo nano /etc/nginx/sites-available/career-ai

# Enable and get SSL
sudo ln -s /etc/nginx/sites-available/career-ai /etc/nginx/sites-enabled/
sudo certbot certonly --nginx -d your-domain.com
sudo systemctl restart nginx

# Verify
curl https://your-domain.com/api/health
```

## Ongoing Operations

### Deploy Updates
```bash
cd career-ai-agent
git pull
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml up -d
curl http://localhost:8000/api/health
```

### Monitor Services
```bash
# View logs
docker compose -f docker-compose.prod.yml logs -f career-backend

# Check resource usage
docker stats

# Backup database
docker compose -f docker-compose.prod.yml exec career-postgres pg_dump -U postgres career_ai > backup-$(date +%Y%m%d).sql
```

### Emergency Rollback
```bash
# Stop current version
docker compose -f docker-compose.prod.yml down

# Start previous version
export BACKEND_IMAGE=ghcr.io/YOUR_USERNAME/career-ai-agent/career-ai-agent-backend:main-sha1a2b3c
docker compose -f docker-compose.prod.yml up -d
```

## Troubleshooting Quick Reference

| Issue | Solution |
|-------|----------|
| Image pull fails | `docker login ghcr.io` with PAT |
| Port already in use | Change `API_PORT` in `.env` |
| Database won't connect | Check `POSTGRES_PASSWORD` in `.env` |
| Health check fails | `docker compose -f docker-compose.prod.yml logs career-backend` |
| Nginx 502 errors | Verify backend is running: `docker compose ps` |

## Files Created for Production

| File | Purpose |
|------|---------|
| `.github/workflows/publish-docker.yml` | Auto-build & push to GHCR |
| `docker-compose.prod.yml` | Production service configuration |
| `backend/Dockerfile.prod` | Optimized multi-stage build |
| `.env.prod` | Production environment template |
| `DEPLOYMENT.md` | Complete deployment guide |

## Support Resources

- **Full Guide**: See `DEPLOYMENT.md` for detailed instructions
- **Local Dev**: See `README.md` for development setup
- **Troubleshooting**: See DEPLOYMENT.md "Troubleshooting" section
- **Monitoring**: See "Maintenance & Monitoring" section in DEPLOYMENT.md

---

**Time to Production**: ~30 minutes (first deployment)
**Subsequent Updates**: ~2 minutes
