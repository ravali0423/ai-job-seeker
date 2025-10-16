# Resume Parsing Feature

## Overview

The Resume Parsing feature extracts structured data from uploaded resumes, including personal information, skills, work experience, education, projects, and certifications. This enables intelligent job matching and better cover letter generation.

## Features

- **AI-Powered Parsing**: Uses Ollama (when available) for intelligent extraction
- **Fallback Regex Parsing**: Works even without AI using pattern matching
- **Structured Data**: Extracts 15+ fields including name, email, skills, experience, and more
- **Job Context**: Can tailor parsing based on specific job descriptions
- **Job Matching**: Analyzes how well a resume matches a job posting
- **Relevance Scoring**: Calculates match scores (0-100) based on skills and experience

## Extracted Fields

### Personal Information

- `first_name` - First name
- `last_name` - Last name
- `email` - Email address
- `phone` - Phone number
- `location` - Current location

### Social URLs

- `linkedin_url` - LinkedIn profile
- `github_url` - GitHub profile
- `portfolio_url` - Portfolio website

### Professional Data

- `summary` - Professional summary/objective
- `technical_skills` - Array of technical skills (e.g., Python, React, AWS)
- `soft_skills` - Array of soft skills (e.g., Leadership, Communication)
- `years_of_experience` - Calculated total years of experience

### Work Experience

Array of work experiences with:

- `title` - Job title
- `company` - Company name
- `duration` - Time period (e.g., "Jan 2020 - Present")
- `location` - Work location
- `description` - Job description
- `achievements` - Array of achievements

### Education

Array of educational qualifications with:

- `degree` - Degree type (e.g., "Bachelor of Science")
- `field` - Field of study (e.g., "Computer Science")
- `school` - Institution name
- `year` - Graduation year
- `gpa` - GPA (optional)
- `location` - School location

### Projects

Array of projects with:

- `name` - Project name
- `description` - What the project does
- `technologies` - Array of technologies used
- `url` - Project URL (GitHub, demo, etc.)

### Certifications

- `certifications` - Array of certification names

## API Endpoints

### 1. Parse Resume

```http
POST /resumes/{resume_id}/parse
```

**Request Body:**

```json
{
  "resume_id": 1,
  "job_context": "Optional job description to tailor parsing"
}
```

**Response:**

```json
{
  "id": 1,
  "resume_id": 1,
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@email.com",
  "phone": "+1-555-123-4567",
  "location": "San Francisco, CA",
  "linkedin_url": "https://linkedin.com/in/johndoe",
  "github_url": "https://github.com/johndoe",
  "portfolio_url": "https://johndoe.com",
  "summary": "Senior Software Engineer with 5+ years experience...",
  "technical_skills": [
    "Python",
    "JavaScript",
    "React",
    "FastAPI",
    "Docker",
    "AWS"
  ],
  "soft_skills": ["Leadership", "Communication", "Problem Solving"],
  "work_experience": [
    {
      "title": "Senior Software Engineer",
      "company": "Tech Corp",
      "duration": "Jan 2020 - Present",
      "location": "San Francisco, CA",
      "description": "Led development of microservices architecture",
      "achievements": [
        "Reduced deployment time by 50%",
        "Mentored 5 junior developers"
      ]
    }
  ],
  "education": [
    {
      "degree": "Bachelor of Science",
      "field": "Computer Science",
      "school": "University of California",
      "year": "2018",
      "gpa": "3.8",
      "location": "Berkeley, CA"
    }
  ],
  "projects": [
    {
      "name": "AI Job Seeker",
      "description": "Resume management and job search platform",
      "technologies": ["Python", "FastAPI", "React"],
      "url": "https://github.com/johndoe/ai-job-seeker"
    }
  ],
  "certifications": [
    "AWS Certified Solutions Architect",
    "Google Cloud Professional"
  ],
  "years_of_experience": 5.5,
  "parsed_timestamp": "2024-01-15T10:30:00",
  "parser_version": "1.0"
}
```

### 2. Get Parsed Resume Data

```http
GET /resumes/{resume_id}/parsed-data
```

**Response:** Same as Parse Resume endpoint

Returns 404 if resume hasn't been parsed yet.

### 3. Match Resume to Job

```http
POST /resumes/{resume_id}/match-job/{job_id}
```

**Response:**

```json
{
  "matching_skills": ["Python", "FastAPI", "Docker", "AWS"],
  "total_resume_skills": 10,
  "matching_count": 4,
  "relevance_score": 75.5,
  "relevant_experience": [
    {
      "title": "Senior Software Engineer",
      "company": "Tech Corp",
      "duration": "Jan 2020 - Present",
      "location": "San Francisco, CA",
      "description": "Led development of microservices...",
      "achievements": ["Reduced deployment time by 50%"],
      "relevance_score": 85.0
    }
  ],
  "relevant_projects": [
    {
      "name": "AI Job Seeker",
      "description": "Resume management platform",
      "technologies": ["Python", "FastAPI"],
      "url": "https://github.com/johndoe/ai-job-seeker",
      "relevance_score": 90.0
    }
  ]
}
```

## Usage Examples

### Python (Using requests)

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Upload a resume
with open("resume.pdf", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/upload-resume/",
        files={"file": f}
    )
    resume_id = response.json()["resume_id"]

# 2. Parse the resume
response = requests.post(
    f"{BASE_URL}/resumes/{resume_id}/parse",
    json={"resume_id": resume_id}
)
parsed_data = response.json()
print(f"Name: {parsed_data['first_name']} {parsed_data['last_name']}")
print(f"Skills: {', '.join(parsed_data['technical_skills'])}")

# 3. Search for jobs
response = requests.post(
    f"{BASE_URL}/jobs/search",
    json={
        "query": "Python Developer",
        "location": "San Francisco",
        "n_results": 10
    }
)
jobs = response.json()

