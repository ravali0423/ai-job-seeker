# OpenWebUI Tool - AI Job Seeker

This directory contains the OpenWebUI tool integration for the AI Job Seeker API.

## File: `ai_job_seeker.py`

This is a complete OpenWebUI tool that provides AI-powered job application assistance.

## Installation in OpenWebUI

### Method 1: Direct Upload

1. Open your OpenWebUI instance
2. Go to **Workspace** → **Tools**
3. Click **"+ Create Tool"** or **"Import Tool"**
4. Copy the entire contents of `ai_job_seeker.py`
5. Paste it into the tool editor
6. Click **Save**

### Method 2: Copy to OpenWebUI Tools Directory

If you have access to the OpenWebUI server:

```bash
# Copy the tool file to OpenWebUI's tools directory
cp ai_job_seeker.py /path/to/open-webui/tools/
```

## Configuration

The tool connects to your AI Job Seeker API. By default, it uses `http://localhost:8000`.

To change the API URL, set the environment variable in OpenWebUI:

```bash
AI_JOB_SEEKER_API_URL=http://host.docker.internal:8000
```

## Prerequisites

Before using this tool, ensure:

1. **AI Job Seeker API is running**:

   ```bash
   cd /path/to/ai-job-seeker
   source venv/bin/activate
   uvicorn main:app --reload
   ```

   Verify it's running:

   ```bash
   curl http://localhost:8000/
   ```

2. **Ollama is running** (for AI-powered cover letter generation):

   ```bash
   # Check if Ollama is running
   curl http://localhost:11434/api/tags

   # Start Ollama if not running
   ollama serve
   ```

3. **Required Ollama model is available**:

   ```bash
   # Pull the model (default: llama3.2)
   ollama pull llama3.2

   # Or use a different model by updating config.py
   ```

4. **JSearch API Key** is configured in `.env`:
   ```
   JSEARCH_API_KEY=your-api-key-here
   ```

## Available Functions

The tool provides 8 comprehensive functions:

### Resume Management (2 functions)

- **`upload_resume(file_path: str)`**

  - Upload and process a resume (PDF/DOCX)
  - Extracts text and creates vector embeddings
  - Returns resume ID for later use

- **`list_resumes()`**
  - View all uploaded resumes
  - Shows ID, filename, size, and upload date

### Job Search (3 functions)

- **`search_jobs(query: str, location: str, job_type: str, n_results: int)`**

  - Search real job listings using JSearch API
  - Supports location and job type filters
  - Returns top matching jobs

- **`save_job(title, company, description, location, job_type, salary_range, requirements, url)`**

  - Save a job posting to database
  - Required for cover letter generation
  - Returns job ID

- **`list_jobs()`**
  - View all saved jobs
  - Shows job details and IDs

### Cover Letter Generation (3 functions)

- **`generate_cover_letter(resume_id: int, job_id: int, tone: str, additional_info: str)`**

  - Generate AI-powered custom cover letter
  - Uses Ollama for personalization
  - Tone options: professional, enthusiastic, formal
  - Returns generated cover letter

- **`list_cover_letters(resume_id: int)`**

  - View all generated cover letters
  - Optional filter by resume

- **`get_cover_letter(cover_letter_id: int)`**
  - Retrieve full cover letter by ID
  - Shows complete formatted letter

## Example Usage in OpenWebUI

### Example 1: Complete Job Application Flow

**User**: "Help me apply for a Python developer job"

**Assistant** (using tools):

```
1. "First, I need your resume. Please upload it using:
   upload_resume('/path/to/your/resume.pdf')"

2. After upload: "Great! Your resume (ID #1) has been processed.
   Let me search for Python developer jobs..."

   Calls: search_jobs("Python developer", location="Remote", n_results=10)

3. "I found 10 Python developer positions. Here are the top matches:
   [Shows job listings]

   Which job interests you? I can save it and generate a cover letter."

4. User: "Save the first one"

   Calls: save_job(title="Senior Python Developer",
                   company="Tech Corp",
                   description="...", ...)

5. "Job saved as ID #1. Generating your personalized cover letter..."

   Calls: generate_cover_letter(resume_id=1, job_id=1, tone="professional")

6. "Here's your custom cover letter:
   [Shows generated cover letter]"
```

### Example 2: Quick Job Search

**User**: "Find remote data science jobs in San Francisco"

**Assistant**:

```
Calls: search_jobs("data scientist", location="San Francisco", n_results=5)

Returns: List of 5 matching remote data science positions with details
```

### Example 3: Generate Cover Letter

**User**: "Generate an enthusiastic cover letter for resume #2 and job #5"

**Assistant**:

```
Calls: generate_cover_letter(resume_id=2, job_id=5, tone="enthusiastic")

Returns: AI-generated personalized cover letter
```

### Example 4: View Previous Work

**User**: "Show me all my cover letters"

**Assistant**:

```
Calls: list_cover_letters()

Returns: List of all previously generated cover letters with previews
```

## Function Parameters

### upload_resume

- `file_path` (required): Absolute path to PDF or DOCX resume file

### search_jobs

- `query` (required): Job search keywords (e.g., "Python developer")
- `location` (optional): Location filter (e.g., "San Francisco", "Remote")
- `job_type` (optional): "Full-time", "Part-time", "Contract", etc.
- `n_results` (optional): Number of results (default: 5, max: 10)

### save_job

- `title` (required): Job title
- `company` (required): Company name
- `description` (required): Full job description
- `location` (optional): Job location
- `job_type` (optional): Employment type
- `salary_range` (optional): Salary information
- `requirements` (optional): Job requirements
- `url` (optional): Application URL

### generate_cover_letter

- `resume_id` (required): ID from upload_resume or list_resumes
- `job_id` (required): ID from save_job or list_jobs
- `tone` (optional): "professional" (default), "enthusiastic", or "formal"
- `additional_info` (optional): Extra details to include

## Troubleshooting

### "Error: Could not connect to API"

- Ensure the AI Job Seeker API is running (`uvicorn main:app --reload`)
- Check the API URL is correct (default: http://localhost:8000)
- Verify with: `curl http://localhost:8000/`

### "Error: Ollama request timed out"

- Make sure Ollama is running: `ollama serve`
- Check Ollama is accessible: `curl http://localhost:11434/api/tags`
- Ensure the model is pulled: `ollama pull llama3.2`

### "Error: No jobs found"

- Check your JSearch API key is configured in `.env`
- Try broader search terms
- Check the JSearch API status

### "Error: Resume not found"

- Use `list_resumes()` to see available resume IDs
- Ensure resume was uploaded successfully

### "Error: Job not found"

- Use `list_jobs()` to see available job IDs
- Save the job first using `save_job()`

## Tips for Best Results

1. **Upload resume first** before searching for jobs
2. **Save interesting jobs** to generate targeted cover letters
3. **Use specific keywords** in job searches
4. **Try different tones** for cover letters to match company culture
5. **Provide additional context** when generating cover letters for better personalization

## Support

For issues or questions:

- Check the main README.md for API documentation
- Review OPENWEBUI_INTEGRATION.md for detailed integration guide
- Check logs in the terminal running the API server
- Verify all prerequisites are met
