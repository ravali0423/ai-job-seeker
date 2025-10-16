from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class ResumeUploadResponse(BaseModel):
    """Response model for resume upload"""
    message: str
    resume_id: int
    filename: str
    upload_timestamp: str
    file_size: int
    vector_db_id: str
    text_length: int


class ResumeListItem(BaseModel):
    """Model for resume in list view"""
    id: int
    filename: str
    upload_timestamp: str
    file_size: int
    file_type: str
    vector_db_id: str


class ResumeListResponse(BaseModel):
    """Response model for listing resumes"""
    count: int
    resumes: List[ResumeListItem]


class ResumeDetail(BaseModel):
    """Detailed resume model"""
    id: int
    filename: str
    stored_filename: str
    file_path: str
    upload_timestamp: str
    file_size: int
    file_type: str
    vector_db_id: str
    extracted_text_preview: Optional[str] = None


class SearchResult(BaseModel):
    """Model for search result item"""
    resume_id: Optional[int]
    filename: str
    upload_timestamp: str
    similarity_score: float
    text_preview: Optional[str]
    vector_db_id: str


class SearchResponse(BaseModel):
    """Response model for resume search"""
    query: str
    results_count: int
    results: List[SearchResult]


class DeleteResponse(BaseModel):
    """Response model for delete operation"""
    message: str
    resume_id: int


# Job-related schemas
class JobCreate(BaseModel):
    """Schema for creating a new job listing"""
    title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    salary_range: Optional[str] = None
    description: str
    requirements: Optional[str] = None
    url: Optional[str] = None
    source: Optional[str] = "Manual"
    posted_date: Optional[str] = None


class JobResponse(BaseModel):
    """Response model for job listing"""
    id: int
    title: str
    company: str
    location: Optional[str]
    job_type: Optional[str]
    salary_range: Optional[str]
    description: str
    requirements: Optional[str]
    url: Optional[str]
    source: str
    posted_date: Optional[str]
    created_timestamp: str
    vector_db_id: Optional[str]


class JobListResponse(BaseModel):
    """Response model for listing jobs"""
    count: int
    jobs: List[JobResponse]


class JobSearchRequest(BaseModel):
    """Request model for job search"""
    query: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    n_results: int = Field(default=10, ge=1, le=50)


class JobSearchResult(BaseModel):
    """Model for job search result"""
    job_id: int
    title: str
    company: str
    location: Optional[str]
    similarity_score: float
    description_preview: str
    url: Optional[str]


class JobSearchResponse(BaseModel):
    """Response model for job search"""
    query: str
    results_count: int
    results: List[JobSearchResult]


# Cover letter schemas
class CoverLetterGenerateRequest(BaseModel):
    """Request model for generating cover letter"""
    resume_id: int
    job_id: int
    tone: Optional[str] = Field(default="professional", description="Tone: professional, enthusiastic, formal")
    additional_info: Optional[str] = Field(default=None, description="Any additional information to include")


class CoverLetterResponse(BaseModel):
    """Response model for cover letter"""
    id: int
    resume_id: int
    job_id: int
    content: str
    generated_timestamp: str
    model_used: Optional[str]
    job_title: str
    company_name: str


class CoverLetterListResponse(BaseModel):
    """Response model for listing cover letters"""
    count: int
    cover_letters: List[CoverLetterResponse]


# Parsed Resume Data schemas
class WorkExperience(BaseModel):
    """Work experience item"""
    title: str
    company: str
    duration: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    achievements: List[str] = []


class Education(BaseModel):
    """Education item"""
    degree: str
    field: Optional[str] = None
    school: str
    year: Optional[str] = None
    gpa: Optional[str] = None
    location: Optional[str] = None


class Project(BaseModel):
    """Project item"""
    name: str
    description: Optional[str] = None
    technologies: List[str] = []
    url: Optional[str] = None


class ParsedResumeDataResponse(BaseModel):
    """Response model for parsed resume data"""
    id: int
    resume_id: int
    first_name: Optional[str]
    last_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    location: Optional[str]
    linkedin_url: Optional[str]
    github_url: Optional[str]
    portfolio_url: Optional[str]
    summary: Optional[str]
    technical_skills: List[str] = []
    soft_skills: List[str] = []
    work_experience: List[WorkExperience] = []
    education: List[Education] = []
    projects: List[Project] = []
    certifications: List[str] = []
    years_of_experience: Optional[float]
    parsed_timestamp: str
    parser_version: Optional[str]


class ParseResumeRequest(BaseModel):
    """Request model for parsing resume"""
    resume_id: int
    job_context: Optional[str] = Field(
        default=None, 
        description="Optional job description to tailor parsing"
    )


class ResumeMatchResponse(BaseModel):
    """Response model for resume-job match analysis"""
    matching_skills: List[str]
    total_resume_skills: int
    matching_count: int
    relevance_score: float
    relevant_experience: List[WorkExperience] = []
    relevant_projects: List[Project] = []


# RAG-based schemas
class RAGCoverLetterResponse(BaseModel):
    """Response model for RAG-enhanced cover letter"""
    content: str
    matching_skills: List[str]
    relevance_score: float
    relevant_sections_used: int
    rag_method: str


class CandidateMatch(BaseModel):
    """Model for candidate match in recruiting"""
    vector_db_id: str
    similarity_score: float
    resume_preview: str
    filename: str


class RecruitingRAGResponse(BaseModel):
    """Response model for recruiting RAG"""
    candidates: List[CandidateMatch]
    analysis: str
    total_candidates: int
    job_title: str
    rag_method: str


class JobRecommendation(BaseModel):
    """Model for job recommendation"""
    vector_db_id: str
    similarity_score: float
    title: str
    company: str
    description_preview: str
    matching_skills: List[str]
    skill_match_count: int


class JobRecommendationResponse(BaseModel):
    """Response model for job recommendations"""
    jobs: List[JobRecommendation]
    recommendations: str
    total_jobs: int
    candidate_name: str
    rag_method: str


class ComprehensiveMatchResponse(BaseModel):
    """Response model for comprehensive match analysis"""
    relevance_score: float
    matching_skills: List[str]
    analysis: str
    relevant_experience_count: int
    relevant_projects_count: int
    rag_method: str
