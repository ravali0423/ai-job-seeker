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

The tool provides 17 comprehensive functions across 5 categories:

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

  - Semantic search across all resumes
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
  - Analyze resume-job compatibility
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

### RAG-Enhanced Functions (4 functions)

**NEW!** Advanced Retrieval-Augmented Generation (RAG) for superior quality:

- **`generate_cover_letter_rag(resume_id: int, job_id: int, tone: str, additional_info: str)`**

  - **🚀 UPGRADED** cover letter generation using RAG
  - Retrieves only relevant resume sections for focused context
  - Higher quality, more targeted output than standard generation
  - Shows quality metrics (relevance score, sections used)
  - Recommended over standard generate_cover_letter

- **`find_best_candidates(job_description: str, top_k: int)`**

  - **🎯 RECRUITING TOOL** - Find best candidates for a job
  - Searches all resumes with AI-powered analysis
  - Returns ranked candidates with match scores
  - Generates comprehensive hiring recommendations
  - Perfect for hiring managers and recruiters

- **`recommend_jobs(resume_id: int, top_k: int)`**

  - **💼 JOB SEEKER TOOL** - Get personalized job recommendations
  - Matches resume to all available jobs
  - AI-generated application tips for each job
  - Shows skill alignment and match scores
  - Helps prioritize applications

- **`comprehensive_match_analysis(resume_id: int, job_id: int)`**
  - **🔍 DEEP ANALYSIS** - Comprehensive resume-job fit analysis
  - Combines structural matching with AI insights
  - Detailed strengths, gaps, and recommendations
  - Fit assessment (strong/moderate/weak)
  - Actionable next steps based on match quality

## Example Usage in OpenWebUI

### Example 1: RAG-Enhanced Cover Letter Generation (RECOMMENDED)

**User**: "Generate a high-quality cover letter for my resume and the Software Engineer job"

**Assistant** (using RAG tools):

```
1. First ensures resume is parsed:
   Calls: parse_resume(resume_id=1)

2. Uses RAG for superior quality:
   Calls: generate_cover_letter_rag(resume_id=1, job_id=3, tone="professional")

3. Returns:
   ✨ RAG-ENHANCED COVER LETTER GENERATED

   📊 Quality Metrics:
   - Relevance Score: 87%
   - Matching Skills: 8
   - Relevant Sections Used: 3
   - Generation Method: resume_job_matching

   ✅ Matching Skills: Python, FastAPI, Docker, PostgreSQL, React, AWS, CI/CD, Git

   📝 COVER LETTER:
   [Highly targeted cover letter focusing on relevant experience only]

   💡 What makes this RAG-enhanced?
   - Only relevant experience and projects were used (not entire resume)
   - Skills were matched to job requirements before generation
   - Context was focused for more targeted, higher-quality output
```

### Example 2: Find Best Candidates (Recruiting Use Case)

**User**: "Find the best candidates for a Senior Python Developer position with AWS experience"

**Assistant**:

```
Calls: find_best_candidates(
  job_description="Senior Python Developer with 5+ years experience. Must have AWS, Docker, FastAPI knowledge. Team lead experience preferred.",
  top_k=5
)

Returns:
🎯 BEST CANDIDATES FOUND

📋 Job: Senior Python Developer with 5+ years experience...
👥 Total Candidates: 5

📊 TOP CANDIDATES:

1. Senior_Developer_Resume.pdf
   🆔 ID: abc-123
   📈 Match Score: 92%
   📄 Preview: "Senior Software Engineer with 7 years Python... AWS certified..."

2. FullStack_Engineer.pdf
   🆔 ID: def-456
   📈 Match Score: 85%
   📄 Preview: "Full-stack developer specializing in Python backend... Docker/K8s..."

[... more candidates ...]

🤖 AI ANALYSIS:
The top candidate has exceptional alignment with all key requirements:
- 7 years Python experience (exceeds 5-year requirement)
- AWS certified professional with 4 years cloud experience
- Led a team of 5 developers (meets team lead preference)
- Strong FastAPI and Docker skills evident in recent projects

Candidate #2 is also a strong match with excellent full-stack skills...
[detailed analysis continues]

💡 Next Steps:
1. Review top candidates in detail
2. Use match_resume_to_job() to see skill alignment
3. Generate personalized outreach messages
```

