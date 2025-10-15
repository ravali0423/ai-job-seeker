# AI Job Seeker Tool - Usage Guide for OpenWebUI

This guide will help you use the AI Job Seeker tool effectively within OpenWebUI.

## Prerequisites

1. ✅ AI Job Seeker API server running at `http://host.docker.internal:8000`
2. ✅ Ollama running locally at `http://localhost:11434` (for cover letter generation)
3. ✅ JSearch RapidAPI key configured (for job searching)

## Quick Start Workflow

### Step 1: Check Existing Resumes

Before uploading, see if your resume is already in the system:

```
list_resumes()
```

**Expected Output:**

```
📋 Found 2 resume(s):

Resume ID: #1
📄 Filename: john_doe_resume.pdf
📅 Uploaded: 2025-10-15T10:30:00
💾 Size: 245,632 bytes
📝 Type: application/pdf
```

### Step 2: Upload a Resume (If Needed)

**Important:** File upload from OpenWebUI Docker container has limitations. Here are your options:

#### Option A: Use Pre-uploaded Resumes

If your resume is already uploaded (shown in `list_resumes()`), skip to Step 3.

#### Option B: Manual Upload via API

You can upload directly to the API server using curl:

```bash
# On your host machine (not in OpenWebUI)
curl -X POST "http://localhost:8000/upload-resume/" \
  -F "file=@/path/to/your/resume.pdf"
```

Then use `list_resumes()` in OpenWebUI to see the new resume ID.

#### Option C: Using the Tool (If File is Accessible)

If you've set up volume mounts in your Docker setup:

```
upload_resume("/app/uploads/my_resume.pdf")
```

### Step 3: Search for Jobs

Search for job opportunities using keywords:

```
search_jobs("Python developer", "Remote", n_results=5)
```

**Parameters:**

- `query` (required): Job title or keywords (e.g., "Data Scientist", "Software Engineer")
- `location` (optional): Location preference (e.g., "San Francisco", "Remote", "New York")
- `job_type` (optional): "Full-time", "Part-time", "Contract", "Internship"
- `n_results` (optional): Number of results (default: 5, max: 10)

**Example Output:**

```
💼 Found 3 job(s) for 'Python developer' in Remote:

1. Senior Python Developer at Tech Solutions Inc
- Location: Remote
- Similarity Score: 95%
- Preview: Looking for an experienced Python developer with 5+ years...
- Apply: https://example.com/job/123

2. Full Stack Python Engineer at StartupXYZ
...
```

### Step 4: Save Interesting Jobs

After finding jobs you like, save them to the database:

```python
save_job(
    title="Senior Python Developer",
    company="Tech Solutions Inc",
    description="Looking for an experienced Python developer with expertise in FastAPI...",
    location="Remote",
    job_type="Full-time",
    salary_range="$120,000 - $160,000",
    requirements="5+ years Python, FastAPI, PostgreSQL, Docker, AWS",
    url="https://example.com/job/123"
)
```

**Required Fields:**

- `title`: Job title
- `company`: Company name
- `description`: Full job description

**Optional Fields:**

- `location`: Job location
- `job_type`: Employment type
- `salary_range`: Salary information
- `requirements`: Job requirements
- `url`: Application URL

**Output:**

```
✅ Job saved successfully!

Job ID: 1
Title: Senior Python Developer
Company: Tech Solutions Inc
Location: Remote
Type: Full-time

You can now use Job ID #1 to generate a cover letter.
```

### Step 5: List Saved Jobs

Check all your saved jobs:

```
list_jobs()
```

**Output:**

```
💼 Found 2 saved job(s):

Job ID: #1 — Senior Python Developer at Tech Solutions Inc
📍 Location: Remote
💼 Type: Full-time
💰 Salary: $120,000 - $160,000
📊 Source: Manual
📅 Saved: 2025-10-15T11:00:00
```

### Step 6: Generate a Cover Letter

Now generate a personalized cover letter using AI:

```python
generate_cover_letter(
    resume_id=1,
    job_id=1,
    tone="professional",
    additional_info="Emphasize my experience with microservices and cloud architecture"
)
```

**Parameters:**

- `resume_id` (required): Resume ID from `list_resumes()`
- `job_id` (required): Job ID from `list_jobs()`
- `tone` (optional): "professional", "enthusiastic", or "formal"
- `additional_info` (optional): Special instructions for the AI

**Output:**

```
✅ Cover Letter Generated Successfully!

Cover Letter ID: #1
Position: Senior Python Developer at Tech Solutions Inc
Resume Used: #1
AI Model: ollama-llama2
Generated: 2025-10-15T11:30:00

---

Dear Hiring Manager,

I am writing to apply for the Senior Python Developer position at Tech Solutions Inc...

[Full cover letter content]

---
```

