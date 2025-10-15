from typing import Optional
import os
import requests
import json
from config import get_settings

settings = get_settings()


class CoverLetterGenerator:
    """Service for generating custom cover letters using Ollama"""
    
    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.ollama_model
        self.ollama_base_url = settings.ollama_base_url
        self.api_endpoint = f"{self.ollama_base_url}/api/generate"
    
    def generate_cover_letter(
        self,
        resume_text: str,
        job_title: str,
        company_name: str,
        job_description: str,
        job_requirements: Optional[str] = None,
        tone: str = "professional",
        additional_info: Optional[str] = None
    ) -> str:
        """
        Generate a custom cover letter based on resume and job details using Ollama.
        
        Args:
            resume_text: Full text of the resume
            job_title: Title of the job position
            company_name: Name of the company
            job_description: Full job description
            job_requirements: Job requirements (optional)
            tone: Tone of the letter (professional, enthusiastic, formal)
            additional_info: Any additional information to include
        
        Returns:
            Generated cover letter text
        """
        
        # Build the prompt for the LLM
        prompt = self._build_prompt(
            resume_text=resume_text,
            job_title=job_title,
            company_name=company_name,
            job_description=job_description,
            job_requirements=job_requirements,
            tone=tone,
            additional_info=additional_info
        )
        
        try:
            # Try to generate with Ollama
            cover_letter = self._generate_with_ollama(prompt)
            return cover_letter
            
        except Exception as e:
            print(f"Error generating with Ollama: {e}")
            print("Falling back to template generation...")
            # Fall back to template if Ollama fails
            return self._generate_template_cover_letter(
                job_title=job_title,
                company_name=company_name,
                tone=tone
            )
    
    def _build_prompt(
        self,
        resume_text: str,
        job_title: str,
        company_name: str,
        job_description: str,
        job_requirements: Optional[str],
        tone: str,
        additional_info: Optional[str]
    ) -> str:
        """Build the prompt for LLM"""
        
        # Limit resume text to avoid token limits
        resume_preview = resume_text[:3000] if len(resume_text) > 3000 else resume_text
        
        # Limit job description
        job_desc_preview = job_description[:2000] if len(job_description) > 2000 else job_description
        
        prompt = f"""You are a professional career coach helping to write a compelling cover letter.

RESUME:
{resume_preview}

JOB DETAILS:
Position: {job_title}
Company: {company_name}
Description: {job_desc_preview}
"""
        
        if job_requirements:
            prompt += f"\nRequirements: {job_requirements[:500]}"
        
        prompt += f"\n\nTONE: {tone}"
        
        if additional_info:
            prompt += f"\n\nADDITIONAL INFORMATION: {additional_info}"
        
        prompt += """

INSTRUCTIONS:
Write a professional cover letter that:
1. Highlights relevant experience from the resume that matches the job requirements
2. Addresses specific requirements mentioned in the job description
3. Shows genuine enthusiasm for the role and company
4. Is concise (3-4 paragraphs, around 300-400 words)
5. Uses the specified tone
6. Includes proper salutation and closing
7. Does NOT include placeholder fields like [Your Name] or [Your Address]
8. Focuses on achievements and skills that align with the job

Write the complete cover letter now:"""
        
        return prompt
    
    def _generate_with_ollama(self, prompt: str) -> str:
        """
        Generate cover letter using local Ollama instance.
        
        Args:
            prompt: The prompt to send to Ollama
        
        Returns:
            Generated cover letter text
        
        Raises:
            Exception: If Ollama API call fails
        """
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 1000
            }
        }
        
        try:
            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=120  # 2 minute timeout for generation
            )
            response.raise_for_status()
            
            result = response.json()
            cover_letter = result.get("response", "").strip()
            
            if not cover_letter:
                raise Exception("Empty response from Ollama")
            
            return cover_letter
            
        except requests.exceptions.ConnectionError:
            raise Exception(
                f"Cannot connect to Ollama at {self.ollama_base_url}. "
                "Make sure Ollama is running with: ollama serve"
            )
        except requests.exceptions.Timeout:
            raise Exception("Ollama request timed out. The model might be too large or slow.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama API error: {str(e)}")
    
    def _generate_template_cover_letter(
        self,
        job_title: str,
        company_name: str,
        tone: str
    ) -> str:
        """
        Generate a template cover letter.
        This is a fallback method when Ollama is unavailable.
        """
        
        if tone == "enthusiastic":
            opening = f"I am thrilled to apply for the {job_title} position at {company_name}!"
        elif tone == "formal":
            opening = f"I am writing to formally express my interest in the {job_title} position at {company_name}."
        else:
            opening = f"I am writing to apply for the {job_title} position at {company_name}."
        
        cover_letter = f"""Dear Hiring Manager,

{opening}

With my extensive background in software development and proven track record of delivering high-quality solutions, I am confident that I would be a valuable addition to your team. My experience aligns well with the requirements outlined in your job posting, and I am excited about the opportunity to contribute to {company_name}'s continued success.

Throughout my career, I have developed strong technical skills and a deep understanding of software engineering best practices. I am particularly drawn to this role because it offers the opportunity to work on challenging projects and collaborate with talented professionals. I believe my skills and experience make me an excellent fit for this position.

I would welcome the opportunity to discuss how my background, skills, and enthusiasm can contribute to your team. Thank you for considering my application. I look forward to the possibility of speaking with you soon.

Sincerely,
[Candidate Name]

---
NOTE: This is a template cover letter generated because Ollama was unavailable. 
For AI-generated personalized cover letters, ensure Ollama is running at {self.ollama_base_url}
"""
        
        return cover_letter
    
    def check_ollama_status(self) -> dict:
        """
        Check if Ollama is running and which models are available.
        
        Returns:
            Dictionary with status information
        """
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            response.raise_for_status()
            
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            
            return {
                "status": "online",
                "available_models": model_names,
                "current_model": self.model_name,
                "model_available": any(self.model_name in name for name in model_names)
            }
            
        except Exception as e:
            return {
                "status": "offline",
                "error": str(e),
                "available_models": [],
                "current_model": self.model_name,
                "model_available": False
            }