### Example 3: Personalized Job Recommendations

**User**: "What are the best job matches for my resume?"

**Assistant**:

```
Calls: recommend_jobs(resume_id=1, top_k=5)

Returns:
🎯 PERSONALIZED JOB RECOMMENDATIONS

👤 Candidate: John Doe
💼 Total Matches: 5

📊 TOP JOB MATCHES:

1. Senior Backend Engineer at Tech Corp
   🆔 Job ID: job-789
   📈 Match Score: 91%
   ✅ Matching Skills (7): Python, FastAPI, Docker, PostgreSQL, AWS
   📄 Description: We're seeking a Senior Backend Engineer...

2. Full Stack Developer at StartupCo
   🆔 Job ID: job-456
   📈 Match Score: 84%
   ✅ Matching Skills (6): Python, React, Docker, Git, CI/CD
   📄 Description: Join our fast-paced startup...

[... more jobs ...]

🤖 AI RECOMMENDATIONS & TIPS:

For Senior Backend Engineer (91% match):
✅ HIGHLY RECOMMENDED - Your experience aligns perfectly
- Emphasize your 5 years of Python backend development
- Highlight the microservices project using FastAPI
- Mention AWS certifications prominently
- Lead with the scalability achievements from your current role

For Full Stack Developer (84% match):
✅ GOOD FIT - Strong alignment with startup needs
- Your React experience is a key differentiator
- Emphasize ability to work in fast-paced environments
- Mention the full-stack project you led
[... more tips ...]

💡 Next Steps:
1. Review job details
2. Generate tailored cover letters: generate_cover_letter_rag(resume_id=1, job_id=789)
3. Highlight matching skills in applications
```

### Example 4: Comprehensive Match Analysis

**User**: "Should I apply for this job? Give me a detailed analysis."

**Assistant**:

```
Calls: comprehensive_match_analysis(resume_id=1, job_id=5)

Returns:
🔍 COMPREHENSIVE MATCH ANALYSIS

📊 Match Metrics:
- Overall Relevance Score: 78%
- Matching Skills: 9
- Relevant Experience: 2 positions
- Relevant Projects: 2 projects

✅ Matching Skills:
Python, FastAPI, Docker, PostgreSQL, AWS, Redis, Git, CI/CD, REST APIs

🤖 AI ANALYSIS:

Overall Fit Assessment: STRONG CANDIDATE
You demonstrate excellent technical alignment with this Senior Backend Developer role.

Key Strengths:
1. Technical Stack Match (90%): Your Python/FastAPI expertise directly matches their core stack
2. Cloud Experience: 3 years of AWS experience aligns with their cloud-first architecture
3. Scale Experience: Your work on systems handling 10M+ requests shows capability for their scale requirements
4. Modern Practices: Strong CI/CD and containerization skills match their DevOps culture

Potential Gaps:
1. GraphQL: They mention GraphQL as nice-to-have, which isn't in your experience
2. Team Size: They have a 20-person eng team; your largest team was 8
3. Domain: FinTech domain experience would be beneficial but not required

Recommendation: STRONG FIT - Highly recommended to apply
Your technical skills and experience level are well-aligned. The gaps are minor and addressable.

---

💡 Recommendations:
✅ STRONG FIT - Highly recommended to apply
1. Generate a tailored cover letter emphasizing matching skills
2. Highlight relevant experience and projects in application
3. Prepare interview examples from matching work experience
4. Apply promptly - you're a strong candidate!

Next Step:
generate_cover_letter_rag(resume_id=1, job_id=5)
```

### Example 5: Complete Job Application Flow with RAG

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

### RAG Function Parameters

#### generate_cover_letter_rag

- `resume_id` (required): ID from list_resumes (must be parsed first)
- `job_id` (required): ID from list_jobs
- `tone` (optional): "professional" (default), "enthusiastic", "formal", "creative"
- `additional_info` (optional): Extra context to include in the letter

**Why use RAG version?**

- Higher quality and more focused output
- Uses only relevant resume sections (not entire resume)
- Pre-matched skills before generation
- Better alignment with job requirements
- Quality metrics included

