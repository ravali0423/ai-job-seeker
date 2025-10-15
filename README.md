# AI Job Seeker - Complete Job Application Suite

A comprehensive FastAPI application for managing the entire job application process: upload resumes, search for jobs, and generate custom cover letters powered by AI.

## 🎯 Perfect for OpenWebUI Integration

This API is designed to be easily integrated with OpenWebUI as a tool, allowing AI assistants to help with job applications.

## Features

### 📄 Resume Management

- Upload resumes (PDF, DOCX formats)
- Extract text from resumes automatically
- Create vector embeddings using Sentence Transformers
- Store embeddings in ChromaDB for semantic search
- Store resume metadata (filename, timestamp, file path) in SQLite database
- Search and retrieve resumes

### 💼 Job Search & Management

- Search for jobs using external job boards (mock API - easily extensible)
- Save job listings to database
- Create vector embeddings for job descriptions
- Semantic search through saved jobs
- Store job details: title, company, location, salary, requirements

### ✉️ AI-Powered Cover Letter Generation

- Generate custom cover letters based on resume and job description
- Multiple tone options (professional, enthusiastic, formal)
- Saves generated cover letters for future reference
- Links cover letters to specific resume-job combinations
- Ready for LLM integration (OpenAI, OpenWebUI, Ollama, etc.)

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

### Resume Endpoints

- `POST /upload-resume/` - Upload a resume file
- `GET /resumes/` - List all uploaded resumes
- `GET /resumes/{resume_id}` - Get specific resume details
- `POST /search-resumes/` - Search for similar content in resumes
- `DELETE /resumes/{resume_id}` - Delete a resume

### Job Endpoints

- `POST /jobs/search/` - Search for jobs using external sources
- `POST /jobs/` - Create/save a job listing
- `GET /jobs/` - List all saved jobs
- `GET /jobs/{job_id}` - Get specific job details
- `DELETE /jobs/{job_id}` - Delete a job listing

### Cover Letter Endpoints

- `POST /cover-letters/generate/` - Generate a custom cover letter
- `GET /cover-letters/` - List all generated cover letters
- `GET /cover-letters/{cover_letter_id}` - Get specific cover letter

## OpenWebUI Integration

This API is designed to work seamlessly with OpenWebUI as a tool. Here's how to use it:

### Example Tool Usage

1. **Upload a resume**:

   ```
   POST /upload-resume/
   ```

2. **Search for jobs**:

   ```
   POST /jobs/search/
   Body: {"query": "Python developer", "location": "Remote", "n_results": 10}
   ```

3. **Save interesting jobs**:

   ```
   POST /jobs/
   ```

4. **Generate cover letter**:
   ```
   POST /cover-letters/generate/
   Body: {"resume_id": 1, "job_id": 1, "tone": "professional"}
   ```

## Project Structure

```
.
├── main.py                 # FastAPI application entry point
├── models.py              # SQLAlchemy database models (Resume, Job, CoverLetter)
├── database.py            # Database configuration
├── config.py              # Application configuration
├── schemas.py             # Pydantic schemas for API requests/responses
├── services/
│   ├── __init__.py
│   ├── resume_processor.py      # Resume text extraction
│   ├── vector_db.py             # Vector database operations
│   ├── job_search.py            # Job search service (extensible)
│   └── cover_letter_generator.py # AI cover letter generation
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Extending the API

### Adding Real Job Board Integration

The `services/job_search.py` currently uses mock data. To integrate with real job boards:

1. **LinkedIn Jobs API**: Add LinkedIn API credentials
2. **Indeed API**: Integrate Indeed publisher API
3. **Google Jobs API**: Use Google Cloud Jobs API
4. **Web Scraping**: Use BeautifulSoup/Selenium for sites without APIs

### Adding LLM Integration for Cover Letters

The `services/cover_letter_generator.py` includes a template method. To add real AI:

1. **OpenAI**: Uncomment the OpenAI integration code
2. **OpenWebUI**: Use OpenWebUI's API endpoint
3. **Ollama**: For local LLM integration
4. **Anthropic Claude**: Add Claude API integration

Example OpenAI integration:

```python
import openai

async def generate_with_openai(self, prompt: str):
    response = await openai.ChatCompletion.acreate(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
```
