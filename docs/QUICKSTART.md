# 🚀 Quick Start Guide

## Choose Your Setup

### Option 1: Docker (Recommended) - Everything in Containers

**Best for**: Production, shared environments, easy setup

```bash
./docker-setup.sh
```

See [Docker Quick Start](#docker-quick-start) below.

### Option 2: Local Development - Run on Host Machine

**Best for**: Development, testing, debugging

See [Local Development](#local-development-setup) below.

---

## Docker Quick Start

### ⚡ Automated Setup

```bash
# 1. Run setup script
./docker-setup.sh

# 2. Choose option 1 (Start services - first time)
# 3. Follow the prompts
```

### 📋 Manual Docker Setup

```bash
# 1. Start services
docker-compose -f docker-compose.unified.yml up -d

# 2. Check status
docker-compose -f docker-compose.unified.yml ps

# 3. View logs
docker-compose -f docker-compose.unified.yml logs -f
```

### 🌐 Access Services

- **OpenWebUI**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 📤 Upload Resume

```bash
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@/path/to/resume.pdf"
```

### 💬 Use in OpenWebUI

1. Open http://localhost:3000
2. Create account (first user = admin)
3. Go to **Workspace → Tools**
4. Enable **AI Job Seeker Assistant**
5. Start chatting!

```
User: "List my resumes"
AI: [Shows resumes with IDs and download links]

User: "Search for Python developer jobs in Remote"
AI: [Searches JSearch API and auto-saves jobs]

User: "Generate cover letter for resume #1 and job #1"
AI: [Creates AI-powered cover letter using Ollama]
```

---

## Local Development Setup

### Prerequisites

- Python 3.10+
- pip
- virtualenv
- Ollama (for AI features)

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Create .env file
cp .env.example .env

# Edit with your API keys
nano .env
```

### 3. Start API Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Upload Resume

```bash
curl -X POST http://localhost:8000/upload-resume/ \
  -F "file=@resume.pdf"
```

### 5. Test API

```bash
# Check health
curl http://localhost:8000/health

# List resumes
curl http://localhost:8000/resumes/

# Search jobs
curl -X POST http://localhost:8000/jobs/search/ \
  -H "Content-Type: application/json" \
  -d '{"query":"Python developer","location":"Remote"}'
```

### 6. Use with OpenWebUI

If you have OpenWebUI running separately:

```bash
# Set API URL in OpenWebUI tool
export AI_JOB_SEEKER_API_URL=http://host.docker.internal:8000

# Or edit tools/ai_job_seeker.py
self.base_url = "http://localhost:8000"
```

---

## Common Commands

### Docker

```bash
# Start
docker-compose -f docker-compose.unified.yml up -d

# Stop
docker-compose -f docker-compose.unified.yml down

# Restart
docker-compose -f docker-compose.unified.yml restart

# Logs
docker-compose -f docker-compose.unified.yml logs -f

# Rebuild
docker-compose -f docker-compose.unified.yml build

# Clean up (removes data!)
docker-compose -f docker-compose.unified.yml down -v
```

### Local Development

```bash
# Activate virtual environment
source venv/bin/activate

# Start server
uvicorn main:app --reload

# Run tests
python tools/test_tool.py

# Stop server
# Press Ctrl+C
```

---

## Service URLs

| Service   | Docker URL                        | Local URL                  |
| --------- | --------------------------------- | -------------------------- |
| OpenWebUI | http://localhost:3000             | http://localhost:3000      |
| API       | http://localhost:8000             | http://localhost:8000      |
| API Docs  | http://localhost:8000/docs        | http://localhost:8000/docs |
| Ollama    | http://host.docker.internal:11434 | http://localhost:11434     |

---

## File Locations

### Docker

```
Docker Volumes:
- shared-uploads/     → Resume files
- shared-vector-db/   → Vector embeddings
- shared-data/        → SQLite database
- open-webui-data/    → OpenWebUI settings
```

### Local

```
Local Directories:
- uploads/            → Resume files
- vector_db/          → Vector embeddings
- resumes.db          → SQLite database
```

---

## Troubleshooting

### Docker Issues

**Container won't start:**

```bash
# Check logs
docker-compose -f docker-compose.unified.yml logs

# Rebuild
docker-compose -f docker-compose.unified.yml build --no-cache
```

**Can't connect to Ollama:**

```bash
# Verify Ollama is running
curl http://localhost:11434

# Check from container
docker exec ai-job-seeker-api curl http://host.docker.internal:11434
```

**File upload fails:**

```bash
# Use API upload instead
curl -X POST http://localhost:8000/upload-resume/ -F "file=@resume.pdf"

# Check volume permissions
docker exec ai-job-seeker-api ls -la /app/uploads
```

### Local Development Issues

**Port already in use:**

```bash
# Find process using port 8000
lsof -ti:8000

# Kill it
lsof -ti:8000 | xargs kill -9
```

**Import errors:**

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Database locked:**

```bash
# Stop all processes
pkill -f "uvicorn main:app"

# Remove lock (if safe)
rm resumes.db-journal
```

---

## Next Steps

1. ✅ **Upload resumes** - Store your resume files
2. ✅ **Search jobs** - Find opportunities via JSearch API
3. ✅ **Generate cover letters** - AI-powered personalization
4. ✅ **Download resumes** - Get original files anytime
5. ✅ **Track applications** - Manage all your job applications

---

## Full Documentation

- 📖 [Docker Setup Guide](./DOCKER_SETUP.md) - Complete Docker documentation
- 📖 [API Reference](./API_REFERENCE.md) - All API endpoints
- 📖 [Tool Usage Guide](./tools/USAGE_GUIDE.md) - How to use in OpenWebUI
- 📖 [Resume Download](./RESUME_DOWNLOAD_QUICKSTART.md) - File download features
- 📖 [Recent Changes](./CHANGES.md) - Latest updates

---

**Need Help?**

- Check the [full documentation](./DOCKER_SETUP.md)
- View [API docs](http://localhost:8000/docs)
- Open an [issue](https://github.com/ai-job-seeker/issues)

## Installation

### Option 1: Using the Setup Script (Recommended)

```bash
./setup.sh
source venv/bin/activate
uvicorn main:app --reload
```

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Create directories
mkdir -p uploads vector_db

# Run the application
uvicorn main:app --reload
```

### Option 3: Using Docker

```bash
docker-compose up --build
```

## Usage

Once the server is running, visit:

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## API Endpoints

### 1. Upload Resume

```bash
curl -X POST "http://localhost:8000/upload-resume/" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/resume.pdf"
```

### 2. List All Resumes

```bash
curl -X GET "http://localhost:8000/resumes/?skip=0&limit=10"
```

### 3. Get Specific Resume

```bash
curl -X GET "http://localhost:8000/resumes/1"
```

### 4. Search Resumes

```bash
curl -X POST "http://localhost:8000/search-resumes/?query=python%20developer&n_results=5"
```

### 5. Delete Resume

```bash
curl -X DELETE "http://localhost:8000/resumes/1"
```

## Testing

Use the provided test script:

```bash
python test_api.py
```

Or use the interactive API documentation at http://localhost:8000/docs

## What Happens When You Upload a Resume?

1. **File Upload**: Resume is uploaded and saved to the `uploads/` directory
2. **Text Extraction**: Text is extracted from the PDF/DOCX file
3. **Vector Embedding**: Text is converted to embeddings using Sentence Transformers
4. **Vector Storage**: Embeddings are stored in ChromaDB for similarity search
5. **Metadata Storage**: File metadata (filename, timestamp, path) is stored in SQLite database
6. **Response**: You receive confirmation with resume ID and vector DB ID

## Project Features

✅ Upload PDF and DOCX resumes  
✅ Extract text from uploaded files  
✅ Create vector embeddings using Sentence Transformers  
✅ Store embeddings in ChromaDB for semantic search  
✅ Store metadata in SQLite database  
✅ Search for similar resumes using natural language  
✅ Retrieve resume details by ID  
✅ Delete resumes and their embeddings  
✅ RESTful API with automatic documentation  
✅ Async/await for better performance

## Technologies Used

- **FastAPI**: Modern, fast web framework
- **SQLAlchemy**: SQL toolkit and ORM
- **ChromaDB**: Vector database for embeddings
- **Sentence Transformers**: State-of-the-art embeddings
- **PyPDF2**: PDF text extraction
- **python-docx**: DOCX text extraction
- **SQLite**: Lightweight database for metadata
