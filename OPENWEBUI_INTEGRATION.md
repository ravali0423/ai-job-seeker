# OpenWebUI Tool Configuration for AI Job Seeker API

This document provides the configuration needed to integrate the AI Job Seeker API with OpenWebUI.

## Tool Definition

Create a new tool in OpenWebUI with the following configuration:

### Basic Information

- **Name**: AI Job Seeker
- **Description**: Complete job application assistant - upload resumes, search jobs, and generate custom cover letters
- **API Base URL**: `http://localhost:8000` (or your deployed URL)

## Available Tool Functions

### 1. Upload Resume

**Endpoint**: `POST /upload-resume/`

**Description**: Upload a resume file (PDF or DOCX) and extract text with vector embeddings

**Parameters**:

- `file` (file): Resume file to upload

**Example Usage**:

```python
# In OpenWebUI tool
def upload_resume(file_path: str) -> dict:
    """Upload a resume and return the resume ID"""
    with open(file_path, 'rb') as f:
        response = requests.post(
            "http://localhost:8000/upload-resume/",
            files={'file': f}
        )
    return response.json()
```

### 2. Search Jobs

**Endpoint**: `POST /jobs/search/`

**Description**: Search for job listings based on keywords and filters

**Parameters**:

- `query` (string): Job search query (e.g., "Python developer")
- `location` (string, optional): Job location
- `job_type` (string, optional): Type of job (Full-time, Part-time, etc.)
- `n_results` (integer, default=10): Number of results to return

**Example Usage**:

```python
def search_jobs(query: str, location: str = None, n_results: int = 10) -> dict:
    """Search for jobs matching the query"""
    response = requests.post(
        "http://localhost:8000/jobs/search/",
        json={
            "query": query,
            "location": location,
            "n_results": n_results
        }
    )
    return response.json()
```

### 3. Save Job Listing

**Endpoint**: `POST /jobs/`

**Description**: Save a job listing to the database

**Parameters**:

- `title` (string): Job title
- `company` (string): Company name
- `description` (string): Job description
- `location` (string, optional): Job location
- `job_type` (string, optional): Type of job
- `salary_range` (string, optional): Salary information
- `requirements` (string, optional): Job requirements
- `url` (string, optional): Job posting URL
- `source` (string, optional): Where the job was found

**Example Usage**:

```python
def save_job(title: str, company: str, description: str, **kwargs) -> dict:
    """Save a job listing to the database"""
    job_data = {
        "title": title,
        "company": company,
        "description": description,
        **kwargs
    }
    response = requests.post(
        "http://localhost:8000/jobs/",
        json=job_data
    )
    return response.json()
```

### 4. Generate Cover Letter

**Endpoint**: `POST /cover-letters/generate/`

**Description**: Generate a custom cover letter for a specific resume and job

**Parameters**:

- `resume_id` (integer): ID of the uploaded resume
- `job_id` (integer): ID of the saved job
- `tone` (string, optional): Tone of the letter (professional, enthusiastic, formal)
- `additional_info` (string, optional): Additional information to include

**Example Usage**:

```python
def generate_cover_letter(resume_id: int, job_id: int, tone: str = "professional") -> dict:
    """Generate a custom cover letter"""
    response = requests.post(
        "http://localhost:8000/cover-letters/generate/",
        json={
            "resume_id": resume_id,
            "job_id": job_id,
            "tone": tone
        }
    )
    return response.json()
```

### 5. List Resumes

**Endpoint**: `GET /resumes/`

**Description**: List all uploaded resumes

**Example Usage**:

```python
def list_resumes() -> dict:
    """Get a list of all uploaded resumes"""
    response = requests.get("http://localhost:8000/resumes/")
    return response.json()
```

### 6. List Jobs

**Endpoint**: `GET /jobs/`

**Description**: List all saved job listings

**Example Usage**:

```python
def list_saved_jobs() -> dict:
    """Get a list of all saved jobs"""
    response = requests.get("http://localhost:8000/jobs/")
    return response.json()
```

### 7. List Cover Letters

**Endpoint**: `GET /cover-letters/`

**Description**: List all generated cover letters

**Parameters**:

- `resume_id` (integer, optional): Filter by resume
- `job_id` (integer, optional): Filter by job

**Example Usage**:

```python
def list_cover_letters(resume_id: int = None) -> dict:
    """Get a list of all generated cover letters"""
    params = {}
    if resume_id:
        params['resume_id'] = resume_id
    response = requests.get("http://localhost:8000/cover-letters/", params=params)
    return response.json()
```

## Complete OpenWebUI Tool Example

