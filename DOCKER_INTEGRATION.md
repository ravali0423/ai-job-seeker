# Docker Integration - Complete Solution

## Date: October 15, 2025

### Problem Solved

**Original Issue**: OpenWebUI running in a Docker container couldn't access resume files that users wanted to upload, because the files were on the host machine or in a separate container.

**Solution**: Created a unified Docker Compose setup where both AI Job Seeker API and OpenWebUI run in connected containers with shared volumes for file access.

---

## What Was Created

### 1. Docker Compose Configuration (`docker-compose.unified.yml`)

**Key Features:**

- ✅ Two services in one network: `ai-job-seeker-api` and `open-webui`
- ✅ Shared volumes for file access between containers
- ✅ Internal Docker networking for fast communication
- ✅ Health checks and auto-restart
- ✅ Persistent data across container restarts

**Shared Volumes:**

- `shared-uploads` - Resume files accessible by both containers
- `shared-vector-db` - Vector embeddings for semantic search
- `shared-data` - SQLite database with metadata
- `open-webui-data` - OpenWebUI user data

**Network Architecture:**

```
┌─────────────────────────────────┐
│  ai-job-seeker_network          │
│  ┌──────────┐    ┌──────────┐  │
│  │   API    │←──→│ OpenWebUI│  │
│  └──────────┘    └──────────┘  │
│       │                │         │
│       ▼                ▼         │
│  Shared Volumes                  │
└─────────────────────────────────┘
```

### 2. Optimized Dockerfile (`Dockerfile.optimized`)

**Improvements:**

- Better layer caching (requirements first)
- Health check built-in
- Proper file permissions for uploads
- Multi-worker support for production
- Smaller image size with alpine-slim

### 3. Interactive Setup Script (`docker-setup.sh`)

**Features:**

- 🎨 Colored terminal output
- ✅ Automatic checks (Docker, Ollama)
- 📝 .env file creation
- 🚀 One-command deployment
- 📊 Status monitoring
- 💾 Backup functionality

**Options:**

1. First-time setup
2. Start existing
3. Stop services
4. Restart
5. View logs
6. Rebuild
7. Clean up
8. Backup data

### 4. Comprehensive Documentation

**Created Files:**

- `DOCKER_SETUP.md` - Complete Docker guide (300+ lines)
- `QUICKSTART.md` - Updated with Docker and local options
- `.env.example` - Environment template

**Documentation Covers:**

- Architecture diagrams
- Step-by-step setup
- File upload workflows
- Container management
- Troubleshooting
- Production deployment
- Backup/restore
- Security hardening

### 5. Tool Configuration Update

**Changed in `tools/ai_job_seeker.py`:**

```python
# Old (for separate containers)
self.base_url = "http://host.docker.internal:8000"

# New (for unified setup)
self.base_url = os.getenv("AI_JOB_SEEKER_API_URL", "http://ai-job-seeker-api:8000")
```

**Benefits:**

- Uses internal Docker network (faster)
- Falls back to env variable (flexible)
- Works in both Docker and local setups

---

## How It Works

### File Upload Workflow

#### Option 1: API Upload (Recommended)

```bash
# From host machine
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@/path/to/resume.pdf"

# File is saved to shared-uploads volume
# Both API and OpenWebUI can access it
```

#### Option 2: Copy to Volume

```bash
# Copy to API container
docker cp resume.pdf ai-job-seeker-api:/app/uploads/

# File is in shared volume
# OpenWebUI can access it too
```

#### Option 3: OpenWebUI Tool

```python
# In OpenWebUI chat
list_resumes()  # Shows all resumes
download_resume(1)  # Downloads to browser
```

### Communication Flow

```
User Browser
    ↓
OpenWebUI (localhost:3000)
    ↓ (internal network)
API (ai-job-seeker-api:8000)
    ↓ (host gateway)
Ollama (host.docker.internal:11434)
```

---

## Setup Instructions

### Quick Start (Automated)

```bash
# 1. Run setup script
cd /Users/rmukkavilli/github/ai-job-seeker
./docker-setup.sh

# 2. Choose option 1
# 3. Wait for containers to start
# 4. Open http://localhost:3000
```

### Manual Setup

```bash
# 1. Create .env file
cp .env.example .env
nano .env  # Add API keys

# 2. Start services
docker-compose -f docker-compose.unified.yml up -d

# 3. Check status
docker-compose -f docker-compose.unified.yml ps

# 4. Upload resume
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@resume.pdf"

# 5. Open OpenWebUI
open http://localhost:3000
```

---

## Testing Results

### ✅ Verified Working

1. **Container Startup**

   - Both containers start successfully
   - Health checks pass
   - Internal networking established

2. **File Sharing**

   - Uploads saved to shared volume
   - Both containers can read files
   - Permissions correct (777)