# 4. Match resume to first job
if jobs['results']:
    job_id = jobs['results'][0]['job_id']
    response = requests.post(
        f"{BASE_URL}/resumes/{resume_id}/match-job/{job_id}"
    )
    match = response.json()
    print(f"Relevance Score: {match['relevance_score']}%")
    print(f"Matching Skills: {', '.join(match['matching_skills'])}")
```

### cURL

```bash
# Parse resume
curl -X POST "http://localhost:8000/resumes/1/parse" \
  -H "Content-Type: application/json" \
  -d '{"resume_id": 1}'

# Get parsed data
curl "http://localhost:8000/resumes/1/parsed-data"

# Match resume to job
curl -X POST "http://localhost:8000/resumes/1/match-job/5"
```

## How Parsing Works

### 1. AI-Powered Parsing (Ollama)

When Ollama is available:

- Sends resume text to Ollama with structured JSON prompt
- Uses `llama2` model (or configured model)
- AI extracts all fields intelligently
- Returns properly formatted JSON

**Advantages:**

- More accurate extraction
- Handles varied resume formats
- Understands context and nuance
- Can extract implicit information

### 2. Fallback Regex Parsing

When Ollama is unavailable:

- Uses pattern matching (regex) for basic fields
- Extracts email, phone, URLs reliably
- Matches common technical skills from predefined list
- Attempts name extraction from first line

**Advantages:**

- Always works (no dependencies)
- Fast and lightweight
- Good for structured resumes

## Job Matching Algorithm

The matching system analyzes:

1. **Skill Matching**

   - Compares resume skills to job description
   - Calculates percentage of matching skills
   - Weights technical skills heavily

2. **Experience Relevance**

   - Matches job descriptions to work experiences
   - Scores each experience by keyword overlap
   - Returns top relevant experiences

3. **Project Relevance**

   - Matches technologies and descriptions
   - Higher weight for technology matches
   - Useful for demonstrating practical skills

4. **Relevance Score**
   - Overall score from 0-100
   - Based on skill matches and experience
   - Higher score = better fit

## Integration with Cover Letters

Parsed data can enhance cover letter generation:

```python
# Generate cover letter using parsed data
parsed_data = requests.get(f"{BASE_URL}/resumes/{resume_id}/parsed-data").json()
job = requests.get(f"{BASE_URL}/jobs/{job_id}").json()

# Cover letter generator can now use:
# - parsed_data['first_name'] for personalization
# - parsed_data['technical_skills'] for highlighting skills
# - parsed_data['work_experience'] for relevant experience
# - parsed_data['projects'] for portfolio examples

response = requests.post(
    f"{BASE_URL}/cover-letters/generate",
    json={
        "resume_id": resume_id,
        "job_id": job_id,
        "tone": "professional"
    }
)
```

## Configuration

### Ollama Setup

```bash
# Install Ollama
curl https://ollama.ai/install.sh | sh

# Pull llama2 model
ollama pull llama2

# Verify it's running
curl http://localhost:11434/api/tags
```

### Environment Variables

```env
# .env file
OLLAMA_BASE_URL=http://localhost:11434
```

## Database Schema

The `ParsedResumeData` table stores:

```sql
CREATE TABLE parsed_resume_data (
    id INTEGER PRIMARY KEY,
    resume_id INTEGER UNIQUE,
    first_name VARCHAR,
    last_name VARCHAR,
    email VARCHAR,
    phone VARCHAR,
    location VARCHAR,
    linkedin_url VARCHAR,
    github_url VARCHAR,
    portfolio_url VARCHAR,
    summary TEXT,
    technical_skills JSON,
    soft_skills JSON,
    work_experience JSON,
    education JSON,
    projects JSON,
    certifications JSON,
    years_of_experience FLOAT,
    parsed_timestamp DATETIME,
    parser_version VARCHAR,
    FOREIGN KEY (resume_id) REFERENCES resumes(id)
);
```

## Best Practices

1. **Parse After Upload**

   - Parse resumes immediately after upload
   - Store parsed data for quick access

2. **Use Job Context**

   - Provide job description when parsing
   - AI will highlight relevant information

3. **Re-parse When Needed**

   - Update parsing when improving parser
   - Re-parse for different job contexts

4. **Handle Missing Data**

   - Not all fields will be extracted
   - Fallback to regex when AI fails
   - Validate critical fields (email, name)

5. **Match Before Applying**
   - Check relevance score before applying
   - Focus on jobs with 60%+ match
   - Review matching skills and experience

## Troubleshooting

### Ollama Not Available

**Error:** Parsing falls back to regex

**Solution:**

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve

# Pull model
ollama pull llama2
```

### Poor Extraction Quality

**Problem:** Missing or incorrect fields

**Solutions:**

- Ensure resume has clear structure
- Use standard section headers (Education, Experience, Skills)
- Include contact info at top
- Provide job context for better tailoring

### Parsing Timeout

**Problem:** AI parsing takes too long

**Solutions:**

- Increase timeout in `resume_parser.py`
- Use smaller/faster Ollama model
- Fallback to regex parsing

## Future Enhancements

- [ ] Support for more resume formats (LinkedIn, JSON Resume)
- [ ] Custom skill extraction from job postings
- [ ] AI-powered skill gap analysis
- [ ] Resume scoring and improvement suggestions
- [ ] Multi-language support
- [ ] Resume anonymization for blind applications
- [ ] Automatic resume tailoring for specific jobs

## Related Documentation

- [API Reference](API_REFERENCE.md)
- [Quick Start Guide](QUICKSTART.md)
- [Resume Download](RESUME_DOWNLOAD.md)
- [Docker Setup](DOCKER_SETUP.md)
