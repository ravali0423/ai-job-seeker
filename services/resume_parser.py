"""
Resume Parser Service using AI (Ollama)
Extracts structured data from resume text
"""

import re
import json
from typing import Dict, List, Optional, Any
import requests
from config import get_settings

settings = get_settings()


class ResumeParserService:
    """Service to parse resume text into structured data using AI"""
    
    def __init__(self):
        self.ollama_base_url = settings.ollama_base_url
    
    def parse_resume(self, resume_text: str, job_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse resume text into structured data
        
        Args:
            resume_text: The full text of the resume
            job_context: Optional job description to tailor extraction
        
        Returns:
            Dictionary with structured resume data
        """
        
        # Try AI parsing first, fallback to regex if Ollama unavailable
        try:
            if self._check_ollama_available():
                return self._parse_with_ai(resume_text, job_context)
        except Exception as e:
            print(f"AI parsing failed: {e}")
        
        # Fallback to regex-based parsing
        return self._parse_with_regex(resume_text)
    
    def _check_ollama_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _parse_with_ai(self, resume_text: str, job_context: Optional[str] = None) -> Dict[str, Any]:
        """Parse resume using Ollama AI"""
        
        prompt = self._build_parsing_prompt(resume_text, job_context)
        
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": "llama2",
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                parsed_data = json.loads(result.get('response', '{}'))
                return self._validate_and_clean_data(parsed_data)
        except Exception as e:
            print(f"Ollama parsing error: {e}")
        
        # Fallback to regex
        return self._parse_with_regex(resume_text)
    
    def _build_parsing_prompt(self, resume_text: str, job_context: Optional[str] = None) -> str:
        """Build prompt for AI parsing"""
        
        base_prompt = f"""You are a resume parsing expert. Extract structured information from the following resume.
Return ONLY valid JSON with the following structure (no additional text):

{{
  "first_name": "string or null",
  "last_name": "string or null",
  "email": "string or null",
  "phone": "string or null",
  "location": "string or null",
  "linkedin_url": "string or null",
  "github_url": "string or null",
  "portfolio_url": "string or null",
  "summary": "string or null",
  "technical_skills": ["skill1", "skill2"],
  "soft_skills": ["skill1", "skill2"],
  "work_experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "duration": "Jan 2020 - Present",
      "location": "City, State",
      "description": "What they did",
      "achievements": ["achievement 1", "achievement 2"]
    }}
  ],
  "education": [
    {{
      "degree": "Bachelor of Science",
      "field": "Computer Science",
      "school": "University Name",
      "year": "2020",
      "gpa": "3.8",
      "location": "City, State"
    }}
  ],
  "projects": [
    {{
      "name": "Project Name",
      "description": "What it does",
      "technologies": ["Python", "React"],
      "url": "github.com/..."
    }}
  ],
  "certifications": ["cert1", "cert2"],
  "years_of_experience": 5.5
}}

