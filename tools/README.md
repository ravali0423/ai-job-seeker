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

The tool provides 13 comprehensive functions:

### Resume Management (5 functions)

- **`upload_resume(file_path: str)`**

  - Upload and process a resume (PDF/DOCX)
  - Extracts text and creates vector embeddings
  - Returns resume ID for later use

- **`list_resumes()`**

  - View all uploaded resumes
  - Shows ID, filename, size, and upload date
  - Includes download URLs for each resume

- **`search_resumes(query: str, n_results: int)`**

  - **NEW!** Semantic search across all resumes
  - Uses vector embeddings to find matches
  - Search by skills, experience, role, or keywords
  - Returns similarity scores (0-100%)
  - Perfect for finding candidates or similar resumes

- **`download_resume(resume_id: int, save_path: str)`**

  - Download original resume file
  - Returns file path or download URL
  - Useful for viewing uploaded resumes

- **`parse_resume(resume_id: int, job_context: str)`**
  - Extract structured data from resume using AI
  - Extracts: name, email, phone, skills, experience, education, projects
  - Optional job context for tailored parsing
  - Returns comprehensive structured data

### Resume Parsing & Matching (2 functions)

- **`get_parsed_resume(resume_id: int)`**

  - Retrieve previously parsed resume data
  - Shows all extracted fields
  - Must parse resume first

- **`match_resume_to_job(resume_id: int, job_id: int)`**
  - **NEW!** Analyze resume-job compatibility
  - Returns relevance score (0-100)
  - Shows matching skills
  - Identifies relevant experience and projects
  - Helps prioritize job applications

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

### Example 1: Complete Job Application Flow with Resume Parsing

**User**: "Help me apply for a Python developer job"

**Assistant** (using tools):

```
1. "First, I need your resume. Please upload it using:
   upload_resume('/path/to/your/resume.pdf')"

2. After upload: "Great! Your resume (ID #1) has been processed.
   Let me parse it to extract your skills and experience..."

   Calls: parse_resume(resume_id=1)

3. "I've extracted your information:
   - Name: John Doe
   - Skills: Python, FastAPI, Docker, AWS, React
   - 5 years of experience
   - 3 relevant projects

   Now let me search for Python developer jobs..."

   Calls: search_jobs("Python developer", location="Remote", n_results=10)

4. "I found 10 Python developer positions. Let me match your resume
   to the top job..."

   Calls: match_resume_to_job(resume_id=1, job_id=1)

5. "Great news! You have an 85% match with 'Senior Python Developer at Tech Corp'
   - Matching skills: Python, FastAPI, Docker, AWS
   - 2 highly relevant projects
   - 1 directly relevant work experience

   Shall I generate a cover letter for this position?"

6. User: "Yes, please!"

   Calls: generate_cover_letter(resume_id=1, job_id=1, tone="professional")

7. "Here's your custom cover letter highlighting your matching skills
   and relevant experience:
   [Shows generated cover letter]"
```

### Example 2: Parse and Analyze Resume

**User**: "Parse my resume and show me what skills you found"

**Assistant**:

```
Calls: parse_resume(resume_id=1)

Returns:
- Personal Info: Name, email, phone, location
- 15 Technical Skills: Python, JavaScript, React, etc.
- 5 Work Experiences with details
- 3 Projects with technologies
- Education and certifications
```

### Example 3: Smart Job Matching

**User**: "Which jobs match my resume best?"

**Assistant**:

```
First calls: get_parsed_resume(resume_id=1)
Then calls: list_jobs()

For each job:
  Calls: match_resume_to_job(resume_id=1, job_id=X)

Returns: Ranked list of jobs with relevance scores:
- Job #5: 92% match (Excellent!)
- Job #3: 78% match (Good)
- Job #1: 65% match (Moderate)
```

### Example 4: Search Resumes by Skills

**User**: "Find resumes with Python and AWS experience"

**Assistant**:

```
Calls: search_resumes("Python AWS cloud experience", n_results=10)

Returns:
🎯 Resume #3: 87% match (Excellent) - "Senior_Python_Developer.pdf"
✅ Resume #1: 72% match (Good) - "Fullstack_Engineer_Resume.pdf"
👍 Resume #5: 58% match (Moderate) - "DevOps_Resume.pdf"

Shows preview of resume content and similarity scores
```

### Example 5: Find Candidates for a Role

**User**: "Find the best resumes for a machine learning engineer position"

**Assistant**:

```
Calls: search_resumes("machine learning engineer data science TensorFlow PyTorch", n_results=5)

Returns top 5 matching resumes with:
- Similarity scores
- Resume previews
- Upload dates
- Resume IDs for further analysis

Then can:
- Parse each resume: parse_resume(resume_id)
- Match to specific job: match_resume_to_job(resume_id, job_id)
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

### parse_resume

- `resume_id` (required): ID from upload_resume or list_resumes
- `job_context` (optional): Job description to tailor parsing

### get_parsed_resume

- `resume_id` (required): ID from list_resumes

### match_resume_to_job

- `resume_id` (required): ID from list_resumes (must be parsed first)
- `job_id` (required): ID from search_jobs or list_jobs

### download_resume

- `resume_id` (required): ID from list_resumes
- `save_path` (optional): Directory to save file

### search_resumes

- `query` (required): Search query (skills, experience, role, keywords)
- `n_results` (optional): Number of results (default: 5, max: 20)

**Example queries:**

- "Python developer with AWS experience"
- "Machine learning engineer with PhD"
- "5 years full stack development React Node.js"
- "Data scientist pandas scikit-learn"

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
2. **Parse your resume** to extract structured data for better matching
3. **Use match_resume_to_job** to find the best opportunities
4. **Save interesting jobs** to generate targeted cover letters
5. **Use specific keywords** in job searches
6. **Try different tones** for cover letters to match company culture
7. **Provide additional context** when generating cover letters for better personalization
8. **Check relevance scores** before applying - focus on 60%+ matches
9. **Highlight matching skills** from the match analysis in your applications

## Support

For issues or questions:

- Check the main README.md for API documentation
- Review OPENWEBUI_INTEGRATION.md for detailed integration guide
- Check logs in the terminal running the API server
- Verify all prerequisites are met