#### find_best_candidates

- `job_description` (required): Full job description text or summary
- `top_k` (optional): Number of candidates to return (default: 5)

**Use cases:**

- Recruiting: Find candidates for a job opening
- Talent search: Identify qualified individuals
- Team building: Find people with specific skill combinations

**Tips:**

- Include key requirements in job description
- Mention must-have skills explicitly
- Specify experience level needed
- Include team/company context for better matching

#### recommend_jobs

- `resume_id` (required): ID from list_resumes (must be parsed first)
- `top_k` (optional): Number of job recommendations (default: 5)

**Use cases:**

- Job seekers looking for best opportunities
- Career advisors helping clients
- Discovering opportunities matching specific skills

**Benefits:**

- Personalized recommendations based on skills
- Application tips for each job
- Prioritized by match score
- Actionable insights

#### comprehensive_match_analysis

- `resume_id` (required): ID from list_resumes (must be parsed first)
- `job_id` (required): ID from list_jobs

**What you get:**

- Overall relevance score
- Detailed skills matching
- Relevant experience count
- Relevant projects count
- AI-generated analysis of fit
- Strengths and gaps assessment
- Application recommendation (strong/moderate/weak fit)
- Actionable next steps

**When to use:**

- Before applying to assess fit
- To prepare for interviews
- To identify areas to emphasize
- To understand competitiveness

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

### General Workflow

1. **Upload resume first** before searching for jobs
2. **Parse your resume** to extract structured data (enables RAG features)
3. **Search for jobs** or let AI recommend jobs for you
4. **Save interesting jobs** to the database
5. **Use RAG features** for superior quality results

### RAG-Enhanced Workflow (RECOMMENDED)

1. **Parse your resume**: `parse_resume(resume_id=1)`
2. **Get job recommendations**: `recommend_jobs(resume_id=1, top_k=10)`
3. **Analyze fit**: `comprehensive_match_analysis(resume_id=1, job_id=X)`
4. **Generate cover letter**: `generate_cover_letter_rag(resume_id=1, job_id=X)`

### For Job Seekers

1. **Use RAG cover letter generation** instead of standard - much better quality
2. **Get personalized job recommendations** - don't just search blindly
3. **Analyze match before applying** - focus on 70%+ matches
4. **Check relevance scores** - prioritize high-match opportunities
5. **Use AI tips** from recommendations to tailor applications
6. **Highlight matching skills** from analysis in your cover letters

### For Recruiters/Hiring Managers

1. **Use find_best_candidates** to search across all resumes
2. **Review AI-generated analysis** for quick candidate assessment
3. **Check match scores** to prioritize interviews
4. **Use comprehensive analysis** for detailed candidate evaluation
5. **Search by specific skills** to find niche expertise

### Cover Letter Quality Tips

1. **Always use RAG version** (`generate_cover_letter_rag`) for best results
2. **Parse resume first** - RAG needs structured data
3. **Provide job context** when parsing for better extraction
4. **Try different tones** to match company culture:
   - `professional`: Corporate, traditional companies
   - `enthusiastic`: Startups, dynamic environments
   - `formal`: Government, academic, senior positions
   - `creative`: Design, marketing, creative roles
5. **Add additional_info** for personalization:
   - Why you're interested in the company
   - Specific projects that relate
   - Career goals alignment
6. **Check quality metrics** in the output:
   - Relevance score >70% = excellent
   - 50-70% = good
   - <50% = may need to improve resume or choose different job

### Matching and Analysis Tips

1. **Parse before matching** - matching requires structured data
2. **Review matching skills** - these should be in your cover letter
3. **Focus on relevant experience** - emphasize these sections
4. **Check relevance scores**:
   - 70%+ = Strong fit, definitely apply
   - 50-70% = Moderate fit, apply with focused approach
   - <50% = Weak fit, may want to skip or significantly prep
5. **Use comprehensive analysis** for application strategy:
   - Understand your strengths for this role
   - Identify gaps to address
   - Get AI recommendations on how to apply

## Support

For issues or questions:

- Check the main README.md for API documentation
- Review OPENWEBUI_INTEGRATION.md for detailed integration guide
- Check logs in the terminal running the API server
- Verify all prerequisites are met
