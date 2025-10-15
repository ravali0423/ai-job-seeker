# AI Job Seeker - Resume Upload & Vector DB

A FastAPI application for uploading resumes, extracting text, creating vector embeddings, and storing metadata for future retrieval.

## Features

- Upload resumes (PDF, DOCX formats)
- Extract text from resumes
- Create vector embeddings using Sentence Transformers
- Store embeddings in ChromaDB
- Store resume metadata (filename, timestamp, file path) in SQLite database
- Retrieve resumes and search similar content

## Setup

1. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

4. Run the application:

```bash
uvicorn main:app --reload
```

5. Access the API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

- `POST /upload-resume/` - Upload a resume file
- `GET /resumes/` - List all uploaded resumes
- `GET /resumes/{resume_id}` - Get specific resume details
- `POST /search-resumes/` - Search for similar content in resumes

## Project Structure

```
.
├── main.py                 # FastAPI application entry point
├── models.py              # SQLAlchemy database models
├── database.py            # Database configuration
├── config.py              # Application configuration
├── services/
│   ├── __init__.py
│   ├── resume_processor.py  # Resume text extraction
│   └── vector_db.py         # Vector database operations
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```
