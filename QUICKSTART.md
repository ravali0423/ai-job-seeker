# Quick Start Guide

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
