"""
title: AI Job Seeker Assistant
author: AI Job Seeker Team
author_url: https://github.com/ai-job-seeker
funding_url: https://github.com/ai-job-seeker
version: 3.0.0
description: Complete job application assistant with RAG (Retrieval-Augmented Generation) - upload resumes, search resumes by skills/experience, parse structured data (name, skills, experience), search jobs, match resumes to jobs, generate custom cover letters, RAG-enhanced cover letter generation, find best candidates for recruiting, get personalized job recommendations with AI analysis
"""

import os
import requests
from typing import Optional, Dict, List


class Tools:
    def __init__(self):
        self.citation = True
        # Use internal Docker network if available, otherwise fall back to host.docker.internal
        self.base_url = os.getenv("AI_JOB_SEEKER_API_URL", "http://ai-job-seeker-api:8000")
    
    def upload_resume(self, file_path: str) -> str:
        """
        Upload a resume file (PDF or DOCX) to extract text and create vector embeddings.
        
        NOTE: This function requires the file to be accessible from the OpenWebUI container.
        The file_path should be either:
        1. A path within the container (if you've mounted a volume)
        2. Or use the file upload feature in OpenWebUI's interface
        
        :param file_path: Path to the resume file (PDF or DOCX).
        :return: Upload confirmation with resume ID and details.
        
        ALTERNATIVE: If file upload doesn't work, you can:
        1. First list existing resumes with list_resumes()
        2. Or manually copy the resume to the API server and note the path
        """
        if not file_path:
            return """Error: No file path provided.

**How to upload a resume:**

Option 1: Use the file attachment feature in OpenWebUI
- Attach your resume file to your message
- The system will handle the upload automatically

Option 2: Provide a file path accessible from the container
- Example: "/data/resumes/my_resume.pdf"
- Make sure the file is in a shared volume

Option 3: Check existing resumes
- Use the list_resumes() function to see if your resume is already uploaded

If you continue to have issues, please contact the administrator to configure file upload properly."""
        
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                return f"""Error: File not found at '{file_path}'.

**Troubleshooting:**
1. Make sure the file path is correct
2. Ensure the file is accessible from the OpenWebUI container
3. Check if you need to mount a volume for file access
4. Try using list_resumes() to see existing resumes

**Example valid paths:**
- /app/uploads/resume.pdf (if mounted in container)
- /data/resumes/JohnDoe_Resume.pdf (if shared volume exists)"""
            
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f"{self.base_url}/upload-resume/",
                    files=files,
                    timeout=30
                )
            
            if response.status_code == 200:
                data = response.json()
                return f"""✅ Resume uploaded successfully!

**Resume ID**: {data['resume_id']}
**Filename**: {data['filename']}
**File Size**: {data['file_size']:,} bytes
**Text Length**: {data['text_length']:,} characters
**Uploaded**: {data['upload_timestamp']}

You can now use Resume ID **#{data['resume_id']}** to generate cover letters.

💡 **Next steps:**
- Search for jobs: search_jobs("Python developer", "Remote")
- Save a job: After finding one, use save_job()
- Generate cover letter: generate_cover_letter({data['resume_id']}, job_id)"""
            else:
                return f"Error uploading resume: {response.status_code} - {response.text}"
                
        except FileNotFoundError:
            return f"""Error: File not found at '{file_path}'.

Please ensure:
1. The file exists and the path is correct
2. The file is accessible from the OpenWebUI Docker container
3. You've set up proper volume mounts if needed

To check existing resumes, use: list_resumes()"""
        except PermissionError:
            return f"Error: Permission denied accessing '{file_path}'. Check file permissions."
        except Exception as e:
            return f"""Error uploading resume: {str(e)}

**Common issues:**
- File path not accessible from Docker container
- File format not supported (only PDF and DOCX are accepted)
- Network connection to API server failed

Try using list_resumes() to check if resume was uploaded previously."""
    
    def list_resumes(self) -> str:
        """
        List all uploaded resumes with their details and download links.
        Use this to find resume IDs for generating cover letters.
        :return: List of all resumes in the system with download URLs.
        """
        try:
            response = requests.get(f"{self.base_url}/resumes/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['count'] == 0:
                    return """📋 No resumes found in the system.

**To upload a resume:**
1. Make sure your resume file (PDF or DOCX) is accessible
2. Use: upload_resume("/path/to/your/resume.pdf")

**Note:** If using OpenWebUI in Docker, the file must be accessible from the container.
You may need to set up volume mounts for file access."""
                
                result = f"📋 **Found {data['count']} resume(s):**\n\n"
                for resume in data['resumes']:
                    download_url = f"{self.base_url}/resumes/{resume['id']}/download"
                    result += f"""**Resume ID: #{resume['id']}**
📄 Filename: {resume['filename']}
📅 Uploaded: {resume['upload_timestamp']}
💾 Size: {resume['file_size']:,} bytes
📝 Type: {resume['file_type']}
🔗 Download: {download_url}

"""
                result += "\n💡 **Tips:**\n"
                result += "- Use Resume ID with generate_cover_letter(resume_id, job_id) to create cover letters\n"
                result += "- Click the download link to view or save the original resume file\n"
                result += "- Use download_resume(resume_id) function to get the file directly"
                return result
            else:
                return f"❌ Error listing resumes: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return f"""❌ Connection Error: Could not connect to the API server at {self.base_url}

**Troubleshooting:**
- Check if the API server is running
- Verify the URL is correct (currently: {self.base_url})
- Ensure network connectivity between OpenWebUI container and API server"""
        except Exception as e:
            return f"❌ Error listing resumes: {str(e)}"
    
    def download_resume(self, resume_id: int, save_path: Optional[str] = None) -> str:
        """
        Download a resume file (PDF or DOCX) from the server.
        :param resume_id: ID of the resume to download (get from list_resumes)
        :param save_path: Optional path where to save the file (default: current directory)
        :return: Download confirmation with file path or download URL.
        """
        if not resume_id:
            return """❌ Error: Please provide a resume_id.

**How to find resume ID:**
1. Use: list_resumes()
2. Find the Resume ID from the list
3. Then: download_resume(resume_id=1)"""
        
        try:
            # Get resume metadata first
            metadata_response = requests.get(f"{self.base_url}/resumes/{resume_id}", timeout=10)
            
            if metadata_response.status_code == 404:
                return f"""❌ Resume ID #{resume_id} not found.

Use list_resumes() to see available resumes and their IDs."""
            
            if metadata_response.status_code != 200:
                return f"❌ Error getting resume info: {metadata_response.status_code}"
            
            metadata = metadata_response.json()
            filename = metadata['filename']
            
            # Download the file
            download_url = f"{self.base_url}/resumes/{resume_id}/download"
            download_response = requests.get(download_url, timeout=30, stream=True)
            
            if download_response.status_code == 200:
                # Determine save path
                if save_path:
                    output_path = os.path.join(save_path, filename)
                else:
                    output_path = filename
                
                # Save the file
                with open(output_path, 'wb') as f:
                    for chunk in download_response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size = os.path.getsize(output_path)
                
                return f"""✅ Resume downloaded successfully!

**Resume ID**: #{resume_id}
**Filename**: {filename}
**Saved to**: {output_path}
**Size**: {file_size:,} bytes

The resume file is now available at: {output_path}"""
            else:
                # If download fails, provide the URL for manual download
                return f"""📥 **Resume Download Information:**

**Resume ID**: #{resume_id}
**Filename**: {filename}
**Download URL**: {download_url}

Click the URL above to download the resume file manually.

**Note**: If you're in OpenWebUI, you can access this URL directly in your browser."""
                
        except PermissionError:
            return f"""❌ Permission Error: Cannot write to the specified location.

**Download URL**: {download_url}

Please:
1. Check write permissions for the save path
2. Or use the URL above to download manually"""
        except Exception as e:
            return f"""❌ Error downloading resume: {str(e)}

**Alternative**: Access the download URL directly:
{self.base_url}/resumes/{resume_id}/download"""
    
    def search_resumes(self, query: str, n_results: int = 5) -> str:
        """
        Search for resumes using semantic similarity search.
        Uses vector embeddings to find resumes matching the query.
        
        :param query: Search query (e.g., "Python developer with AWS experience", "Machine learning engineer")
        :param n_results: Number of results to return (default: 5, max: 20)
        :return: List of matching resumes with similarity scores.
        
        **Use cases:**
        - Find resumes with specific skills: "Python, FastAPI, Docker"
        - Search by experience: "5 years software engineering"
        - Search by role: "Senior data scientist"
        - Find candidates: "Machine learning researcher with publications"
        
        **Example:**
        ```
        search_resumes("Python developer with cloud experience", n_results=5)
        ```
        """
        if not query:
            return """❌ Error: Please provide a search query.

**Examples:**
- search_resumes("Python developer with AWS")
- search_resumes("Data scientist with machine learning")
- search_resumes("Full stack engineer React Node.js")
- search_resumes("5 years backend development experience")"""
        
        try:
            # Cap results at reasonable limit
            n_results = min(max(1, n_results), 20)
            
            response = requests.post(
                f"{self.base_url}/search-resumes/",
                params={"query": query, "n_results": n_results},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['results_count'] == 0:
                    return f"""🔍 No resumes found matching: "{query}"

**Try:**
1. Use broader search terms
2. Search for specific skills or technologies
3. Check if resumes are uploaded: list_resumes()

**Example searches:**
- "Python" (broader)
- "software engineer" (job title)
- "AWS cloud" (specific skill)"""
                
                result = f"""🔍 **Found {data['results_count']} resume(s) matching: "{query}"**

"""
                
                for i, resume in enumerate(data['results'], 1):
                    similarity_pct = resume['similarity_score'] * 100
                    
                    # Add match quality indicator
                    if similarity_pct >= 80:
                        match_emoji = "🎯"
                        match_quality = "Excellent match"
                    elif similarity_pct >= 60:
                        match_emoji = "✅"
                        match_quality = "Good match"
                    elif similarity_pct >= 40:
                        match_emoji = "👍"
                        match_quality = "Moderate match"
                    else:
                        match_emoji = "📄"
                        match_quality = "Weak match"
                    
                    result += f"""**{i}. {resume['filename']}** {match_emoji}
🆔 Resume ID: #{resume.get('resume_id', 'N/A')}
📊 Similarity: {similarity_pct:.1f}% ({match_quality})
📅 Uploaded: {resume.get('upload_timestamp', 'Unknown')}
📝 Preview: {resume.get('text_preview', 'No preview available')}

"""
                
                result += "---\n\n💡 **Next Steps:**\n"
                result += "1. Parse a resume to see detailed info: parse_resume(resume_id)\n"
                result += "2. Download a resume: download_resume(resume_id)\n"
                result += "3. Match to a job: match_resume_to_job(resume_id, job_id)\n"
                
                return result
                
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error searching resumes: {response.status_code} - {error_detail}"
                
        except requests.exceptions.ConnectionError:
            return f"""❌ Connection Error: Could not connect to the API server at {self.base_url}

**Troubleshooting:**
- Check if the API server is running
- Verify the URL is correct (currently: {self.base_url})
- Ensure network connectivity is working"""
        except Exception as e:
            return f"❌ Error searching resumes: {str(e)}"
    
    def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        n_results: int = 5
    ) -> str:
        """
        Search for jobs using JSearch RapidAPI and automatically save them to the database.
        :param query: Job search query (e.g., "Python developer", "Data scientist")
        :param location: Optional location filter (e.g., "San Francisco", "Remote")
        :param job_type: Optional job type (e.g., "Full-time", "Part-time", "Contract")
        :param n_results: Number of results to return (default: 5, max: 10)
        :return: List of matching job opportunities with saved Job IDs.
        """
        if not query:
            return "Error: Please provide a job search query (e.g., 'Python developer')."
        
        try:
            payload = {
                "query": query,
                "n_results": min(n_results, 10)  # Cap at 10
            }
            
            if location:
                payload["location"] = location
            if job_type:
                payload["job_type"] = job_type
            
            response = requests.post(
                f"{self.base_url}/jobs/search/",
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['results_count'] == 0:
                    return f"No jobs found for '{query}'{' in ' + location if location else ''}. Try broadening your search criteria."
                
                result = f"💼 **Found {data['results_count']} job(s) for '{query}'**{' in ' + location if location else ''}:\n\n"
                result += "✅ **All jobs have been automatically saved to the database!**\n\n"
                
                for i, job in enumerate(data['results'], 1):
                    result += f"""**{i}. {job['title']}** at **{job['company']}**
📍 Location: {job['location'] or 'Not specified'}
🆔 **Job ID: #{job['job_id']}**
📊 Similarity: {job['similarity_score']:.1%}
📝 Preview: {job['description_preview'][:150]}...
🔗 Apply: {job['url'] or 'N/A'}

"""
                
                result += "\n💡 **Next Steps:**\n"
                result += "1. Use `generate_cover_letter(resume_id=1, job_id=<job_id>)` to create a cover letter\n"
                result += "2. Use `list_jobs()` to see all saved jobs\n"
                result += "3. The jobs are ready for cover letter generation!"
                return result
            else:
                return f"❌ Error searching jobs: {response.status_code}"
                
        except Exception as e:
            return f"❌ Error searching jobs: {str(e)}"
    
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
    ) -> str:
        """
        Save a job listing to the database for future reference and cover letter generation.
        :param title: Job title
        :param company: Company name
        :param description: Full job description
        :param location: Job location (optional)
        :param job_type: Type of job (optional)
        :param salary_range: Salary information (optional)
        :param requirements: Job requirements (optional)
        :param url: Job posting URL (optional)
        :return: Confirmation with saved job ID.
        """
        if not title or not company or not description:
            return "Error: Title, company, and description are required to save a job."
        
        try:
            payload = {
                "title": title,
                "company": company,
                "description": description,
                "source": "Manual"
            }
            
            if location:
                payload["location"] = location
            if job_type:
                payload["job_type"] = job_type
            if salary_range:
                payload["salary_range"] = salary_range
            if requirements:
                payload["requirements"] = requirements
            if url:
                payload["url"] = url
            
            response = requests.post(
                f"{self.base_url}/jobs/",
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                return f"""Job saved successfully!

**Job ID**: {data['id']}
**Title**: {data['title']}
**Company**: {data['company']}
**Location**: {data['location'] or 'Not specified'}
**Type**: {data['job_type'] or 'Not specified'}

You can now use Job ID #{data['id']} to generate a cover letter."""
            else:
                return f"Error saving job: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"Error saving job: {str(e)}"
    
    def list_jobs(self) -> str:
        """
        List all saved jobs in the database.
        Use this to find job IDs for generating cover letters.
        :return: List of all saved jobs.
        """
        try:
            response = requests.get(f"{self.base_url}/jobs/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['count'] == 0:
                    return """💼 No saved jobs found.

**To find and save jobs:**
1. Search for jobs: search_jobs("Python developer", "Remote")
2. Save interesting jobs: save_job(title, company, description, ...)

**Example workflow:**
```
search_jobs("Data Scientist", "San Francisco")
# Review the results, then save one:
save_job(
    title="Senior Data Scientist",
    company="Tech Corp",
    description="...",
    location="San Francisco, CA"
)
```"""
                
                result = f"💼 **Found {data['count']} saved job(s):**\n\n"
                for job in data['jobs']:
                    result += f"""**Job ID: #{job['id']}** — {job['title']} at {job['company']}
📍 Location: {job['location'] or 'Not specified'}
💼 Type: {job['job_type'] or 'Not specified'}
💰 Salary: {job['salary_range'] or 'Not specified'}
📊 Source: {job['source']}
📅 Saved: {job['created_timestamp']}

"""
                result += "\n💡 **Use Job ID** with generate_cover_letter(resume_id, job_id) to create cover letters."
                return result
            else:
                return f"❌ Error listing jobs: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return f"""❌ Connection Error: Could not connect to the API server at {self.base_url}

**Troubleshooting:**
- Check if the API server is running
- Verify the URL is correct (currently: {self.base_url})
- Ensure network connectivity between OpenWebUI container and API server"""
        except Exception as e:
            return f"❌ Error listing jobs: {str(e)}"
    
    def generate_cover_letter(
        self,
        resume_id: int,
        job_id: int,
        tone: str = "professional",
        additional_info: Optional[str] = None
    ) -> str:
        """
        Generate a custom cover letter using AI based on a resume and job posting.
        This uses Ollama running locally to create personalized cover letters.
        
        :param resume_id: ID of the uploaded resume (get from list_resumes)
        :param job_id: ID of the saved job (get from list_jobs)
        :param tone: Tone of the letter - "professional", "enthusiastic", or "formal" (default: professional)
        :param additional_info: Any additional information to include in the letter (optional)
        :return: Generated cover letter content.
        
        **Before using this function:**
        1. Use list_resumes() to find your resume_id
        2. Use list_jobs() to find the job_id
        3. Then call: generate_cover_letter(resume_id=1, job_id=1)
        """
        if not resume_id or not job_id:
            return """❌ Error: Both resume_id and job_id are required.

**How to find the required IDs:**

1. **Find Resume ID:**
   Use: list_resumes()
   This will show all uploaded resumes with their IDs.
   
2. **Find Job ID:**
   Use: list_jobs()
   This will show all saved jobs with their IDs.
   
**Example usage:**
```
# First, check what's available
list_resumes()  # Find resume_id
list_jobs()     # Find job_id

# Then generate cover letter
generate_cover_letter(resume_id=1, job_id=1, tone="professional")
```

**If you don't have any resumes or jobs:**
- Upload a resume: upload_resume("/path/to/resume.pdf")
- Search for jobs: search_jobs("Python developer", "Remote")
- Save a job: save_job(...)"""
        
        try:
            payload = {
                "resume_id": resume_id,
                "job_id": job_id,
                "tone": tone
            }
            
            if additional_info:
                payload["additional_info"] = additional_info
            
            response = requests.post(
                f"{self.base_url}/cover-letters/generate/",
                json=payload,
                timeout=90  # Longer timeout for AI generation
            )
            
            if response.status_code == 200:
                data = response.json()
                return f"""✅ **Cover Letter Generated Successfully!**

**Cover Letter ID**: #{data['id']}
**Position**: {data['job_title']} at {data['company_name']}
**Resume Used**: #{data['resume_id']}
**AI Model**: {data['model_used']}
**Generated**: {data['generated_timestamp']}

---

{data['content']}

---

💡 **Tips:**
- Save this cover letter for your records
- You can customize it further or generate a new one with a different tone
- Available tones: professional, enthusiastic, formal

📋 View all your cover letters: list_cover_letters()"""
            elif response.status_code == 404:
                error_data = response.json()
                if 'Resume not found' in error_data.get('detail', ''):
                    return f"""❌ Resume ID #{resume_id} not found.

Use list_resumes() to see available resumes and their IDs."""
                elif 'Job not found' in error_data.get('detail', ''):
                    return f"""❌ Job ID #{job_id} not found.

Use list_jobs() to see available jobs and their IDs."""
                else:
                    return f"❌ Error: {error_data.get('detail', 'Resource not found')}"
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error generating cover letter: {response.status_code} - {error_detail}"
                
        except requests.exceptions.Timeout:
            return """❌ Request timed out while generating cover letter.

**Possible causes:**
- AI model (Ollama) is processing a large resume
- Network connection is slow
- Ollama service might not be running

**Try:**
1. Wait a moment and try again
2. Check if Ollama is running: http://localhost:11434
3. Use a shorter resume or simpler job description"""
        except requests.exceptions.ConnectionError:
            return f"""❌ Connection Error: Could not connect to the API server at {self.base_url}

**Troubleshooting:**
- Check if the API server is running
- Verify Ollama is running at http://localhost:11434
- Ensure network connectivity is working"""
        except Exception as e:
            return f"❌ Error generating cover letter: {str(e)}"
    
    def list_cover_letters(self, resume_id: Optional[int] = None) -> str:
        """
        List all generated cover letters, optionally filtered by resume.
        :param resume_id: Optional resume ID to filter cover letters
        :return: List of all generated cover letters.
        """
        try:
            params = {}
            if resume_id:
                params['resume_id'] = resume_id
            
            response = requests.get(
                f"{self.base_url}/cover-letters/",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['count'] == 0:
                    return "No cover letters found. Generate one using generate_cover_letter function."
                
                result = f"**Found {data['count']} cover letter(s):**\n\n"
                for cl in data['cover_letters']:
                    result += f"""**Cover Letter #{cl['id']}**
- For: {cl['job_title']} at {cl['company_name']}
- Using Resume: #{cl['resume_id']}
- Model: {cl['model_used']}
- Generated: {cl['generated_timestamp']}
- Preview: {cl['content'][:100]}...

"""
                return result
            else:
                return f"Error listing cover letters: {response.status_code}"
                
        except Exception as e:
            return f"Error listing cover letters: {str(e)}"
    
    def get_cover_letter(self, cover_letter_id: int) -> str:
        """
        Retrieve the full content of a specific cover letter by ID.
        :param cover_letter_id: ID of the cover letter to retrieve
        :return: Full cover letter content.
        """
        if not cover_letter_id:
            return "Error: Please provide a cover letter ID."
        
        try:
            response = requests.get(
                f"{self.base_url}/cover-letters/{cover_letter_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return f"""**Cover Letter #{data['id']}**
**Position**: {data['job_title']} at {data['company_name']}
**Resume Used**: #{data['resume_id']}
**Generated**: {data['generated_timestamp']}

---

{data['content']}"""
            elif response.status_code == 404:
                return f"Cover letter #{cover_letter_id} not found."
            else:
                return f"Error retrieving cover letter: {response.status_code}"
                
        except Exception as e:
            return f"Error retrieving cover letter: {str(e)}"
    
    def parse_resume(self, resume_id: int, job_context: Optional[str] = None) -> str:
        """
        Parse a resume to extract structured data like name, email, skills, experience, projects, etc.
        This uses AI (Ollama) when available, with regex fallback for basic extraction.
        
        :param resume_id: ID of the resume to parse (get from list_resumes)
        :param job_context: Optional job description to tailor the parsing
        :return: Structured resume data including personal info, skills, experience, education, and projects.
        
        **Before using this function:**
        1. Use list_resumes() to find your resume_id
        2. Then call: parse_resume(resume_id=1)
        3. Optionally provide job context: parse_resume(resume_id=1, job_context="Python developer role...")
        """
        if not resume_id:
            return """❌ Error: resume_id is required.

**How to find Resume ID:**
1. Use: list_resumes()
2. Find the Resume ID from the list
3. Then: parse_resume(resume_id=1)

**Example:**
```
# First, see available resumes
list_resumes()

# Then parse one
parse_resume(resume_id=1)
```"""
        
        try:
            payload = {
                "resume_id": resume_id
            }
            
            if job_context:
                payload["job_context"] = job_context
            
            response = requests.post(
                f"{self.base_url}/resumes/{resume_id}/parse",
                json=payload,
                timeout=60  # Longer timeout for AI parsing
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""✅ **Resume Parsed Successfully!**

**Parsed Data ID**: #{data['id']}
**Resume ID**: #{data['resume_id']}
**Parser Version**: {data['parser_version']}
**Parsed**: {data['parsed_timestamp']}

---

📋 **PERSONAL INFORMATION**
"""
                if data.get('first_name') or data.get('last_name'):
                    result += f"**Name**: {data.get('first_name', '')} {data.get('last_name', '')}\n"
                if data.get('email'):
                    result += f"**Email**: {data['email']}\n"
                if data.get('phone'):
                    result += f"**Phone**: {data['phone']}\n"
                if data.get('location'):
                    result += f"**Location**: {data['location']}\n"
                
                if data.get('linkedin_url') or data.get('github_url') or data.get('portfolio_url'):
                    result += f"\n🔗 **SOCIAL PROFILES**\n"
                    if data.get('linkedin_url'):
                        result += f"**LinkedIn**: {data['linkedin_url']}\n"
                    if data.get('github_url'):
                        result += f"**GitHub**: {data['github_url']}\n"
                    if data.get('portfolio_url'):
                        result += f"**Portfolio**: {data['portfolio_url']}\n"
                
                if data.get('summary'):
                    result += f"\n📝 **PROFESSIONAL SUMMARY**\n{data['summary']}\n"
                
                if data.get('years_of_experience'):
                    result += f"\n⏱️ **Total Experience**: {data['years_of_experience']} years\n"
                
                if data.get('technical_skills'):
                    result += f"\n🛠️ **TECHNICAL SKILLS** ({len(data['technical_skills'])})\n"
                    result += ", ".join(data['technical_skills']) + "\n"
                
                if data.get('soft_skills'):
                    result += f"\n💡 **SOFT SKILLS** ({len(data['soft_skills'])})\n"
                    result += ", ".join(data['soft_skills']) + "\n"
                
                if data.get('work_experience'):
                    result += f"\n💼 **WORK EXPERIENCE** ({len(data['work_experience'])} positions)\n"
                    for i, exp in enumerate(data['work_experience'], 1):
                        result += f"\n**{i}. {exp.get('title', 'N/A')}** at **{exp.get('company', 'N/A')}**\n"
                        if exp.get('duration'):
                            result += f"   📅 {exp['duration']}\n"
                        if exp.get('location'):
                            result += f"   📍 {exp['location']}\n"
                        if exp.get('description'):
                            result += f"   📝 {exp['description'][:100]}...\n"
                        if exp.get('achievements'):
                            result += f"   🏆 Achievements: {len(exp['achievements'])}\n"
                
                if data.get('education'):
                    result += f"\n🎓 **EDUCATION** ({len(data['education'])} entries)\n"
                    for i, edu in enumerate(data['education'], 1):
                        result += f"\n**{i}. {edu.get('degree', 'N/A')}**"
                        if edu.get('field'):
                            result += f" in {edu['field']}"
                        result += f"\n   🏫 {edu.get('school', 'N/A')}\n"
                        if edu.get('year'):
                            result += f"   📅 {edu['year']}\n"
                        if edu.get('gpa'):
                            result += f"   📊 GPA: {edu['gpa']}\n"
                
                if data.get('projects'):
                    result += f"\n🚀 **PROJECTS** ({len(data['projects'])} projects)\n"
                    for i, proj in enumerate(data['projects'], 1):
                        result += f"\n**{i}. {proj.get('name', 'N/A')}**\n"
                        if proj.get('description'):
                            result += f"   📝 {proj['description'][:100]}...\n"
                        if proj.get('technologies'):
                            result += f"   🛠️ Tech: {', '.join(proj['technologies'])}\n"
                        if proj.get('url'):
                            result += f"   🔗 {proj['url']}\n"
                
                if data.get('certifications'):
                    result += f"\n📜 **CERTIFICATIONS** ({len(data['certifications'])})\n"
                    for cert in data['certifications']:
                        result += f"- {cert}\n"
                
                result += "\n---\n\n💡 **Next Steps:**\n"
                result += "1. Use get_parsed_resume(resume_id) to view parsed data anytime\n"
                result += "2. Use match_resume_to_job(resume_id, job_id) to see how well this resume matches a job\n"
                result += "3. Generate tailored cover letters with this structured data!\n"
                
                return result
                
            elif response.status_code == 404:
                return f"""❌ Resume ID #{resume_id} not found.

Use list_resumes() to see available resumes and their IDs."""
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error parsing resume: {response.status_code} - {error_detail}"
                
        except requests.exceptions.Timeout:
            return """❌ Request timed out while parsing resume.

**Possible causes:**
- AI model (Ollama) is processing the resume
- Network connection is slow
- Resume file is very large

**Try:**
1. Wait a moment and try again
2. Check if Ollama is running: http://localhost:11434
3. The system will fall back to regex parsing if AI is unavailable"""
        except Exception as e:
            return f"❌ Error parsing resume: {str(e)}"
    
    def get_parsed_resume(self, resume_id: int) -> str:
        """
        Get previously parsed resume data.
        Returns structured information that was extracted from the resume.
        
        :param resume_id: ID of the resume (get from list_resumes)
        :return: Structured resume data if available.
        """
        if not resume_id:
            return """❌ Error: resume_id is required.

Use list_resumes() to find your resume ID, then:
get_parsed_resume(resume_id=1)"""
        
        try:
            response = requests.get(
                f"{self.base_url}/resumes/{resume_id}/parsed-data",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""📋 **PARSED RESUME DATA**

**Resume ID**: #{data['resume_id']}
**Last Parsed**: {data['parsed_timestamp']}

---

📋 **PERSONAL INFORMATION**
"""
                if data.get('first_name') or data.get('last_name'):
                    result += f"**Name**: {data.get('first_name', '')} {data.get('last_name', '')}\n"
                if data.get('email'):
                    result += f"**Email**: {data['email']}\n"
                if data.get('phone'):
                    result += f"**Phone**: {data['phone']}\n"
                if data.get('location'):
                    result += f"**Location**: {data['location']}\n"
                
                if data.get('technical_skills'):
                    result += f"\n🛠️ **TECHNICAL SKILLS** ({len(data['technical_skills'])})\n"
                    result += ", ".join(data['technical_skills']) + "\n"
                
                if data.get('work_experience'):
                    result += f"\n💼 **WORK EXPERIENCE** ({len(data['work_experience'])} positions)\n"
                    for exp in data['work_experience']:
                        result += f"- {exp.get('title')} at {exp.get('company')}\n"
                
                if data.get('projects'):
                    result += f"\n🚀 **PROJECTS** ({len(data['projects'])})\n"
                    for proj in data['projects']:
                        result += f"- {proj.get('name')}\n"
                
                return result
                
            elif response.status_code == 404:
                return f"""❌ Resume #{resume_id} has not been parsed yet.

**To parse this resume:**
parse_resume(resume_id={resume_id})

This will extract structured data like name, email, skills, experience, and projects."""
            else:
                return f"❌ Error retrieving parsed data: {response.status_code}"
                
        except Exception as e:
            return f"❌ Error retrieving parsed data: {str(e)}"
    
    def match_resume_to_job(self, resume_id: int, job_id: int) -> str:
        """
        Analyze how well a resume matches a specific job posting.
        Returns matching skills, relevance score, and relevant experience/projects.
        
        :param resume_id: ID of the resume (must be parsed first)
        :param job_id: ID of the job posting
        :return: Match analysis with relevance score (0-100) and matching details.
        
        **Before using this function:**
        1. Parse the resume: parse_resume(resume_id=1)
        2. Find a job: search_jobs("Python developer") or list_jobs()
        3. Then: match_resume_to_job(resume_id=1, job_id=5)
        """
        if not resume_id or not job_id:
            return """❌ Error: Both resume_id and job_id are required.

**How to use this function:**

1. **Parse your resume first:**
   parse_resume(resume_id=1)
   
2. **Find a job:**
   search_jobs("Python developer")
   # or
   list_jobs()
   
3. **Match them:**
   match_resume_to_job(resume_id=1, job_id=5)

This will show:
- Matching skills between resume and job
- Relevance score (0-100)
- Most relevant work experiences
- Most relevant projects"""
        
        try:
            response = requests.post(
                f"{self.base_url}/resumes/{resume_id}/match-job/{job_id}",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""✅ **RESUME-JOB MATCH ANALYSIS**

📊 **RELEVANCE SCORE: {data['relevance_score']:.1f}%**

"""
                
                if data['relevance_score'] >= 80:
                    result += "🎯 **EXCELLENT MATCH!** This resume is highly relevant to this job.\n\n"
                elif data['relevance_score'] >= 60:
                    result += "👍 **GOOD MATCH!** This resume has solid relevance to this job.\n\n"
                elif data['relevance_score'] >= 40:
                    result += "⚠️ **MODERATE MATCH** - Some relevant skills, but gaps exist.\n\n"
                else:
                    result += "❌ **WEAK MATCH** - Limited overlap with job requirements.\n\n"
                
                result += f"**Skills Overview:**\n"
                result += f"- Total resume skills: {data['total_resume_skills']}\n"
                result += f"- Matching skills: {data['matching_count']}\n"
                result += f"- Match rate: {(data['matching_count'] / max(1, data['total_resume_skills']) * 100):.1f}%\n\n"
                
                if data.get('matching_skills'):
                    result += f"✅ **MATCHING SKILLS** ({len(data['matching_skills'])})\n"
                    result += ", ".join(data['matching_skills']) + "\n\n"
                
                if data.get('relevant_experience'):
                    result += f"💼 **RELEVANT WORK EXPERIENCE** ({len(data['relevant_experience'])} positions)\n\n"
                    for i, exp in enumerate(data['relevant_experience'][:3], 1):  # Show top 3
                        result += f"**{i}. {exp.get('title')}** at **{exp.get('company')}**\n"
                        if exp.get('duration'):
                            result += f"   📅 {exp['duration']}\n"
                        if exp.get('relevance_score'):
                            result += f"   📊 Relevance: {exp['relevance_score']:.1f}%\n"
                        result += "\n"
                
                if data.get('relevant_projects'):
                    result += f"🚀 **RELEVANT PROJECTS** ({len(data['relevant_projects'])} projects)\n\n"
                    for i, proj in enumerate(data['relevant_projects'][:3], 1):  # Show top 3
                        result += f"**{i}. {proj.get('name')}**\n"
                        if proj.get('technologies'):
                            result += f"   🛠️ Tech: {', '.join(proj['technologies'][:5])}\n"
                        if proj.get('relevance_score'):
                            result += f"   📊 Relevance: {proj['relevance_score']:.1f}%\n"
                        result += "\n"
                
                result += "---\n\n💡 **Next Steps:**\n"
                if data['relevance_score'] >= 60:
                    result += "1. This is a good match! Generate a cover letter:\n"
                    result += f"   generate_cover_letter(resume_id={resume_id}, job_id={job_id})\n"
                    result += "2. Highlight the matching skills in your application\n"
                    result += "3. Emphasize the relevant experience and projects\n"
                else:
                    result += "1. Consider adding more relevant skills to your resume\n"
                    result += "2. Highlight transferable experience\n"
                    result += "3. Or search for jobs that better match your skillset\n"
                
                return result
                
            elif response.status_code == 404:
                error_detail = response.json().get('detail', '')
                if 'not been parsed' in error_detail:
                    return f"""❌ Resume #{resume_id} has not been parsed yet.

**First, parse the resume:**
parse_resume(resume_id={resume_id})

**Then try matching again:**
match_resume_to_job(resume_id={resume_id}, job_id={job_id})"""
                else:
                    return f"❌ Error: {error_detail}"
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error matching resume to job: {response.status_code} - {error_detail}"
                
        except Exception as e:
            return f"❌ Error matching resume to job: {str(e)}"
    
    
    # RAG-Enhanced Functions
    
    def generate_cover_letter_rag(
        self,
        resume_id: int,
        job_id: int,
        tone: str = "professional",
        additional_info: str = ""
    ) -> str:
        """
        Generate a cover letter using RAG (Retrieval-Augmented Generation) for higher quality.
        This method retrieves only relevant resume sections and uses focused context for better results.
        
        :param resume_id: ID of the resume to use
        :param job_id: ID of the job to apply for
        :param tone: Tone of the cover letter (professional, enthusiastic, formal, creative)
        :param additional_info: Additional information to include
        :return: Generated cover letter with quality metrics
        """
        try:
            response = requests.post(
                f"{self.base_url}/cover-letters/generate-rag/{resume_id}/{job_id}",
                params={
                    "tone": tone,
                    "additional_info": additional_info
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""✨ **RAG-ENHANCED COVER LETTER GENERATED**

📊 **Quality Metrics:**
- Relevance Score: {data['relevance_score']:.1%}
- Matching Skills: {len(data['matching_skills'])}
- Relevant Sections Used: {data['relevant_sections_used']}
- Generation Method: {data['rag_method']}

✅ **Matching Skills:**
{', '.join(data['matching_skills'])}

---

📝 **COVER LETTER:**

{data['content']}

---

💡 **What makes this RAG-enhanced?**
- Only relevant experience and projects were used (not entire resume)
- Skills were matched to job requirements before generation
- Context was focused for more targeted, higher-quality output
- AI generated content specifically addressing job needs

🎯 **Next Steps:**
1. Review and personalize the letter
2. Save it for this application
3. Consider this approach for other applications too!
"""
                return result
                
            elif response.status_code == 404:
                error_detail = response.json().get('detail', '')
                if 'not parsed' in error_detail.lower():
                    return f"""❌ Resume #{resume_id} needs to be parsed first.

**Step 1: Parse the resume**
parse_resume(resume_id={resume_id})

**Step 2: Generate RAG cover letter**
generate_cover_letter_rag(resume_id={resume_id}, job_id={job_id})"""
                else:
                    return f"❌ Error: {error_detail}"
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error generating RAG cover letter: {response.status_code} - {error_detail}"
                
        except Exception as e:
            return f"❌ Error generating RAG cover letter: {str(e)}"
    
    
    def find_best_candidates(
        self,
        job_description: str,
        top_k: int = 5
    ) -> str:
        """
        Find the best candidates across all resumes for a job description using RAG.
        This is a recruiting/hiring tool that searches all resumes and generates analysis.
        
        :param job_description: The job description to match against
        :param top_k: Number of top candidates to return (default: 5)
        :return: List of best candidates with AI-generated analysis
        """
        try:
            response = requests.post(
                f"{self.base_url}/recruiting/find-candidates",
                params={
                    "job_description": job_description,
                    "top_k": top_k
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""🎯 **BEST CANDIDATES FOUND**

📋 **Job:** {data['job_title']}
👥 **Total Candidates:** {data['total_candidates']}
🔍 **Search Method:** {data['rag_method']}

---

📊 **TOP CANDIDATES:**

"""
                for i, candidate in enumerate(data['candidates'], 1):
                    result += f"""**{i}. {candidate['filename']}**
   🆔 ID: {candidate['vector_db_id']}
   📈 Match Score: {candidate['similarity_score']:.1%}
   📄 Preview: {candidate['resume_preview'][:150]}...

"""
                
                result += f"""---

🤖 **AI ANALYSIS:**

{data['analysis']}

---

💡 **Next Steps:**
1. Review top candidates in detail
2. Use match_resume_to_job() to see skill alignment
3. Generate personalized outreach messages
4. Schedule interviews with best matches
"""
                return result
                
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error finding candidates: {response.status_code} - {error_detail}"
                
        except Exception as e:
            return f"❌ Error finding candidates: {str(e)}"
    
    
    def recommend_jobs(
        self,
        resume_id: int,
        top_k: int = 5
    ) -> str:
        """
        Get personalized job recommendations for a candidate using RAG.
        Finds best job matches and generates application tips and recommendations.
        
        :param resume_id: ID of the resume to get recommendations for
        :param top_k: Number of job recommendations to return (default: 5)
        :return: Personalized job recommendations with application tips
        """
        try:
            response = requests.post(
                f"{self.base_url}/jobs/recommend/{resume_id}",
                params={"top_k": top_k},
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""🎯 **PERSONALIZED JOB RECOMMENDATIONS**

👤 **Candidate:** {data['candidate_name']}
💼 **Total Matches:** {data['total_jobs']}
🔍 **Recommendation Method:** {data['rag_method']}

---

📊 **TOP JOB MATCHES:**

"""
                for i, job in enumerate(data['jobs'], 1):
                    result += f"""**{i}. {job['title']}** at **{job['company']}**
   🆔 Job ID: {job['vector_db_id']}
   📈 Match Score: {job['similarity_score']:.1%}
   ✅ Matching Skills ({job['skill_match_count']}): {', '.join(job['matching_skills'][:5])}
   📄 Description: {job['description_preview'][:120]}...

"""
                
                result += f"""---

🤖 **AI RECOMMENDATIONS & TIPS:**

{data['recommendations']}

---

💡 **Next Steps:**
1. Review job details and requirements
2. Generate tailored cover letters for top matches:
   generate_cover_letter_rag(resume_id={resume_id}, job_id=<job_id>)
3. Highlight matching skills in applications
4. Research companies and prepare for interviews
"""
                return result
                
            elif response.status_code == 404:
                error_detail = response.json().get('detail', '')
                return f"""❌ Error: {error_detail}

**Make sure:**
1. Resume #{resume_id} exists: list_resumes()
2. Resume has been parsed: parse_resume(resume_id={resume_id})
3. Jobs are available: list_jobs()
"""
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error getting job recommendations: {response.status_code} - {error_detail}"
                
        except Exception as e:
            return f"❌ Error getting job recommendations: {str(e)}"
    
    
    def comprehensive_match_analysis(
        self,
        resume_id: int,
        job_id: int
    ) -> str:
        """
        Get comprehensive match analysis between a resume and job using RAG.
        Combines structural matching with AI-generated insights for deep analysis.
        
        :param resume_id: ID of the resume to analyze
        :param job_id: ID of the job to analyze against
        :return: Comprehensive match analysis with AI insights
        """
        try:
            response = requests.post(
                f"{self.base_url}/resumes/{resume_id}/comprehensive-match/{job_id}",
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                
                result = f"""🔍 **COMPREHENSIVE MATCH ANALYSIS**

📊 **Match Metrics:**
- Overall Relevance Score: {data['relevance_score']:.1%}
- Matching Skills: {len(data['matching_skills'])}
- Relevant Experience: {data['relevant_experience_count']} positions
- Relevant Projects: {data['relevant_projects_count']} projects
- Analysis Method: {data['rag_method']}

✅ **Matching Skills:**
{', '.join(data['matching_skills'])}

---

🤖 **AI ANALYSIS:**

{data['analysis']}

---

💡 **Recommendations:**
"""
                if data['relevance_score'] >= 0.7:
                    result += """✅ **STRONG FIT** - Highly recommended to apply
1. Generate a tailored cover letter emphasizing matching skills
2. Highlight relevant experience and projects in application
3. Prepare interview examples from matching work experience
4. Apply promptly - you're a strong candidate!

**Next Step:**
generate_cover_letter_rag(resume_id={}, job_id={})
""".format(resume_id, job_id)
                elif data['relevance_score'] >= 0.5:
                    result += """⚠️ **MODERATE FIT** - Consider with preparation
1. Focus cover letter on transferable skills
2. Address potential gaps proactively
3. Emphasize willingness to learn
4. Research company culture fit

**Next Step:**
generate_cover_letter_rag(resume_id={}, job_id={}, additional_info="emphasize transferable skills")
""".format(resume_id, job_id)
                else:
                    result += """❌ **WEAK FIT** - May want to reconsider
1. Skill gap might be too large
2. Consider gaining more relevant experience
3. Look for roles better aligned with your background
4. Or focus on transferable skills if you're committed

**Alternative:**
recommend_jobs(resume_id={})  # Find better matches
""".format(resume_id)
                
                return result
                
            elif response.status_code == 404:
                error_detail = response.json().get('detail', '')
                if 'not parsed' in error_detail.lower():
                    return f"""❌ Resume #{resume_id} needs to be parsed first.

**Parse the resume:**
parse_resume(resume_id={resume_id})

**Then analyze:**
comprehensive_match_analysis(resume_id={resume_id}, job_id={job_id})"""
                else:
                    return f"❌ Error: {error_detail}"
            else:
                error_detail = response.json().get('detail', response.text) if response.content else 'Unknown error'
                return f"❌ Error in comprehensive analysis: {response.status_code} - {error_detail}"
                
        except Exception as e:
            return f"❌ Error in comprehensive analysis: {str(e)}"

