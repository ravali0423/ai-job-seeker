# AI Job Seeker API - Quick Reference

## Base URL

```
http://localhost:8000
```

## Quick Start Workflow

### 1. Upload Your Resume

```bash
curl -X POST "http://localhost:8000/upload-resume/" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/resume.pdf"
```

**Response:**

```json
{
  "message": "Resume uploaded successfully",
  "resume_id": 1,
  "filename": "john_doe_resume.pdf",
  "upload_timestamp": "2025-10-15T10:30:00",
  "file_size": 245632,
  "vector_db_id": "uuid-string",
  "text_length": 3456
}
```

### 2. Search for Jobs

```bash
curl -X POST "http://localhost:8000/jobs/search/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python developer",
    "location": "Remote",
    "n_results": 10
  }'
```

**Response:**

```json
{
  "query": "Python developer",
  "results_count": 3,
  "results": [
    {
      "job_id": 0,
      "title": "Senior Python Developer",
      "company": "Tech Solutions Inc",
      "location": "Remote",
      "similarity_score": 0.9,
      "description_preview": "Looking for an experienced Python developer...",
      "url": "https://example.com/job/1"
    }
  ]
}
```

### 3. Save Interesting Jobs

```bash
curl -X POST "http://localhost:8000/jobs/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "company": "Tech Solutions Inc",
    "location": "Remote",
    "job_type": "Full-time",
    "salary_range": "$120,000 - $160,000",
    "description": "Looking for an experienced Python developer with 5+ years...",
    "requirements": "5+ years Python, FastAPI, PostgreSQL, Docker",
    "url": "https://example.com/job/1",
    "source": "LinkedIn"
  }'
```

**Response:**

```json
{
  "id": 1,
  "title": "Senior Python Developer",
  "company": "Tech Solutions Inc",
  "location": "Remote",
  "job_type": "Full-time",
  "salary_range": "$120,000 - $160,000",
  "description": "Looking for an experienced Python developer with 5+ years...",
  "requirements": "5+ years Python, FastAPI, PostgreSQL, Docker",
  "url": "https://example.com/job/1",
  "source": "LinkedIn",
  "posted_date": null,
  "created_timestamp": "2025-10-15T10:35:00",
  "vector_db_id": "uuid-string"
}
```

### 4. Generate Custom Cover Letter

```bash
curl -X POST "http://localhost:8000/cover-letters/generate/" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_id": 1,
    "job_id": 1,
    "tone": "professional",
    "additional_info": "Mention my open source contributions"
  }'
```

**Response:**

```json
{
  "id": 1,
  "resume_id": 1,
  "job_id": 1,
  "content": "Dear Hiring Manager,\n\nI am writing to apply for the Senior Python Developer position at Tech Solutions Inc...",
  "generated_timestamp": "2025-10-15T10:40:00",
  "model_used": "template",
  "job_title": "Senior Python Developer",
  "company_name": "Tech Solutions Inc"
}
```

## All Available Endpoints

### Resume Management

| Method | Endpoint               | Description            |
| ------ | ---------------------- | ---------------------- |
| POST   | `/upload-resume/`      | Upload a resume file   |
| GET    | `/resumes/`            | List all resumes       |
| GET    | `/resumes/{resume_id}` | Get resume details     |
| POST   | `/search-resumes/`     | Search resumes by text |
| DELETE | `/resumes/{resume_id}` | Delete a resume        |

### Job Management

| Method | Endpoint         | Description                |
| ------ | ---------------- | -------------------------- |
| POST   | `/jobs/search/`  | Search for jobs externally |
| POST   | `/jobs/`         | Save a job listing         |
| GET    | `/jobs/`         | List all saved jobs        |
| GET    | `/jobs/{job_id}` | Get job details            |
| DELETE | `/jobs/{job_id}` | Delete a job               |

### Cover Letters

| Method | Endpoint                   | Description              |
| ------ | -------------------------- | ------------------------ |
| POST   | `/cover-letters/generate/` | Generate cover letter    |
| GET    | `/cover-letters/`          | List cover letters       |
| GET    | `/cover-letters/{id}`      | Get cover letter details |

## Python Client Example