```python
"""
title: AI Job Seeker Tool
author: Your Name
version: 1.0.0
description: Complete job application assistant
"""

import requests
from typing import Optional

class Tools:
    def __init__(self):
        self.base_url = "http://localhost:8000"

    def upload_resume(self, file_path: str) -> dict:
        """
        Upload a resume file and extract text.

        :param file_path: Path to the resume file (PDF or DOCX)
        :return: Upload response with resume_id
        """
        with open(file_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/upload-resume/",
                files={'file': f}
            )
        return response.json()

    def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        n_results: int = 10
    ) -> dict:
        """
        Search for jobs matching the query.

        :param query: Job search query (e.g., "Python developer")
        :param location: Job location (optional)
        :param job_type: Type of job - Full-time, Part-time, etc. (optional)
        :param n_results: Number of results to return
        :return: List of job search results
        """
        payload = {
            "query": query,
            "n_results": n_results
        }
        if location:
            payload["location"] = location
        if job_type:
            payload["job_type"] = job_type

        response = requests.post(
            f"{self.base_url}/jobs/search/",
            json=payload
        )
        return response.json()

    def save_job(
        self,
        title: str,
        company: str,
        description: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        salary_range: Optional[str] = None,
        requirements: Optional[str] = None,
        url: Optional[str] = None
    ) -> dict:
        """
        Save a job listing to the database.

        :param title: Job title
        :param company: Company name
        :param description: Job description
        :param location: Job location (optional)
        :param job_type: Type of job (optional)
        :param salary_range: Salary information (optional)
        :param requirements: Job requirements (optional)
        :param url: Job posting URL (optional)
        :return: Saved job details with job_id
        """
        job_data = {
            "title": title,
            "company": company,
            "description": description,
        }

        if location:
            job_data["location"] = location
        if job_type:
            job_data["job_type"] = job_type
        if salary_range:
            job_data["salary_range"] = salary_range
        if requirements:
            job_data["requirements"] = requirements
        if url:
            job_data["url"] = url

        response = requests.post(
            f"{self.base_url}/jobs/",
            json=job_data
        )
        return response.json()

    def generate_cover_letter(
        self,
        resume_id: int,
        job_id: int,
        tone: str = "professional",
        additional_info: Optional[str] = None
    ) -> dict:
        """
        Generate a custom cover letter for a resume and job.

        :param resume_id: ID of the uploaded resume
        :param job_id: ID of the saved job
        :param tone: Tone of the letter (professional, enthusiastic, formal)
        :param additional_info: Additional information to include (optional)
        :return: Generated cover letter
        """
        payload = {
            "resume_id": resume_id,
            "job_id": job_id,
            "tone": tone
        }
        if additional_info:
            payload["additional_info"] = additional_info

        response = requests.post(
            f"{self.base_url}/cover-letters/generate/",
            json=payload
        )
        return response.json()

    def list_resumes(self) -> dict:
        """
        Get a list of all uploaded resumes.

        :return: List of resumes
        """
        response = requests.get(f"{self.base_url}/resumes/")
        return response.json()

    def list_jobs(self) -> dict:
        """
        Get a list of all saved jobs.

        :return: List of jobs
        """
        response = requests.get(f"{self.base_url}/jobs/")
        return response.json()

    def list_cover_letters(
        self,
        resume_id: Optional[int] = None,
        job_id: Optional[int] = None
    ) -> dict:
        """
        Get a list of generated cover letters.

        :param resume_id: Filter by resume ID (optional)
        :param job_id: Filter by job ID (optional)
        :return: List of cover letters
        """
        params = {}
        if resume_id:
            params["resume_id"] = resume_id
        if job_id:
            params["job_id"] = job_id

        response = requests.get(
            f"{self.base_url}/cover-letters/",
            params=params
        )
        return response.json()
```

## Example Conversation Flow

1. **User**: "Help me find Python developer jobs in San Francisco"
2. **AI**: Calls `search_jobs("Python developer", "San Francisco")`
3. **User**: "Save the first job to my database"
4. **AI**: Calls `save_job()` with the job details
5. **User**: "Generate a cover letter for this job using my latest resume"
6. **AI**: Calls `list_resumes()` to get resume_id, then `generate_cover_letter(resume_id, job_id)`
7. **User**: "Show me the cover letter"
8. **AI**: Returns the generated cover letter content

## Notes

- Make sure the API server is running before using the tool
- Update `base_url` if deploying to a different server
- The API uses SQLite by default - great for development, consider PostgreSQL for production
- Cover letter generation currently uses templates - integrate with LLM for better results
- Job search currently returns mock data - integrate with real job board APIs for production use