Resume Text:
{resume_text}
"""
        
        if job_context:
            base_prompt += f"\n\nJob Context (highlight relevant skills and experience):\n{job_context}"
        
        return base_prompt
    
    def _parse_with_regex(self, resume_text: str) -> Dict[str, Any]:
        """Fallback regex-based parsing"""
        
        data = {
            "first_name": None,
            "last_name": None,
            "email": None,
            "phone": None,
            "location": None,
            "linkedin_url": None,
            "github_url": None,
            "portfolio_url": None,
            "summary": None,
            "technical_skills": [],
            "soft_skills": [],
            "work_experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "years_of_experience": None
        }
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, resume_text)
        if email_match:
            data["email"] = email_match.group()
        
        # Extract phone
        phone_pattern = r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b'
        phone_match = re.search(phone_pattern, resume_text)
        if phone_match:
            data["phone"] = phone_match.group()
        
        # Extract LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin_match = re.search(linkedin_pattern, resume_text, re.IGNORECASE)
        if linkedin_match:
            data["linkedin_url"] = "https://" + linkedin_match.group()
        
        # Extract GitHub
        github_pattern = r'github\.com/[\w-]+'
        github_match = re.search(github_pattern, resume_text, re.IGNORECASE)
        if github_match:
            data["github_url"] = "https://" + github_match.group()
        
        # Extract name (first line often contains name)
        lines = [line.strip() for line in resume_text.split('\n') if line.strip()]
        if lines:
            first_line = lines[0]
            # Simple heuristic: if first line has 2-3 words and no special chars, it's likely a name
            if len(first_line.split()) in [2, 3] and first_line.replace(' ', '').isalpha():
                name_parts = first_line.split()
                data["first_name"] = name_parts[0]
                data["last_name"] = name_parts[-1]
        
        # Extract common technical skills
        common_skills = [
            'Python', 'JavaScript', 'Java', 'C++', 'C#', 'Ruby', 'Go', 'Rust',
            'React', 'Angular', 'Vue', 'Node.js', 'Django', 'Flask', 'FastAPI',
            'SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Redis',
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP',
            'Git', 'Linux', 'REST', 'GraphQL', 'API',
            'Machine Learning', 'AI', 'TensorFlow', 'PyTorch',
            'Pandas', 'NumPy', 'Scikit-learn'
        ]
        
        for skill in common_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', resume_text, re.IGNORECASE):
                data["technical_skills"].append(skill)
        
        return data
    
    def _validate_and_clean_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean parsed data"""
        
        # Ensure all required fields exist
        default_data = {
            "first_name": None,
            "last_name": None,
            "email": None,
            "phone": None,
            "location": None,
            "linkedin_url": None,
            "github_url": None,
            "portfolio_url": None,
            "summary": None,
            "technical_skills": [],
            "soft_skills": [],
            "work_experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "years_of_experience": None
        }
        
        # Merge with defaults
        for key in default_data:
            if key not in data:
                data[key] = default_data[key]
        
        # Clean arrays
        for key in ['technical_skills', 'soft_skills', 'work_experience', 'education', 'projects', 'certifications']:
            if not isinstance(data[key], list):
                data[key] = []
        
        # Convert years_of_experience to float
        if data.get('years_of_experience'):
            try:
                data['years_of_experience'] = float(data['years_of_experience'])
            except:
                data['years_of_experience'] = None
        
        return data
    
    def match_skills_to_job(self, parsed_data: Dict[str, Any], job_description: str) -> Dict[str, Any]:
        """
        Match resume skills to job requirements
        
        Returns:
            Dictionary with matching skills and relevance score
        """
        
        job_lower = job_description.lower()
        resume_skills = parsed_data.get('technical_skills', []) + parsed_data.get('soft_skills', [])
        
        matching_skills = []
        missing_skills = []
        
        for skill in resume_skills:
            if skill.lower() in job_lower:
                matching_skills.append(skill)
        
        # Calculate relevance score (0-100)
        if resume_skills:
            relevance_score = (len(matching_skills) / len(resume_skills)) * 100
        else:
            relevance_score = 0
        
        return {
            "matching_skills": matching_skills,
            "total_resume_skills": len(resume_skills),
            "matching_count": len(matching_skills),
            "relevance_score": round(relevance_score, 2)
        }
    
    def extract_relevant_experience(
        self, 
        parsed_data: Dict[str, Any], 
        job_description: str
    ) -> List[Dict[str, Any]]:
        """
        Extract work experiences most relevant to the job
        
        Returns:
            List of relevant work experiences with relevance scores
        """
        
        work_experiences = parsed_data.get('work_experience', [])
        if not work_experiences:
            return []
        
        job_lower = job_description.lower()
        relevant_experiences = []
        
        for exp in work_experiences:
            exp_text = f"{exp.get('title', '')} {exp.get('description', '')}".lower()
            
            # Simple keyword matching
            matches = sum(1 for word in job_lower.split() if len(word) > 3 and word in exp_text)
            relevance = min(100, (matches / max(1, len(job_lower.split()))) * 200)
            
            if relevance > 20:  # Only include if somewhat relevant
                relevant_experiences.append({
                    **exp,
                    "relevance_score": round(relevance, 2)
                })
        
        # Sort by relevance
        relevant_experiences.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return relevant_experiences
    
    def extract_relevant_projects(
        self,
        parsed_data: Dict[str, Any],
        job_description: str
    ) -> List[Dict[str, Any]]:
        """
        Extract projects most relevant to the job
        
        Returns:
            List of relevant projects with relevance scores
        """
        
        projects = parsed_data.get('projects', [])
        if not projects:
            return []
        
        job_lower = job_description.lower()
        relevant_projects = []
        
        for project in projects:
            project_text = f"{project.get('name', '')} {project.get('description', '')} {' '.join(project.get('technologies', []))}".lower()
            
            # Check technology matches
            tech_matches = sum(1 for tech in project.get('technologies', []) if tech.lower() in job_lower)
            
            # Check description matches
            desc_matches = sum(1 for word in job_lower.split() if len(word) > 3 and word in project_text)
            
            relevance = min(100, (tech_matches * 15 + desc_matches * 5))
            
            if relevance > 20:
                relevant_projects.append({
                    **project,
                    "relevance_score": round(relevance, 2)
                })
        
        # Sort by relevance
        relevant_projects.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return relevant_projects
