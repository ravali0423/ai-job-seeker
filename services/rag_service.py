"""
RAG (Retrieval-Augmented Generation) Service
Combines vector search with LLM generation for intelligent matching and recommendations
"""

from typing import Dict, List, Any, Optional
import requests
from services.vector_db import VectorDBService
from services.resume_parser import ResumeParserService
from config import get_settings

settings = get_settings()


class RAGService:
    """Service for RAG-based operations"""
    
    def __init__(self):
        self.vector_db = VectorDBService()
        self.resume_parser = ResumeParserService()
        self.ollama_base_url = settings.ollama_base_url
        self.model_name = settings.ollama_model
    
    def _check_ollama_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _generate_with_ollama(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate text using Ollama"""
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json().get('response', '')
            else:
                return f"Error: Ollama returned status {response.status_code}"
        except Exception as e:
            return f"Error generating with Ollama: {str(e)}"
    
    # ==================== APPROACH 1: Enhanced Cover Letter Generation ====================
    
    def generate_cover_letter_with_rag(
        self,
        parsed_resume_data: Dict[str, Any],
        job_title: str,
        company_name: str,
        job_description: str,
        job_requirements: Optional[str] = None,
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """
        Generate a cover letter using RAG approach:
        1. Retrieve relevant resume sections based on job requirements
        2. Augment prompt with only the most relevant information
        3. Generate focused cover letter
        """
        
        # Step 1: RETRIEVE - Match skills and extract relevant sections
        job_context = f"{job_title} {job_description} {job_requirements or ''}"
        
        match_result = self.resume_parser.match_skills_to_job(parsed_resume_data, job_context)
        relevant_experience = self.resume_parser.extract_relevant_experience(parsed_resume_data, job_context)
        relevant_projects = self.resume_parser.extract_relevant_projects(parsed_resume_data, job_context)
        
        # Step 2: AUGMENT - Build focused context with only relevant information
        context_parts = []
        
        # Add matching skills
        if match_result['matching_skills']:
            context_parts.append(f"Relevant Skills: {', '.join(match_result['matching_skills'])}")
        
        # Add relevant work experience (top 2)
        if relevant_experience:
            exp_text = "Relevant Work Experience:\n"
            for exp in relevant_experience[:2]:
                exp_text += f"- {exp.get('title')} at {exp.get('company')}\n"
                exp_text += f"  Duration: {exp.get('duration', 'N/A')}\n"
                if exp.get('description'):
                    exp_text += f"  {exp['description'][:200]}\n"
                if exp.get('achievements'):
                    exp_text += f"  Key achievements: {', '.join(exp['achievements'][:3])}\n"
            context_parts.append(exp_text)
        
        # Add relevant projects (top 2)
        if relevant_projects:
            proj_text = "Relevant Projects:\n"
            for proj in relevant_projects[:2]:
                proj_text += f"- {proj.get('name')}: {proj.get('description', 'N/A')}\n"
                proj_text += f"  Technologies: {', '.join(proj.get('technologies', []))}\n"
            context_parts.append(proj_text)
        
        augmented_context = "\n\n".join(context_parts)
        
        # Step 3: GENERATE - Create cover letter with focused context
        name = f"{parsed_resume_data.get('first_name', '')} {parsed_resume_data.get('last_name', '')}".strip()
        
        tone_instructions = {
            "professional": "Write in a professional, confident tone.",
            "enthusiastic": "Write with enthusiasm and passion for the role.",
            "formal": "Write in a formal, business-appropriate tone."
        }
        
        prompt = f"""You are an expert cover letter writer. Write a compelling cover letter based on the following information.

Candidate: {name or 'The candidate'}
Position: {job_title}
Company: {company_name}

Job Description:
{job_description[:500]}

{f'Requirements: {job_requirements[:300]}' if job_requirements else ''}

Candidate's RELEVANT Qualifications (retrieved based on job match):
{augmented_context}

Instructions:
- {tone_instructions.get(tone, tone_instructions['professional'])}
- Focus on the matching skills and relevant experience provided
- Highlight specific achievements that align with the job requirements
- Keep it concise (3-4 paragraphs)
- Include a strong opening and closing
- Make it personal and tailored to {company_name}

Write the cover letter:"""

        if not self._check_ollama_available():
            return {
                "content": self._generate_template_cover_letter(
                    name, job_title, company_name, augmented_context
                ),
                "matching_skills": match_result['matching_skills'],
                "relevance_score": match_result['relevance_score'],
                "relevant_sections_used": len(relevant_experience) + len(relevant_projects),
                "rag_method": "template (Ollama unavailable)"
            }
        
        cover_letter = self._generate_with_ollama(prompt, max_tokens=800)
        
        return {
            "content": cover_letter,
            "matching_skills": match_result['matching_skills'],
            "relevance_score": match_result['relevance_score'],
            "relevant_sections_used": len(relevant_experience) + len(relevant_projects),
            "rag_method": "ollama_with_rag"
        }
    
    def _generate_template_cover_letter(
        self,
        name: str,
        job_title: str,
        company_name: str,
        context: str
    ) -> str:
        """Generate a basic template cover letter when Ollama is unavailable"""
        return f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job_title} position at {company_name}.

Based on my qualifications:
{context}

I am confident that my skills and experience make me an excellent fit for this role. I am excited about the opportunity to contribute to {company_name}'s success.

Thank you for considering my application. I look forward to discussing how I can add value to your team.

Sincerely,
{name}"""
    
    # ==================== APPROACH 2: Multi-Resume Recruiting RAG ====================
    
    def find_best_candidates(
        self,
        job_description: str,
        job_title: str,
        job_requirements: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Find best candidates for a job using RAG:
        1. Retrieve resumes using vector similarity
        2. Augment with parsed data and match scores
        3. Generate analysis and ranking
        """
        
        # Step 1: RETRIEVE - Semantic search across all resumes
        search_query = f"{job_title} {job_description} {job_requirements or ''}"
        vector_results = self.vector_db.search_similar(search_query, n_results=top_k)
        
        # Step 2: AUGMENT - Enrich with parsed data and matching
        candidates = []
        for result in vector_results:
            candidate_info = {
                'vector_db_id': result['id'],
                'similarity_score': (1 - result['distance']) * 100,
                'resume_preview': result['document'][:300] if result['document'] else '',
                'filename': result['metadata'].get('filename', 'Unknown')
            }
            candidates.append(candidate_info)
        
        # Step 3: GENERATE - Create ranking analysis
        if not candidates:
            return {
                "candidates": [],
                "analysis": "No candidates found matching the criteria.",
                "total_candidates": 0
            }
        
        # Build context for LLM
        context = f"Job Position: {job_title}\n\n"
        context += f"Job Description:\n{job_description[:400]}\n\n"
        if job_requirements:
            context += f"Requirements:\n{job_requirements[:300]}\n\n"
        
        context += f"Top {len(candidates)} Candidate Matches:\n\n"
        for i, candidate in enumerate(candidates, 1):
            context += f"{i}. {candidate['filename']} (Match: {candidate['similarity_score']:.1f}%)\n"
            context += f"   Preview: {candidate['resume_preview']}\n\n"
        
        prompt = f"""{context}

Based on the job requirements and candidate profiles above, provide:
1. A brief analysis of the top 3 candidates
2. Key strengths of each candidate
3. Which candidate seems best suited and why
4. Any gaps or concerns

Keep the analysis concise and actionable."""

        if self._check_ollama_available():
            analysis = self._generate_with_ollama(prompt, max_tokens=600)
        else:
            analysis = "Ollama unavailable. Candidates ranked by vector similarity score."
        
        return {
            "candidates": candidates,
            "analysis": analysis,
            "total_candidates": len(candidates),
            "job_title": job_title,
            "rag_method": "recruiting_rag"
        }
    
    # ==================== APPROACH 3: Job Recommendation RAG ====================
    
    def recommend_jobs_for_resume(
        self,
        parsed_resume_data: Dict[str, Any],
        resume_text: str,
        top_k: int = 10
    ) -> Dict[str, Any]:
        """
        Recommend jobs for a resume using RAG:
        1. Retrieve similar jobs using vector search
        2. Augment with match analysis for each job
        3. Generate personalized recommendations
        """
        
        # Step 1: RETRIEVE - Build search query from resume
        skills = parsed_resume_data.get('technical_skills', []) + parsed_resume_data.get('soft_skills', [])
        search_query = f"{' '.join(skills[:10])} {parsed_resume_data.get('summary', '')} {resume_text[:500]}"
        
        # Search in jobs collection
        job_vector_db = VectorDBService()
        try:
            job_vector_db.collection = job_vector_db.client.get_collection("jobs")
            job_results = job_vector_db.search_similar(search_query, n_results=top_k)
        except Exception as e:
            return {
                "jobs": [],
                "recommendations": f"Error: No jobs collection found. {str(e)}",
                "total_jobs": 0
            }
        
        # Step 2: AUGMENT - Calculate match scores
        recommended_jobs = []
        for result in job_results:
            job_info = {
                'vector_db_id': result['id'],
                'similarity_score': (1 - result['distance']) * 100,
                'title': result['metadata'].get('title', 'Unknown'),
                'company': result['metadata'].get('company', 'Unknown'),
                'description_preview': result['document'][:200] if result['document'] else ''
            }
            
            # Calculate skill match
            job_text = result['document'] or ''
            matching_skills = [skill for skill in skills if skill.lower() in job_text.lower()]
            job_info['matching_skills'] = matching_skills
            job_info['skill_match_count'] = len(matching_skills)
            
            recommended_jobs.append(job_info)
        
        # Sort by combination of similarity and skill matches
        recommended_jobs.sort(
            key=lambda x: (x['similarity_score'] * 0.6 + x['skill_match_count'] * 4),
            reverse=True
        )
        
        # Step 3: GENERATE - Personalized recommendations
        name = f"{parsed_resume_data.get('first_name', '')} {parsed_resume_data.get('last_name', '')}".strip()
        
        context = f"Candidate Profile:\n"
        context += f"Name: {name or 'Candidate'}\n"
        if parsed_resume_data.get('summary'):
            context += f"Summary: {parsed_resume_data['summary'][:200]}\n"
        context += f"Skills: {', '.join(skills[:15])}\n"
        if parsed_resume_data.get('years_of_experience'):
            context += f"Experience: {parsed_resume_data['years_of_experience']} years\n"
        
        context += f"\n\nTop {min(5, len(recommended_jobs))} Recommended Jobs:\n\n"
        for i, job in enumerate(recommended_jobs[:5], 1):
            context += f"{i}. {job['title']} at {job['company']}\n"
            context += f"   Match Score: {job['similarity_score']:.1f}%\n"
            context += f"   Matching Skills: {', '.join(job['matching_skills'][:5])}\n"
            context += f"   {job['description_preview']}\n\n"
        
        prompt = f"""{context}

Based on the candidate's profile and the job matches above, provide:
1. Brief analysis of why these jobs are good matches
2. Top 2-3 recommended jobs to apply for first
3. Specific tips for applying to each recommended job
4. Any skills the candidate should highlight in their applications

Keep it practical and actionable."""

        if self._check_ollama_available():
            recommendations = self._generate_with_ollama(prompt, max_tokens=700)
        else:
            recommendations = "Jobs ranked by similarity score and skill matches. Ollama unavailable for detailed analysis."
        
        return {
            "jobs": recommended_jobs,
            "recommendations": recommendations,
            "total_jobs": len(recommended_jobs),
            "candidate_name": name,
            "rag_method": "job_recommendation_rag"
        }
    
    # ==================== Combined RAG Analysis ====================
    
    def comprehensive_job_match_analysis(
        self,
        parsed_resume_data: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform comprehensive RAG-based match analysis
        Combines retrieval and generation for deep insights
        """
        
        job_description = f"{job_data.get('title', '')} {job_data.get('description', '')} {job_data.get('requirements', '')}"
        
        # Retrieve relevant sections
        match_result = self.resume_parser.match_skills_to_job(parsed_resume_data, job_description)
        relevant_experience = self.resume_parser.extract_relevant_experience(parsed_resume_data, job_description)
        relevant_projects = self.resume_parser.extract_relevant_projects(parsed_resume_data, job_description)
        
        # Build comprehensive context
        name = f"{parsed_resume_data.get('first_name', '')} {parsed_resume_data.get('last_name', '')}".strip()
        
        context = f"""Candidate: {name}
Job: {job_data.get('title')} at {job_data.get('company')}

Relevance Score: {match_result['relevance_score']:.1f}%

Matching Skills ({len(match_result['matching_skills'])}):
{', '.join(match_result['matching_skills'])}

Relevant Experience:
"""
        for exp in relevant_experience[:2]:
            context += f"- {exp.get('title')} at {exp.get('company')} (Relevance: {exp.get('relevance_score', 0):.1f}%)\n"
        
        context += f"\nRelevant Projects:\n"
        for proj in relevant_projects[:2]:
            context += f"- {proj.get('name')} (Relevance: {proj.get('relevance_score', 0):.1f}%)\n"
        
        prompt = f"""{context}

Provide a comprehensive analysis:
1. Overall fit assessment (Strong/Good/Moderate/Weak)
2. Key strengths that align with the job
3. Potential gaps or concerns
4. Specific recommendations for the application
5. Interview preparation tips

Be specific and actionable."""

        if self._check_ollama_available():
            analysis = self._generate_with_ollama(prompt, max_tokens=800)
        else:
            analysis = f"Match score: {match_result['relevance_score']:.1f}%. {len(match_result['matching_skills'])} matching skills found. Ollama unavailable for detailed analysis."
        
        return {
            "relevance_score": match_result['relevance_score'],
            "matching_skills": match_result['matching_skills'],
            "analysis": analysis,
            "relevant_experience_count": len(relevant_experience),
            "relevant_projects_count": len(relevant_projects),
            "rag_method": "comprehensive_analysis"
        }


# Specialized RAG Classes

class ResumeJobMatchingRAG(RAGService):
    """RAG for enhanced cover letter generation using only relevant resume sections"""
    
    def __init__(self, db_session):
        super().__init__()
        self.db = db_session
    
    async def generate_cover_letter_with_rag(
        self,
        resume_id: int,
        job_id: int,
        tone: str = "professional",
        additional_info: str = ""
    ) -> Dict[str, Any]:
        """
        Generate cover letter using RAG approach - retrieves only relevant sections
        """
        from models import Resume, Job, ParsedResumeData
        from sqlalchemy import select
        
        # Get resume and job
        resume_result = await self.db.execute(select(Resume).filter(Resume.id == resume_id))
        resume = resume_result.scalar_one_or_none()
        if not resume:
            raise ValueError(f"Resume {resume_id} not found")
        
        job_result = await self.db.execute(select(Job).filter(Job.id == job_id))
        job = job_result.scalar_one_or_none()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        # Get parsed data
        parsed_result = await self.db.execute(
            select(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id)
        )
        parsed = parsed_result.scalar_one_or_none()
        if not parsed:
            raise ValueError(f"Resume {resume_id} not parsed. Please parse resume first.")
        
        # Build parsed dict
        all_skills = (parsed.technical_skills or []) + (parsed.soft_skills or [])
        parsed_dict = {
            'first_name': parsed.first_name,
            'last_name': parsed.last_name,
            'email': parsed.email,
            'phone': parsed.phone,
            'skills': all_skills,
            'work_experience': parsed.work_experience or [],
            'education': parsed.education or [],
            'projects': parsed.projects or []
        }
        
        job_description = f"{job.title} {job.description} {job.requirements or ''}"
        
        # Extract relevant sections (RAG Retrieval + Augmentation)
        matching_skills = self.resume_parser.match_skills_to_job(parsed_dict, job_description)
        relevant_experience = self.resume_parser.extract_relevant_experience(parsed_dict, job_description)
        relevant_projects = self.resume_parser.extract_relevant_projects(parsed_dict, job_description)
        
        # Build focused context
        context = f"""
Candidate: {parsed.first_name} {parsed.last_name}
Email: {parsed.email}

Job: {job.title} at {job.company}
Location: {job.location or 'Not specified'}

MATCHING SKILLS ({len(matching_skills['matching_skills'])}):
{', '.join(matching_skills['matching_skills'])}

RELEVANT WORK EXPERIENCE ({len(relevant_experience)} positions):
"""
        for exp in relevant_experience[:3]:  # Top 3 relevant
            context += f"\n- {exp['title']} at {exp['company']}"
            if exp.get('duration'):
                context += f" ({exp['duration']})"
            context += f"\n  {exp.get('description', '')[:150]}..."
        
        if relevant_projects:
            context += f"\n\nRELEVANT PROJECTS ({len(relevant_projects)}):\n"
            for proj in relevant_projects[:2]:  # Top 2 relevant
                context += f"\n- {proj['name']}"
                if proj.get('technologies'):
                    context += f"\n  Technologies: {', '.join(proj['technologies'][:5])}"
                context += f"\n  {proj.get('description', '')[:100]}..."
        
        if additional_info:
            context += f"\n\nADDITIONAL CONTEXT:\n{additional_info}"
        
        # Generate with LLM (RAG Generation)
        prompt = f"""Generate a {tone} cover letter for this job application.

{context}

Job Requirements:
{job.requirements or 'See description'}

Job Description:
{job.description[:300]}...

Write a compelling cover letter that:
1. Addresses the hiring manager professionally
2. Highlights the matching skills and relevant experience
3. Connects the candidate's background to the job requirements
4. Maintains a {tone} tone
5. Is concise (3-4 paragraphs)
6. Includes a strong closing

Focus only on the relevant skills and experience provided above."""

        if self._check_ollama_available():
            content = self._generate_with_ollama(prompt, max_tokens=600)
        else:
            content = f"""Dear Hiring Manager,

I am writing to express my interest in the {job.title} position at {job.company}.

With {len(matching_skills['matching_skills'])} matching skills including {', '.join(matching_skills['matching_skills'][:5])}, and {len(relevant_experience)} years of relevant experience, I believe I would be a strong fit for this role.

My background in {relevant_experience[0]['title'] if relevant_experience else 'related work'} has prepared me well for this position.

I look forward to discussing how my skills and experience align with your needs.

Sincerely,
{parsed.first_name} {parsed.last_name}

[Note: Ollama unavailable - this is a template. For AI-generated cover letters, ensure Ollama is running.]"""
        
        return {
            'content': content,
            'matching_skills': matching_skills['matching_skills'],
            'relevance_score': matching_skills['relevance_score'],
            'relevant_sections_used': len(relevant_experience) + len(relevant_projects),
            'rag_method': 'resume_job_matching'
        }


class MultiResumeRAGSearch(RAGService):
    """RAG for finding best candidates across all resumes"""
    
    def __init__(self, db_session):
        super().__init__()
        self.db = db_session
    
    async def find_best_candidates(
        self,
        job_description: str,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Find best candidates using RAG - searches all resumes and generates analysis
        """
        from models import Resume, ParsedResumeData
        from sqlalchemy import select
        
        # Search resumes (RAG Retrieval) - use search_similar method
        search_results = self.vector_db.search_similar(job_description, n_results=top_k)
        
        candidates = []
        for result in search_results:
            # Get resume details
            resume_result = await self.db.execute(
                select(Resume).filter(Resume.vector_db_id == result['id'])
            )
            resume = resume_result.scalar_one_or_none()
            
            if resume:
                # Get parsed data if available
                parsed_result = await self.db.execute(
                    select(ParsedResumeData).filter(ParsedResumeData.resume_id == resume.id)
                )
                parsed = parsed_result.scalar_one_or_none()
                
                # Calculate similarity as percentage
                similarity = 1.0 - result.get('distance', 0.5)  # Convert distance to similarity
                
                candidates.append({
                    'vector_db_id': result['id'],
                    'similarity_score': similarity,
                    'resume_preview': result.get('document', '')[:200] if result.get('document') else '',
                    'filename': resume.filename,
                    'parsed_data': {
                        'skills': (parsed.technical_skills or []) + (parsed.soft_skills or []) if parsed else [],
                        'experience_count': len(parsed.work_experience) if parsed and parsed.work_experience else 0
                    } if parsed else None
                })
        
        # Generate comparative analysis (RAG Generation)
        context = f"""Job Description: {job_description}

Found {len(candidates)} candidates:

"""
        for i, cand in enumerate(candidates, 1):
            context += f"\nCandidate {i}:\n"
            context += f"- File: {cand['filename']}\n"
            context += f"- Match Score: {cand['similarity_score']:.1%}\n"
            if cand['parsed_data']:
                context += f"- Skills: {len(cand['parsed_data']['skills'])}\n"
                context += f"- Experience: {cand['parsed_data']['experience_count']} positions\n"
            context += f"- Preview: {cand['resume_preview']}\n"
        
        prompt = f"""{context}

Provide a comparative analysis of these candidates for the job. Include:
1. Overall assessment of the candidate pool
2. Top candidate recommendation with justification
3. Strengths of each top candidate
4. Any notable gaps in the candidate pool
5. Hiring recommendations

Be specific and actionable."""

        if self._check_ollama_available():
            analysis = self._generate_with_ollama(prompt, max_tokens=800)
        else:
            analysis = f"Found {len(candidates)} candidates. Top candidate has {candidates[0]['similarity_score']:.1%} match. Ollama unavailable for detailed analysis."
        
        return {
            'candidates': candidates,
            'analysis': analysis,
            'job_title': job_description.split('\n')[0][:100],
            'rag_method': 'multi_resume_search'
        }


class JobSearchRAG(RAGService):
    """RAG for personalized job recommendations"""
    
    def __init__(self, db_session):
        super().__init__()
        self.db = db_session
    
    async def recommend_jobs(
        self,
        resume_id: int,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Recommend jobs using RAG - matches resume to jobs with personalized tips
        """
        from models import Resume, Job, ParsedResumeData
        from sqlalchemy import select
        
        # Get resume
        resume_result = await self.db.execute(select(Resume).filter(Resume.id == resume_id))
        resume = resume_result.scalar_one_or_none()
        if not resume:
            raise ValueError(f"Resume {resume_id} not found")
        
        # Get parsed data
        parsed_result = await self.db.execute(
            select(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id)
        )
        parsed = parsed_result.scalar_one_or_none()
        
        # Search jobs (RAG Retrieval) - access jobs collection
        job_vector_db = VectorDBService()
        try:
            job_vector_db.collection = job_vector_db.client.get_collection("jobs")
            search_results = job_vector_db.search_similar(resume.extracted_text[:500], n_results=top_k)
        except Exception as e:
            raise ValueError(f"No jobs collection found or error searching jobs: {str(e)}")
        
        jobs = []
        for result in search_results:
            # Get job details
            job_result = await self.db.execute(
                select(Job).filter(Job.vector_db_id == result['id'])
            )
            job = job_result.scalar_one_or_none()
            
            if job:
                # Match skills if parsed data available
                matching_skills = []
                if parsed:
                    all_skills = (parsed.technical_skills or []) + (parsed.soft_skills or [])
                    parsed_dict = {'skills': all_skills}
                    match_result = self.resume_parser.match_skills_to_job(
                        parsed_dict,
                        f"{job.title} {job.description} {job.requirements or ''}"
                    )
                    matching_skills = match_result['matching_skills']
                
                # Convert distance to similarity
                similarity = 1.0 - result.get('distance', 0.5)
                
                jobs.append({
                    'vector_db_id': result['id'],
                    'similarity_score': similarity,
                    'title': job.title,
                    'company': job.company,
                    'description_preview': job.description[:150],
                    'matching_skills': matching_skills
                })
        
        # Generate recommendations (RAG Generation)
        candidate_name = f"{parsed.first_name} {parsed.last_name}" if parsed else "Candidate"
        
        context = f"""Candidate: {candidate_name}
"""
        if parsed:
            all_skills = (parsed.technical_skills or []) + (parsed.soft_skills or [])
            context += f"Skills: {', '.join(all_skills[:10]) if all_skills else 'Not specified'}\n"
            context += f"Experience: {len(parsed.work_experience) if parsed.work_experience else 0} positions\n"
        
        context += f"\nTop {len(jobs)} Job Matches:\n\n"
        
        for i, job in enumerate(jobs, 1):
            context += f"{i}. {job['title']} at {job['company']}\n"
            context += f"   Match Score: {job['similarity_score']:.1%}\n"
            context += f"   Matching Skills ({len(job['matching_skills'])}): {', '.join(job['matching_skills'][:5])}\n"
            context += f"   Description: {job['description_preview']}...\n\n"
        
        prompt = f"""{context}

Provide personalized job application recommendations and tips. For each job, include:
1. Why this is a good match for the candidate
2. Key skills to emphasize in the application
3. Specific experiences or projects to highlight
4. Application strategy tips
5. Overall recommendation (highly recommended / good fit / consider)

Be specific and actionable for each job."""

        if self._check_ollama_available():
            recommendations = self._generate_with_ollama(prompt, max_tokens=1000)
        else:
            recommendations = f"Top match: {jobs[0]['title']} at {jobs[0]['company']} with {jobs[0]['similarity_score']:.1%} match and {len(jobs[0]['matching_skills'])} matching skills. Ollama unavailable for detailed tips."
        
        return {
            'jobs': jobs,
            'recommendations': recommendations,
            'candidate_name': candidate_name,
            'rag_method': 'job_search'
        }
