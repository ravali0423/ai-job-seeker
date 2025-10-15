"""
title: AI Job Seeker Assistant
author: AI Job Seeker Team
author_url: https://github.com/ai-job-seeker
funding_url: https://github.com/ai-job-seeker
version: 1.0.0
description: Complete job application assistant - upload resumes, search jobs, and generate custom cover letters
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