### Step 7: Review Your Cover Letters

List all generated cover letters:

```
list_cover_letters()
```

Filter by resume:

```
list_cover_letters(resume_id=1)
```

Get a specific cover letter:

```
get_cover_letter(1)
```

## Common Issues and Solutions

### Issue 1: "Connection refused" Error

**Problem:** Cannot connect to the API server

**Solution:**

1. Check if the API server is running:
   ```bash
   curl http://localhost:8000/
   ```
2. Verify the server is listening on `0.0.0.0:8000`
3. Check Docker network settings

### Issue 2: "File not found" When Uploading Resume

**Problem:** OpenWebUI container can't access local files

**Solutions:**

1. Use `list_resumes()` to check if resume is already uploaded
2. Upload via API directly (see Step 2, Option B)
3. Set up Docker volume mounts for file sharing
4. Contact administrator to configure proper file upload

### Issue 3: "Resume ID not found" or "Job ID not found"

**Problem:** Using wrong IDs

**Solution:**

1. Run `list_resumes()` to get correct resume IDs
2. Run `list_jobs()` to get correct job IDs
3. Copy the exact ID numbers from the output

### Issue 4: Cover Letter Generation Timeout

**Problem:** AI takes too long to generate

**Solutions:**

1. Check if Ollama is running: `curl http://localhost:11434`
2. Wait a bit longer (AI generation can take 30-60 seconds)
3. Try with a shorter resume or simpler job description
4. Restart Ollama service

### Issue 5: No Jobs Found in Search

**Problem:** Job search returns 0 results

**Solutions:**

1. Try broader search terms
2. Remove location filter or use "Remote"
3. Check if JSearch API key is configured correctly
4. Try different job titles or keywords

## Best Practices

### 1. Resume Management

- Keep resume file names descriptive
- Upload once, use multiple times
- Check existing resumes before uploading new ones

### 2. Job Search

- Start with broad keywords, then narrow down
- Use "Remote" for maximum results
- Save only jobs you're seriously interested in

### 3. Cover Letter Generation

- Review generated letters before sending
- Use `additional_info` to highlight specific skills
- Try different tones for different companies
- Keep cover letters under 400 words for best results

### 4. Workflow Efficiency

```
1. list_resumes() → Note your resume_id
2. search_jobs("keyword") → Find interesting jobs
3. save_job(...) → Save the best ones → Note job_id
4. generate_cover_letter(resume_id, job_id) → Generate letter
5. list_cover_letters() → Review all letters
```

## Example Conversation with AI Assistant

**You:** "Help me find Python developer jobs in San Francisco"

**AI:** _Calls `search_jobs("Python developer", "San Francisco")`_

**AI Response:** Shows 5 job listings

**You:** "Save the first job"

**AI:** _Calls `save_job(...)` with details from first result_

**AI Response:** "Job saved with ID #3"

**You:** "Generate a professional cover letter using my resume"

**AI:** _Calls `list_resumes()` to find your resume_id, then calls `generate_cover_letter(1, 3, "professional")`_

**AI Response:** Shows the generated cover letter

**You:** "Can you make it more enthusiastic?"

**AI:** _Calls `generate_cover_letter(1, 3, "enthusiastic")`_

**AI Response:** Shows a new cover letter with enthusiastic tone

## Advanced Features

### Filtering Results

```python
# Search only for full-time positions
search_jobs("Data Scientist", "Remote", job_type="Full-time")

# View cover letters for a specific resume
list_cover_letters(resume_id=1)
```

### Multiple Applications

```python
# Apply to multiple jobs with one resume
resume_id = 1
for job_id in [1, 2, 3]:
    generate_cover_letter(resume_id, job_id)
```

### Custom Instructions

```python
# Add specific details to cover letter
generate_cover_letter(
    resume_id=1,
    job_id=1,
    additional_info="""
    - Mention my 5 years of Python experience
    - Highlight my AWS certification
    - Emphasize my leadership in previous role
    """
)
```

## Support

If you encounter issues:

1. **Check Server Status:**

   - API Server: http://localhost:8000/docs
   - Ollama: http://localhost:11434

2. **Review Logs:**

   - Check API server terminal for errors
   - Look for connection errors in OpenWebUI

3. **Contact Administrator:**
   - Provide error messages
   - Share what you were trying to do
   - Include resume/job IDs if relevant

## API Server URLs

- **From Host:** `http://localhost:8000`
- **From Docker:** `http://host.docker.internal:8000`
- **API Docs:** `http://localhost:8000/docs`
- **Health Check:** `http://localhost:8000/`

## Environment Variables

To customize the API URL, set:

```bash
export AI_JOB_SEEKER_API_URL="http://your-custom-url:8000"
```

---

**Happy Job Hunting! 🎯**
