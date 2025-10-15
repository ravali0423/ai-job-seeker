# Docker Setup Guide - AI Job Seeker with OpenWebUI

This guide explains how to run both AI Job Seeker API and OpenWebUI in Docker containers with shared file access.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Compose Setup                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────┐      ┌──────────────────────┐    │
│  │  AI Job Seeker API   │◄────►│     OpenWebUI        │    │
│  │   (Port 8000)        │      │    (Port 3000)       │    │
│  └──────────────────────┘      └──────────────────────┘    │
│           │                              │                   │
│           │                              │                   │
│           ▼                              ▼                   │
│  ┌──────────────────────────────────────────────────┐      │
│  │          Shared Docker Volumes                    │      │
│  │  - uploads/        (Resume files)                 │      │
│  │  - vector_db/      (Vector embeddings)            │      │
│  │  - data/           (SQLite database)              │      │
│  └──────────────────────────────────────────────────┘      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
    Host Machine: Ollama (Port 11434)
```

## Features

✅ **Shared File Access** - Both containers access the same resume files
✅ **Internal Networking** - Fast communication via Docker network
✅ **Persistent Data** - Data survives container restarts
✅ **Easy Deployment** - Single command to start everything
✅ **Auto-restart** - Containers restart automatically on failure

## Prerequisites

1. **Docker & Docker Compose** installed
   ```bash
   docker --version
   docker-compose --version
   ```

2. **Ollama running on host** (for AI cover letter generation)
   ```bash
   # Check if Ollama is running
   curl http://localhost:11434
   ```

3. **JSearch API Key** (for job search)
   - Sign up at [RapidAPI](https://rapidapi.com/)
   - Subscribe to [JSearch API](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch)

## Quick Start

### 1. Clone and Navigate
```bash
cd /Users/rmukkavilli/github/ai-job-seeker
```

### 2. Create Environment File
```bash
cp .env.example .env
nano .env  # Edit with your API keys
```

**Update these values in `.env`:**
```bash
JSEARCH_API_KEY=your-rapidapi-key-here
WEBUI_SECRET_KEY=your-secret-key-here
```

### 3. Start Everything
```bash
docker-compose -f docker-compose.unified.yml up -d
```

### 4. Verify Services
```bash
# Check containers are running
docker-compose -f docker-compose.unified.yml ps

# Check API health
curl http://localhost:8000/health

# Check OpenWebUI
curl http://localhost:3000
```

### 5. Access OpenWebUI
Open browser: **http://localhost:3000**

- Create an account (first user becomes admin)
- The AI Job Seeker tool is automatically available

## File Upload Workflow

### Option 1: Upload via API (Recommended)
```bash
# From your host machine
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@/path/to/your/resume.pdf"
```

### Option 2: Copy to Shared Volume
```bash
# Copy resume to shared uploads volume
docker cp /path/to/resume.pdf ai-job-seeker-api:/app/uploads/

# Then upload via API
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@/app/uploads/resume.pdf"
```

### Option 3: Direct Volume Access
```bash
# Find the volume location
docker volume inspect ai-job-seeker_shared-uploads

# Copy file to the mount point
sudo cp /path/to/resume.pdf /var/lib/docker/volumes/ai-job-seeker_shared-uploads/_data/
```

## Using the Tool in OpenWebUI

### 1. Enable the Tool
1. Go to **Workspace** → **Tools**
2. Find **AI Job Seeker Assistant**
3. Toggle it **ON**

### 2. Basic Workflow
```python
# 1. List existing resumes
list_resumes()

# 2. Upload a resume (if needed)
# Note: File must be in shared volume or uploaded via API first

# 3. Search for jobs (auto-saves to database)
search_jobs("Python developer", "Remote")

# 4. Generate cover letter
generate_cover_letter(resume_id=1, job_id=1)
```

## Container Management

### View Logs
```bash
# All services
docker-compose -f docker-compose.unified.yml logs -f

# Just API
docker-compose -f docker-compose.unified.yml logs -f ai-job-seeker-api

# Just OpenWebUI
docker-compose -f docker-compose.unified.yml logs -f open-webui
```

### Restart Services
```bash
# Restart everything
docker-compose -f docker-compose.unified.yml restart

# Restart just API
docker-compose -f docker-compose.unified.yml restart ai-job-seeker-api
```

### Stop Everything
```bash
docker-compose -f docker-compose.unified.yml down

# Keep data
docker-compose -f docker-compose.unified.yml down

# Remove data volumes (CAUTION!)
docker-compose -f docker-compose.unified.yml down -v
```

### Rebuild Containers
```bash
# After code changes
docker-compose -f docker-compose.unified.yml build
docker-compose -f docker-compose.unified.yml up -d
```

## Data Persistence

### Shared Volumes
All data is stored in Docker volumes:

1. **shared-uploads** - Resume files (PDF/DOCX)
2. **shared-vector-db** - Vector embeddings for semantic search
3. **shared-data** - SQLite database with metadata
4. **open-webui-data** - OpenWebUI user data and settings

### Backup Data
```bash
# Backup uploads
docker run --rm \
  -v ai-job-seeker_shared-uploads:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/uploads-backup.tar.gz -C /data .