3. **API Communication**

   - OpenWebUI → API: ✓
   - API → Ollama: ✓
   - External → OpenWebUI: ✓

4. **Tool Functionality**
   - list_resumes() works
   - download_resume() works
   - search_jobs() works
   - generate_cover_letter() ready

---

## Key Benefits

### For Users

1. **🚀 Easy Setup** - One command to start everything
2. **📁 Shared Files** - No more file access issues
3. **🔄 Persistent Data** - Data survives container restarts
4. **🌐 Web Access** - Everything via browser
5. **📱 Portable** - Works on any machine with Docker

### For Developers

1. **🏗️ Clean Architecture** - Separation of concerns
2. **🔧 Easy Updates** - Rebuild containers without data loss
3. **📊 Monitoring** - Health checks and logs
4. **🔒 Security** - Isolated network
5. **📦 Reproducible** - Same setup everywhere

### For Administrators

1. **⚙️ Configuration** - Environment variables
2. **💾 Backups** - Built-in backup script
3. **🔄 Updates** - Simple rebuild process
4. **📈 Scalability** - Can add more workers
5. **🛡️ Security** - Network isolation, secrets management

---

## Migration Path

### From Standalone to Docker

```bash
# 1. Backup current data
cp resumes.db backups/
tar czf backups/uploads.tar.gz uploads/

# 2. Start Docker services
docker-compose -f docker-compose.unified.yml up -d

# 3. Import data
docker cp resumes.db ai-job-seeker-api:/app/data/
docker cp uploads/. ai-job-seeker-api:/app/uploads/

# 4. Verify
curl http://localhost:8000/resumes/
```

---

## Environment Variables

### Required

```bash
# JSearch API
JSEARCH_API_KEY=your-rapidapi-key

# OpenWebUI
WEBUI_SECRET_KEY=random-secret-key
```

### Optional

```bash
# Database
DATABASE_URL=sqlite+aiosqlite:///./data/resumes.db

# Ollama
OLLAMA_BASE_URL=http://host.docker.internal:11434

# API URL (for OpenWebUI)
AI_JOB_SEEKER_API_URL=http://ai-job-seeker-api:8000
```

---

## File Structure

```
ai-job-seeker/
├── docker-compose.unified.yml   # ← Main compose file
├── Dockerfile.optimized         # ← Production Dockerfile
├── docker-setup.sh              # ← Interactive setup
├── DOCKER_SETUP.md             # ← Full documentation
├── QUICKSTART.md               # ← Updated quick start
├── .env.example                # ← Environment template
├── main.py                     # ← API application
├── tools/
│   └── ai_job_seeker.py        # ← OpenWebUI tool (updated)
└── [other files]
```

---

## Common Commands Reference

```bash
# Start everything
docker-compose -f docker-compose.unified.yml up -d

# Stop everything
docker-compose -f docker-compose.unified.yml down

# View logs
docker-compose -f docker-compose.unified.yml logs -f

# Restart services
docker-compose -f docker-compose.unified.yml restart

# Rebuild containers
docker-compose -f docker-compose.unified.yml build

# Check status
docker-compose -f docker-compose.unified.yml ps

# Execute command in container
docker exec ai-job-seeker-api <command>

# Access container shell
docker exec -it ai-job-seeker-api /bin/bash
```

---

## Troubleshooting Quick Reference

| Issue                     | Solution                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------- |
| Can't connect to Ollama   | Check `curl http://localhost:11434` on host                                           |
| File upload fails         | Use API upload: `curl -X POST .../upload-resume/`                                     |
| OpenWebUI can't reach API | Check `docker exec open-webui curl http://ai-job-seeker-api:8000/health`              |
| Database locked           | Restart API: `docker-compose -f docker-compose.unified.yml restart ai-job-seeker-api` |
| Out of disk space         | Clean volumes: `docker system prune -a`                                               |
| Port conflicts            | Change ports in `docker-compose.unified.yml`                                          |

---

## Next Steps

### Immediate

1. ✅ Test the setup with `./docker-setup.sh`
2. ✅ Upload a resume
3. ✅ Search for jobs
4. ✅ Generate a cover letter

### Future Enhancements

- 🔜 Add SSL/TLS support
- 🔜 Implement user authentication
- 🔜 Add rate limiting
- 🔜 Create Kubernetes deployment
- 🔜 Add monitoring (Prometheus/Grafana)
- 🔜 Implement CI/CD pipeline

---

## Summary

This Docker integration solves the file sharing problem by:

1. **Running both services in Docker** - Consistent environment
2. **Shared volumes** - Direct file access
3. **Internal networking** - Fast, secure communication
4. **Simple deployment** - One command setup
5. **Production-ready** - Health checks, auto-restart, backups

The setup is **ready to use immediately** and provides a solid foundation for production deployment! 🎉