```python
import requests

class AIJobSeekerClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def upload_resume(self, file_path):
        with open(file_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/upload-resume/",
                files={'file': f}
            )
        return response.json()

    def search_jobs(self, query, location=None, n_results=10):
        response = requests.post(
            f"{self.base_url}/jobs/search/",
            json={
                "query": query,
                "location": location,
                "n_results": n_results
            }
        )
        return response.json()

    def save_job(self, job_data):
        response = requests.post(
            f"{self.base_url}/jobs/",
            json=job_data
        )
        return response.json()

    def generate_cover_letter(self, resume_id, job_id, tone="professional"):
        response = requests.post(
            f"{self.base_url}/cover-letters/generate/",
            json={
                "resume_id": resume_id,
                "job_id": job_id,
                "tone": tone
            }
        )
        return response.json()

# Usage
client = AIJobSeekerClient()

# 1. Upload resume
resume = client.upload_resume("/path/to/resume.pdf")
print(f"Resume uploaded with ID: {resume['resume_id']}")

# 2. Search for jobs
jobs = client.search_jobs("Python developer", "Remote")
print(f"Found {jobs['results_count']} jobs")

# 3. Save first job
if jobs['results']:
    first_job = jobs['results'][0]
    saved_job = client.save_job({
        "title": first_job['title'],
        "company": first_job['company'],
        "location": first_job['location'],
        "description": "Full job description here..."
    })
    print(f"Job saved with ID: {saved_job['id']}")

    # 4. Generate cover letter
    cover_letter = client.generate_cover_letter(
        resume['resume_id'],
        saved_job['id']
    )
    print("Cover letter generated!")
    print(cover_letter['content'])
```

## Response Schemas

### Resume Upload Response

```typescript
{
  message: string;
  resume_id: number;
  filename: string;
  upload_timestamp: string;
  file_size: number;
  vector_db_id: string;
  text_length: number;
}
```

### Job Search Response

```typescript
{
  query: string;
  results_count: number;
  results: Array<{
    job_id: number;
    title: string;
    company: string;
    location?: string;
    similarity_score: number;
    description_preview: string;
    url?: string;
  }>;
}
```

### Cover Letter Response

```typescript
{
  id: number;
  resume_id: number;
  job_id: number;
  content: string;
  generated_timestamp: string;
  model_used?: string;
  job_title: string;
  company_name: string;
}
```

### Parsed Resume Data Response

```typescript
{
  id: number;
  resume_id: number;
  first_name?: string;
  last_name?: string;
  email?: string;
  phone?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  summary?: string;
  technical_skills: Array<string>;
  soft_skills: Array<string>;
  work_experience: Array<{
    title: string;
    company: string;
    duration?: string;
    location?: string;
    description?: string;
    achievements: Array<string>;
  }>;
  education: Array<{
    degree: string;
    field?: string;
    school: string;
    year?: string;
    gpa?: string;
    location?: string;
  }>;
  projects: Array<{
    name: string;
    description?: string;
    technologies: Array<string>;
    url?: string;
  }>;
  certifications: Array<string>;
  years_of_experience?: number;
  parsed_timestamp: string;
  parser_version?: string;
}
```

### Resume Match Response

```typescript
{
  matching_skills: Array<string>;
  total_resume_skills: number;
  matching_count: number;
  relevance_score: number;
  relevant_experience: Array<WorkExperience>;
  relevant_projects: Array<Project>;
}
```

## Resume Parsing Endpoints

### Parse Resume

**Endpoint:** `POST /resumes/{resume_id}/parse`

**Description:** Extract structured data from a resume using AI (Ollama) or regex fallback.

**Request Body:**

```json
{
  "resume_id": 1,
  "job_context": "Optional job description to tailor parsing"
}
```

**Response:** See Parsed Resume Data Response above

**Example:**

```bash
curl -X POST "http://localhost:8000/resumes/1/parse" \
  -H "Content-Type: application/json" \
  -d '{"resume_id": 1}'
```

### Get Parsed Resume Data

**Endpoint:** `GET /resumes/{resume_id}/parsed-data`

**Description:** Retrieve previously parsed resume data.

**Response:** See Parsed Resume Data Response above

**Example:**

```bash
curl "http://localhost:8000/resumes/1/parsed-data"
```

### Match Resume to Job

**Endpoint:** `POST /resumes/{resume_id}/match-job/{job_id}`

**Description:** Analyze how well a resume matches a job posting.

**Response:** See Resume Match Response above

**Example:**

```bash
curl -X POST "http://localhost:8000/resumes/1/match-job/5"
```

## Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common HTTP status codes:

- `200` - Success
- `404` - Resource not found
- `400` - Bad request (invalid parameters)
- `500` - Server error

## Tips for Production

1. **Add Authentication**: Implement JWT or API key authentication
2. **Rate Limiting**: Add rate limiting to prevent abuse
3. **Real Job APIs**: Integrate with LinkedIn, Indeed, or other job board APIs
4. **LLM Integration**: Connect to OpenAI, Anthropic, or local LLMs for cover letters
5. **Database**: Switch from SQLite to PostgreSQL for production
6. **Caching**: Add Redis for caching job search results
7. **File Storage**: Use S3 or similar for resume storage
8. **Monitoring**: Add logging and monitoring (Sentry, DataDog, etc.)

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI where you can test all endpoints directly in your browser!

For detailed resume parsing documentation, see [RESUME_PARSING.md](RESUME_PARSING.md).