# Backup database
docker run --rm \
  -v ai-job-seeker_shared-data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/data-backup.tar.gz -C /data .
```

### Restore Data
```bash
# Restore uploads
docker run --rm \
  -v ai-job-seeker_shared-uploads:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/uploads-backup.tar.gz -C /data

# Restore database
docker run --rm \
  -v ai-job-seeker_shared-data:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/data-backup.tar.gz -C /data
```

## Networking

### Internal Communication
- **OpenWebUI → API**: `http://ai-job-seeker-api:8000`
- **API → Ollama**: `http://host.docker.internal:11434`

### External Access
- **OpenWebUI**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Troubleshooting

### API Can't Connect to Ollama
```bash
# Check if Ollama is accessible from container
docker exec ai-job-seeker-api curl http://host.docker.internal:11434

# Verify Ollama is running on host
curl http://localhost:11434
```

### OpenWebUI Can't Connect to API
```bash
# Check API health from OpenWebUI container
docker exec open-webui curl http://ai-job-seeker-api:8000/health

# Check network connection
docker network inspect ai-job-seeker_ai-job-seeker-network
```

### File Upload Issues
```bash
# Check volume permissions
docker exec ai-job-seeker-api ls -la /app/uploads

# Verify volumes are mounted
docker inspect ai-job-seeker-api | grep -A 10 Mounts
```

### Database Locked Errors
```bash
# Restart API container
docker-compose -f docker-compose.unified.yml restart ai-job-seeker-api

# Check for multiple processes
docker exec ai-job-seeker-api ps aux
```

## Environment Variables

### AI Job Seeker API
- `DATABASE_URL` - Database connection string
- `UPLOAD_DIR` - Where resume files are stored
- `VECTOR_DB_DIR` - ChromaDB storage location
- `OLLAMA_BASE_URL` - Ollama API endpoint
- `JSEARCH_API_KEY` - RapidAPI key for job search

### OpenWebUI
- `OLLAMA_BASE_URL` - Ollama API endpoint
- `WEBUI_SECRET_KEY` - Session encryption key
- `AI_JOB_SEEKER_API_URL` - Backend API URL

## Production Deployment

### Security Hardening
1. **Change default secrets**
   ```bash
   # Generate strong secret key
   openssl rand -hex 32
   ```

2. **Use SSL/TLS**
   ```bash
   # Add nginx reverse proxy with Let's Encrypt
   # See: https://github.com/nginx-proxy/docker-letsencrypt-nginx-proxy-companion
   ```

3. **Limit exposed ports**
   ```yaml
   # Only expose OpenWebUI, keep API internal
   ports:
     - "3000:8080"  # OpenWebUI only
   ```

4. **Regular backups**
   ```bash
   # Add to crontab
   0 2 * * * /path/to/backup-script.sh
   ```

### Performance Optimization
```yaml
# In docker-compose.unified.yml
environment:
  - WORKERS=4  # More workers for high load
  - LOG_LEVEL=WARNING  # Reduce logging
```

### Monitoring
```bash
# Check resource usage
docker stats

# View health status
docker-compose -f docker-compose.unified.yml ps
```

## Migration from Standalone Setup

### 1. Export Existing Data
```bash
# Backup current database
cp resumes.db resumes.db.backup

# Backup uploads
tar czf uploads-backup.tar.gz uploads/
```

### 2. Start Docker Setup
```bash
docker-compose -f docker-compose.unified.yml up -d
```

### 3. Import Data
```bash
# Copy database
docker cp resumes.db ai-job-seeker-api:/app/data/

# Copy uploads
docker cp uploads/. ai-job-seeker-api:/app/uploads/
```

### 4. Verify
```bash
curl http://localhost:8000/resumes/
```

## Updates and Maintenance

### Update to Latest Version
```bash
# Pull latest code
git pull origin main

# Rebuild containers
docker-compose -f docker-compose.unified.yml build --no-cache
docker-compose -f docker-compose.unified.yml up -d
```

### Database Migrations
```bash
# If needed, run migrations
docker exec ai-job-seeker-api python -c "from database import init_db; import asyncio; asyncio.run(init_db())"
```

## Support

- **Issues**: [GitHub Issues](https://github.com/ai-job-seeker/issues)
- **Documentation**: [Full API Docs](http://localhost:8000/docs)
- **Tool Guide**: [USAGE_GUIDE.md](./tools/USAGE_GUIDE.md)

---

**Quick Reference Commands**

```bash
# Start
docker-compose -f docker-compose.unified.yml up -d

# Stop
docker-compose -f docker-compose.unified.yml down

# View logs
docker-compose -f docker-compose.unified.yml logs -f

# Restart
docker-compose -f docker-compose.unified.yml restart

# Rebuild
docker-compose -f docker-compose.unified.yml build

# Check status
docker-compose -f docker-compose.unified.yml ps
```
