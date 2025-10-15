import requests
from typing import List, Dict, Optional
from datetime import datetime
import uuid
from config import get_settings

settings = get_settings()


class JobSearchService:
    """Service for searching jobs using JSearch RapidAPI"""
    
    def __init__(self):
        self.api_url = settings.jsearch_api_url
        self.api_key = settings.jsearch_api_key
        self.api_host = settings.jsearch_api_host
    
    def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Search for jobs using JSearch RapidAPI.
        
        Args:
            query: Job search query (e.g., "Python developer")
            location: Job location (optional)
            job_type: Type of job - FULLTIME, PARTTIME, CONTRACTOR, INTERN (optional)
            limit: Number of results to return
        
        Returns:
            List of job dictionaries
        """
        
        # Build search query
        search_query = query
        if location:
            search_query = f"{query} in {location}"
        
        # Prepare API parameters
        params = {
            "query": search_query,
            "page": "1",
            "num_pages": "1",
            "date_posted": "all"
        }
        
        # Add employment type filter if specified
        if job_type:
            # Map common job types to JSearch format
            job_type_mapping = {
                "full-time": "FULLTIME",
                "fulltime": "FULLTIME",
                "part-time": "PARTTIME",
                "parttime": "PARTTIME",
                "contract": "CONTRACTOR",
                "contractor": "CONTRACTOR",
                "intern": "INTERN",
                "internship": "INTERN"
            }
            mapped_type = job_type_mapping.get(job_type.lower(), job_type.upper())
            params["employment_types"] = mapped_type
        
        headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host,
        }
        
        try:
            # Make API request
            response = requests.get(self.api_url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse and format results
            jobs = []
            if data.get("status") == "OK" and data.get("data"):
                for job_data in data["data"][:limit]:
                    jobs.append(self._format_job(job_data))
            
            return jobs
            
        except requests.exceptions.RequestException as e:
            print(f"Error calling JSearch API: {e}")
            # Fall back to mock data if API fails
            return self._get_mock_jobs(query, location, job_type, limit)
        except Exception as e:
            print(f"Unexpected error in job search: {e}")
            return self._get_mock_jobs(query, location, job_type, limit)
    
    def _format_job(self, job_data: Dict) -> Dict:
        """Format JSearch API response to our internal format"""
        
        # Extract employment type
        job_types = job_data.get("job_employment_type", "")
        if isinstance(job_types, list):
            job_type = job_types[0] if job_types else "Full-time"
        else:
            job_type = job_types or "Full-time"
        
        # Format job type for display
        job_type_display = {
            "FULLTIME": "Full-time",
            "PARTTIME": "Part-time",
            "CONTRACTOR": "Contract",
            "INTERN": "Internship"
        }.get(job_type, job_type)
        
        # Extract salary information
        salary_min = job_data.get("job_min_salary")
        salary_max = job_data.get("job_max_salary")
        salary_range = None
        if salary_min and salary_max:
            salary_range = f"${salary_min:,} - ${salary_max:,}"
        elif salary_min:
            salary_range = f"From ${salary_min:,}"
        elif salary_max:
            salary_range = f"Up to ${salary_max:,}"
        
        # Build requirements from highlights
        requirements = []
        if job_data.get("job_highlights"):
            qualifications = job_data["job_highlights"].get("Qualifications", [])
            requirements = qualifications[:5]  # Limit to 5 items
        
        return {
            "title": job_data.get("job_title", "Unknown Position"),
            "company": job_data.get("employer_name", "Unknown Company"),
            "location": job_data.get("job_city") or job_data.get("job_state") or job_data.get("job_country", "Remote"),
            "job_type": job_type_display,
            "salary_range": salary_range,
            "description": job_data.get("job_description", ""),
            "requirements": "\n".join(requirements) if requirements else None,
            "url": job_data.get("job_apply_link") or job_data.get("job_google_link", ""),
            "source": "JSearch",
            "posted_date": job_data.get("job_posted_at_datetime_utc", datetime.utcnow().isoformat())
        }
    
    def _get_mock_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Fallback method that returns mock data when API is unavailable.
        This ensures the service continues to work even if API fails.
        """
        
        mock_jobs = [
            {
                "title": "Senior Python Developer",
                "company": "Tech Solutions Inc",
                "location": location or "San Francisco, CA",
                "job_type": "Full-time",
                "salary_range": "$120,000 - $160,000",
                "description": f"Looking for an experienced Python developer with expertise in {query}. Must have 5+ years of experience in backend development, FastAPI, and database design.",
                "requirements": "5+ years Python, FastAPI, PostgreSQL, Docker, AWS",
                "url": "https://example.com/job/1",
                "source": "Mock Data",
                "posted_date": datetime.utcnow().isoformat()
            },
            {
                "title": "Full Stack Engineer",
                "company": "StartupXYZ",
                "location": location or "Remote",
                "job_type": "Full-time",
                "salary_range": "$100,000 - $140,000",
                "description": f"Join our team to work on {query} projects. We're looking for a versatile engineer comfortable with both frontend and backend technologies.",
                "requirements": "3+ years experience, React, Python, REST APIs",
                "url": "https://example.com/job/2",
                "source": "Mock Data",
                "posted_date": datetime.utcnow().isoformat()
            },
            {
                "title": "Machine Learning Engineer",
                "company": "AI Innovations",
                "location": location or "New York, NY",
                "job_type": "Full-time",
                "salary_range": "$130,000 - $180,000",
                "description": f"Exciting opportunity to work on {query} and AI projects. Build and deploy ML models at scale.",
                "requirements": "ML experience, Python, TensorFlow/PyTorch, Cloud platforms",
                "url": "https://example.com/job/3",
                "source": "Mock Data",
                "posted_date": datetime.utcnow().isoformat()
            }
        ]
        
        # Filter by job type if specified
        if job_type:
            mock_jobs = [job for job in mock_jobs if job['job_type'].lower() == job_type.lower()]
        
        return mock_jobs[:limit]
    
    @staticmethod
    def scrape_job_from_url(url: str) -> Optional[Dict]:
        """
        Scrape job details from a URL.
        
        In production, this would use web scraping libraries like:
        - BeautifulSoup
        - Selenium
        - Playwright
        
        Returns mock data for now.
        """
        return {
            "title": "Software Engineer",
            "company": "Example Corp",
            "location": "Remote",
            "job_type": "Full-time",
            "description": "Great opportunity to join our engineering team.",
            "url": url,
            "source": "Web Scraping",
            "posted_date": datetime.utcnow().isoformat()
        }
