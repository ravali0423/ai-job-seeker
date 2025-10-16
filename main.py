from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os
import shutil
from datetime import datetime
import uuid

from database import get_db, init_db
from models import Resume, Job, CoverLetter, ParsedResumeData
from config import get_settings
from services.resume_processor import ResumeProcessor
from services.vector_db import VectorDBService
from services.job_search import JobSearchService
from services.cover_letter_generator import CoverLetterGenerator
from services.resume_parser import ResumeParserService
from services.rag_service import ResumeJobMatchingRAG, MultiResumeRAGSearch, JobSearchRAG
from schemas import (
    JobCreate, JobResponse, JobListResponse,
    JobSearchRequest, JobSearchResponse, JobSearchResult,
    CoverLetterGenerateRequest, CoverLetterResponse, CoverLetterListResponse,
    ParseResumeRequest, ParsedResumeDataResponse, ResumeMatchResponse,
    WorkExperience, Education, Project,
    RAGCoverLetterResponse, RecruitingRAGResponse, JobRecommendationResponse,
    ComprehensiveMatchResponse, CandidateMatch, JobRecommendation
)

app = FastAPI(
    title="AI Job Seeker API",
    description="Upload resumes, search for jobs, and generate custom cover letters",
    version="2.0.0"
)

settings = get_settings()
vector_db = VectorDBService()
job_search_service = JobSearchService()
cover_letter_generator = CoverLetterGenerator()
resume_parser_service = ResumeParserService()

# Ensure upload directory exists
os.makedirs(settings.upload_dir, exist_ok=True)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Job Seeker API - Resume Management, Job Search & Cover Letter Generation",
        "version": "2.0.0",
        "integrations": {
            "ollama": settings.ollama_base_url,
            "job_search": "JSearch RapidAPI"
        },
        "endpoints": {
            "resumes": {
                "upload": "/upload-resume/",
                "list": "/resumes/",
                "get": "/resumes/{resume_id}",
                "search": "/search-resumes/",
                "delete": "/resumes/{resume_id}"
            },
            "jobs": {
                "search": "/jobs/search/",
                "create": "/jobs/",
                "list": "/jobs/",
                "get": "/jobs/{job_id}",
                "delete": "/jobs/{job_id}"
            },
            "cover_letters": {
                "generate": "/cover-letters/generate/",
                "list": "/cover-letters/",
                "get": "/cover-letters/{cover_letter_id}"
            },
            "system": {
                "health": "/health",
                "ollama_status": "/ollama/status"
            }
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    ollama_status = cover_letter_generator.check_ollama_status()
    
    return {
        "status": "healthy",
        "database": "connected",
        "ollama": ollama_status,
        "job_search_api": "configured" if settings.jsearch_api_key else "not_configured"
    }


@app.get("/ollama/status")
async def ollama_status():
    """Check Ollama status and available models"""
    return cover_letter_generator.check_ollama_status()


@app.post("/upload-resume/")
async def upload_resume(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a resume file (PDF or DOCX)
    
    - Saves the file to disk
    - Extracts text content
    - Creates vector embeddings
    - Stores metadata in database
    """
    # Validate file type
    allowed_types = [
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type not supported. Please upload PDF or DOCX files."
        )
    
    try:
        # Generate unique filename
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.upload_dir, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = ResumeProcessor.get_file_size(file_path)
        
        # Extract text
        extracted_text = ResumeProcessor.extract_text(file_path, file.content_type)
        
        # Create vector embedding and store in ChromaDB
        vector_metadata = {
            "filename": file.filename,
            "upload_date": datetime.utcnow().isoformat(),
            "file_type": file.content_type
        }
        vector_db_id = vector_db.add_resume(extracted_text, vector_metadata)
        
        # Create database record
        resume = Resume(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            upload_timestamp=datetime.utcnow(),
            file_size=file_size,
            file_type=file.content_type,
            extracted_text=extracted_text[:1000],  # Store first 1000 chars
            vector_db_id=vector_db_id
        )
        
        db.add(resume)
        await db.commit()
        await db.refresh(resume)
        
        return {
            "message": "Resume uploaded successfully",
            "resume_id": resume.id,
            "filename": resume.original_filename,
            "upload_timestamp": resume.upload_timestamp.isoformat(),
            "file_size": resume.file_size,
            "vector_db_id": vector_db_id,
            "text_length": len(extracted_text)
        }
        
    except Exception as e:
        # Clean up file if database operation fails
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")


@app.get("/resumes/")
async def list_resumes(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List all uploaded resumes with pagination
    """
    result = await db.execute(
        select(Resume).offset(skip).limit(limit).order_by(Resume.upload_timestamp.desc())
    )
    resumes = result.scalars().all()
    
    return {
        "count": len(resumes),
        "resumes": [
            {
                "id": resume.id,
                "filename": resume.original_filename,
                "upload_timestamp": resume.upload_timestamp.isoformat(),
                "file_size": resume.file_size,
                "file_type": resume.file_type,
                "vector_db_id": resume.vector_db_id
            }
            for resume in resumes
        ]
    }


@app.get("/resumes/{resume_id}")
async def get_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get details of a specific resume by ID
    """
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    return {
        "id": resume.id,
        "filename": resume.original_filename,
        "stored_filename": resume.filename,
        "file_path": resume.file_path,
        "upload_timestamp": resume.upload_timestamp.isoformat(),
        "file_size": resume.file_size,
        "file_type": resume.file_type,
        "vector_db_id": resume.vector_db_id,
        "extracted_text_preview": resume.extracted_text
    }


@app.get("/resumes/{resume_id}/download")
async def download_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Download the actual resume file (PDF or DOCX)
    """
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Check if file exists
    if not os.path.exists(resume.file_path):
        raise HTTPException(status_code=404, detail="Resume file not found on disk")
    
    return FileResponse(
        path=resume.file_path,
        filename=resume.original_filename,
        media_type=resume.file_type
    )


@app.post("/search-resumes/")
async def search_resumes(
    query: str,
    n_results: int = 5,
    db: AsyncSession = Depends(get_db)
):
    """
    Search for similar resumes using vector similarity search
    
    - query: Text to search for
    - n_results: Number of results to return (default: 5)
    """
    try:
        # Search in vector database
        vector_results = vector_db.search_similar(query, n_results)
        
        # Enrich with database metadata
        enriched_results = []
        for result in vector_results:
            vector_db_id = result['id']
            
            # Find corresponding resume in database
            db_result = await db.execute(
                select(Resume).where(Resume.vector_db_id == vector_db_id)
            )
            resume = db_result.scalar_one_or_none()
            
            enriched_results.append({
                "resume_id": resume.id if resume else None,
                "filename": resume.original_filename if resume else result['metadata'].get('filename'),
                "upload_timestamp": resume.upload_timestamp.isoformat() if resume else result['metadata'].get('upload_date'),
                "similarity_score": 1 - result['distance'],  # Convert distance to similarity
                "text_preview": result['document'][:200] + "..." if result['document'] else None,
                "vector_db_id": vector_db_id
            })
        
        return {
            "query": query,
            "results_count": len(enriched_results),
            "results": enriched_results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching resumes: {str(e)}")


@app.delete("/resumes/{resume_id}")
async def delete_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a resume and its vector embeddings
    """
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    try:
        # Delete from vector database
        if resume.vector_db_id:
            vector_db.delete_document(resume.vector_db_id)
        
        # Delete file
        if os.path.exists(resume.file_path):
            os.remove(resume.file_path)
        
        # Delete from database
        await db.delete(resume)
        await db.commit()
        
        return {"message": "Resume deleted successfully", "resume_id": resume_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting resume: {str(e)}")


# ==================== JOB SEARCH ENDPOINTS ====================

@app.post("/jobs/search/", response_model=JobSearchResponse)
async def search_jobs_external(
    search_request: JobSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Search for jobs using external job boards and automatically save them to the database
    
    This endpoint searches for jobs and automatically saves them to the database.
    In production, this would integrate with real job board APIs.
    """
    try:
        # Search for jobs using the job search service
        jobs = job_search_service.search_jobs(
            query=search_request.query,
            location=search_request.location,
            job_type=search_request.job_type,
            limit=search_request.n_results
        )
        
        # Initialize job vector DB
        from services.vector_db import VectorDBService
        job_vector_db = VectorDBService()
        job_vector_db.collection = job_vector_db.client.get_or_create_collection(
            name="jobs",
            metadata={"hnsw:space": "cosine"}
        )
        
        results = []
        for job_data in jobs:
            # Check if job already exists in database (by URL or title+company)
            existing_job = None
            if job_data.get('url'):
                result = await db.execute(
                    select(Job).where(Job.url == job_data['url'])
                )
                existing_job = result.scalar_one_or_none()
            
            if not existing_job:
                # Check by title and company
                result = await db.execute(
                    select(Job).where(
                        Job.title == job_data['title'],
                        Job.company == job_data['company']
                    )
                )
                existing_job = result.scalar_one_or_none()
            
            # Save to database if not already exists
            if not existing_job:
                # Create vector embedding for job description
                job_text = f"{job_data['title']} at {job_data['company']}. {job_data['description']}"
                if job_data.get('requirements'):
                    job_text += f" Requirements: {job_data['requirements']}"
                
                vector_metadata = {
                    "title": job_data['title'],
                    "company": job_data['company'],
                    "source": job_data.get('source', 'Search')
                }
                
                vector_db_id = job_vector_db.add_resume(job_text, vector_metadata)
                
                # Parse posted_date if provided
                posted_date = None
                if job_data.get('posted_date'):
                    try:
                        posted_date = datetime.fromisoformat(job_data['posted_date'].replace('Z', '+00:00'))
                    except:
                        pass
                
                # Create database record
                new_job = Job(
                    title=job_data['title'],
                    company=job_data['company'],
                    location=job_data.get('location'),
                    job_type=job_data.get('job_type'),
                    salary_range=job_data.get('salary_range'),
                    description=job_data['description'],
                    requirements=job_data.get('requirements'),
                    url=job_data.get('url'),
                    source=job_data.get('source', 'Search'),
                    posted_date=posted_date,
                    vector_db_id=vector_db_id
                )
                
                db.add(new_job)
                await db.commit()
                await db.refresh(new_job)
                
                job_id = new_job.id
            else:
                job_id = existing_job.id
            
            # Add to results
            results.append(JobSearchResult(
                job_id=job_id,
                title=job_data['title'],
                company=job_data['company'],
                location=job_data.get('location'),
                similarity_score=0.9,  # Mock score
                description_preview=job_data['description'][:200] + "...",
                url=job_data.get('url')
            ))
        
        return JobSearchResponse(
            query=search_request.query,
            results_count=len(results),
            results=results
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching jobs: {str(e)}")


@app.post("/jobs/", response_model=JobResponse)
async def create_job(
    job: JobCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create/save a new job listing
    
    This can be used to manually add jobs or save jobs from search results
    """
    try:
        # Create vector embedding for job description
        job_text = f"{job.title} at {job.company}. {job.description}"
        if job.requirements:
            job_text += f" Requirements: {job.requirements}"
        
        vector_metadata = {
            "title": job.title,
            "company": job.company,
            "source": job.source or "Manual"
        }
        
        # Initialize a separate collection for jobs
        from services.vector_db import VectorDBService
        job_vector_db = VectorDBService()
        job_vector_db.collection = job_vector_db.client.get_or_create_collection(
            name="jobs",
            metadata={"hnsw:space": "cosine"}
        )
        
        vector_db_id = job_vector_db.add_resume(job_text, vector_metadata)
        
        # Parse posted_date if provided
        posted_date = None
        if job.posted_date:
            try:
                posted_date = datetime.fromisoformat(job.posted_date.replace('Z', '+00:00'))
            except:
                pass
        
        # Create database record
        new_job = Job(
            title=job.title,
            company=job.company,
            location=job.location,
            job_type=job.job_type,
            salary_range=job.salary_range,
            description=job.description,
            requirements=job.requirements,
            url=job.url,
            source=job.source or "Manual",
            posted_date=posted_date,
            vector_db_id=vector_db_id
        )
        
        db.add(new_job)
        await db.commit()
        await db.refresh(new_job)
        
        return JobResponse(
            id=new_job.id,
            title=new_job.title,
            company=new_job.company,
            location=new_job.location,
            job_type=new_job.job_type,
            salary_range=new_job.salary_range,
            description=new_job.description,
            requirements=new_job.requirements,
            url=new_job.url,
            source=new_job.source,
            posted_date=new_job.posted_date.isoformat() if new_job.posted_date else None,
            created_timestamp=new_job.created_timestamp.isoformat(),
            vector_db_id=new_job.vector_db_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating job: {str(e)}")


@app.get("/jobs/", response_model=JobListResponse)
async def list_jobs(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List all saved job listings with pagination
    """
    result = await db.execute(
        select(Job).offset(skip).limit(limit).order_by(Job.created_timestamp.desc())
    )
    jobs = result.scalars().all()
    
    return JobListResponse(
        count=len(jobs),
        jobs=[
            JobResponse(
                id=job.id,
                title=job.title,
                company=job.company,
                location=job.location,
                job_type=job.job_type,
                salary_range=job.salary_range,
                description=job.description,
                requirements=job.requirements,
                url=job.url,
                source=job.source,
                posted_date=job.posted_date.isoformat() if job.posted_date else None,
                created_timestamp=job.created_timestamp.isoformat(),
                vector_db_id=job.vector_db_id
            )
            for job in jobs
        ]
    )


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get details of a specific job by ID
    """
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobResponse(
        id=job.id,
        title=job.title,
        company=job.company,
        location=job.location,
        job_type=job.job_type,
        salary_range=job.salary_range,
        description=job.description,
        requirements=job.requirements,
        url=job.url,
        source=job.source,
        posted_date=job.posted_date.isoformat() if job.posted_date else None,
        created_timestamp=job.created_timestamp.isoformat(),
        vector_db_id=job.vector_db_id
    )


@app.delete("/jobs/{job_id}")
async def delete_job(
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a job listing
    """
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    try:
        await db.delete(job)
        await db.commit()
        
        return {"message": "Job deleted successfully", "job_id": job_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting job: {str(e)}")


# ==================== COVER LETTER ENDPOINTS ====================

@app.post("/cover-letters/generate/", response_model=CoverLetterResponse)
async def generate_cover_letter(
    request: CoverLetterGenerateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a custom cover letter for a resume and job combination
    
    This is the main endpoint for OpenWebUI integration.
    """
    # Get resume
    resume_result = await db.execute(select(Resume).where(Resume.id == request.resume_id))
    resume = resume_result.scalar_one_or_none()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Get job
    job_result = await db.execute(select(Job).where(Job.id == request.job_id))
    job = job_result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    try:
        # Read full resume text
        resume_text = resume.extracted_text
        if not resume_text and os.path.exists(resume.file_path):
            resume_text = ResumeProcessor.extract_text(resume.file_path, resume.file_type)
        
        # Generate cover letter
        cover_letter_content = cover_letter_generator.generate_cover_letter(
            resume_text=resume_text,
            job_title=job.title,
            company_name=job.company,
            job_description=job.description,
            job_requirements=job.requirements,
            tone=request.tone or "professional",
            additional_info=request.additional_info
        )
        
        # Determine which model was used
        model_used = f"ollama:{cover_letter_generator.model_name}"
        if "This is a template cover letter" in cover_letter_content:
            model_used = "template"
        
        # Save to database
        cover_letter = CoverLetter(
            resume_id=request.resume_id,
            job_id=request.job_id,
            content=cover_letter_content,
            model_used=model_used
        )
        
        db.add(cover_letter)
        await db.commit()
        await db.refresh(cover_letter)
        
        return CoverLetterResponse(
            id=cover_letter.id,
            resume_id=cover_letter.resume_id,
            job_id=cover_letter.job_id,
            content=cover_letter.content,
            generated_timestamp=cover_letter.generated_timestamp.isoformat(),
            model_used=cover_letter.model_used,
            job_title=job.title,
            company_name=job.company
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cover letter: {str(e)}")


@app.get("/cover-letters/", response_model=CoverLetterListResponse)
async def list_cover_letters(
    resume_id: int = None,
    job_id: int = None,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    List all generated cover letters with optional filtering
    """
    query = select(CoverLetter, Job).join(Job, CoverLetter.job_id == Job.id)
    
    if resume_id:
        query = query.where(CoverLetter.resume_id == resume_id)
    if job_id:
        query = query.where(CoverLetter.job_id == job_id)
    
    query = query.offset(skip).limit(limit).order_by(CoverLetter.generated_timestamp.desc())
    
    result = await db.execute(query)
    records = result.all()
    
    return CoverLetterListResponse(
        count=len(records),
        cover_letters=[
            CoverLetterResponse(
                id=cover_letter.id,
                resume_id=cover_letter.resume_id,
                job_id=cover_letter.job_id,
                content=cover_letter.content,
                generated_timestamp=cover_letter.generated_timestamp.isoformat(),
                model_used=cover_letter.model_used,
                job_title=job.title,
                company_name=job.company
            )
            for cover_letter, job in records
        ]
    )


@app.get("/cover-letters/{cover_letter_id}", response_model=CoverLetterResponse)
async def get_cover_letter(
    cover_letter_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific cover letter by ID
    """
    result = await db.execute(
        select(CoverLetter, Job)
        .join(Job, CoverLetter.job_id == Job.id)
        .where(CoverLetter.id == cover_letter_id)
    )
    record = result.first()
    
    if not record:
        raise HTTPException(status_code=404, detail="Cover letter not found")
    
    cover_letter, job = record
    
    return CoverLetterResponse(
        id=cover_letter.id,
        resume_id=cover_letter.resume_id,
        job_id=cover_letter.job_id,
        content=cover_letter.content,
        generated_timestamp=cover_letter.generated_timestamp.isoformat(),
        model_used=cover_letter.model_used,
        job_title=job.title,
        company_name=job.company
    )


# ==================== RESUME PARSING ENDPOINTS ====================

@app.post("/resumes/{resume_id}/parse", response_model=ParsedResumeDataResponse, tags=["Resume Parsing"])
async def parse_resume(
    resume_id: int,
    request: ParseResumeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Parse a resume to extract structured data (name, email, skills, experience, etc.)
    
    This endpoint uses AI (Ollama) when available, with regex fallback.
    The parsed data is saved to the database for future use.
    
    Parameters:
    - resume_id: ID of the resume to parse
    - job_context: Optional job description to tailor the parsing
    
    Returns structured resume data including:
    - Personal information (name, email, phone, location)
    - Social URLs (LinkedIn, GitHub, portfolio)
    - Skills (technical and soft)
    - Work experience
    - Education
    - Projects
    - Certifications
    """
    # Get the resume
    result = await db.execute(select(Resume).where(Resume.id == int(resume_id)))
    resume = result.scalar_one_or_none()
    
    if not resume:
        raise HTTPException(
            status_code=404, 
            detail=f"Resume with ID {resume_id} not found. Use GET /resumes to see available resumes."
        )
    
    # Check if already parsed (delete old parsing if exists)
    existing_parsed = await db.execute(
        select(ParsedResumeData).where(ParsedResumeData.resume_id == resume_id)
    )
    existing = existing_parsed.scalar_one_or_none()
    if existing:
        await db.delete(existing)
        await db.commit()
    
    # Get job context if provided
    job_context = request.job_context
    
    # Parse the resume
    try:
        processor = ResumeProcessor()
        resume_text = processor.extract_text(resume.file_path, resume.file_type)
        
        parsed_data = resume_parser_service.parse_resume(resume_text, job_context)
        
        # Create new parsed data record
        new_parsed = ParsedResumeData(
            resume_id=resume_id,
            first_name=parsed_data.get('first_name'),
            last_name=parsed_data.get('last_name'),
            email=parsed_data.get('email'),
            phone=parsed_data.get('phone'),
            location=parsed_data.get('location'),
            linkedin_url=parsed_data.get('linkedin_url'),
            github_url=parsed_data.get('github_url'),
            portfolio_url=parsed_data.get('portfolio_url'),
            summary=parsed_data.get('summary'),
            technical_skills=parsed_data.get('technical_skills', []),
            soft_skills=parsed_data.get('soft_skills', []),
            work_experience=parsed_data.get('work_experience', []),
            education=parsed_data.get('education', []),
            projects=parsed_data.get('projects', []),
            certifications=parsed_data.get('certifications', []),
            years_of_experience=parsed_data.get('years_of_experience'),
            parser_version="1.0"
        )
        
        db.add(new_parsed)
        await db.commit()
        await db.refresh(new_parsed)
        
        return ParsedResumeDataResponse(
            id=new_parsed.id,
            resume_id=new_parsed.resume_id,
            first_name=new_parsed.first_name,
            last_name=new_parsed.last_name,
            email=new_parsed.email,
            phone=new_parsed.phone,
            location=new_parsed.location,
            linkedin_url=new_parsed.linkedin_url,
            github_url=new_parsed.github_url,
            portfolio_url=new_parsed.portfolio_url,
            summary=new_parsed.summary,
            technical_skills=new_parsed.technical_skills or [],
            soft_skills=new_parsed.soft_skills or [],
            work_experience=[WorkExperience(**exp) for exp in (new_parsed.work_experience or [])],
            education=[Education(**edu) for edu in (new_parsed.education or [])],
            projects=[Project(**proj) for proj in (new_parsed.projects or [])],
            certifications=new_parsed.certifications or [],
            years_of_experience=new_parsed.years_of_experience,
            parsed_timestamp=new_parsed.parsed_timestamp.isoformat(),
            parser_version=new_parsed.parser_version
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing resume: {str(e)}")


@app.get("/resumes/{resume_id}/parsed-data", response_model=ParsedResumeDataResponse, tags=["Resume Parsing"])
async def get_parsed_resume_data(
    resume_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get the parsed structured data for a resume
    
    This endpoint returns previously parsed resume data.
    If the resume hasn't been parsed yet, returns 404.
    
    Use POST /resumes/{resume_id}/parse to parse a resume first.
    """
    result = await db.execute(
        select(ParsedResumeData).where(ParsedResumeData.resume_id == resume_id)
    )
    parsed_data = result.scalar_one_or_none()
    
    if not parsed_data:
        raise HTTPException(
            status_code=404,
            detail=f"No parsed data found for resume {resume_id}. Use POST /resumes/{resume_id}/parse to parse the resume first."
        )
    
    return ParsedResumeDataResponse(
        id=parsed_data.id,
        resume_id=parsed_data.resume_id,
        first_name=parsed_data.first_name,
        last_name=parsed_data.last_name,
        email=parsed_data.email,
        phone=parsed_data.phone,
        location=parsed_data.location,
        linkedin_url=parsed_data.linkedin_url,
        github_url=parsed_data.github_url,
        portfolio_url=parsed_data.portfolio_url,
        summary=parsed_data.summary,
        technical_skills=parsed_data.technical_skills or [],
        soft_skills=parsed_data.soft_skills or [],
        work_experience=[WorkExperience(**exp) for exp in (parsed_data.work_experience or [])],
        education=[Education(**edu) for edu in (parsed_data.education or [])],
        projects=[Project(**proj) for proj in (parsed_data.projects or [])],
        certifications=parsed_data.certifications or [],
        years_of_experience=parsed_data.years_of_experience,
        parsed_timestamp=parsed_data.parsed_timestamp.isoformat(),
        parser_version=parsed_data.parser_version
    )


@app.post("/resumes/{resume_id}/match-job/{job_id}", response_model=ResumeMatchResponse, tags=["Resume Parsing"])
async def match_resume_to_job(
    resume_id: int,
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Match a parsed resume to a job posting
    
    This endpoint analyzes how well a resume matches a job by:
    - Comparing skills from the resume to job requirements
    - Finding relevant work experiences
    - Finding relevant projects
    - Calculating a relevance score (0-100)
    
    The resume must be parsed first using POST /resumes/{resume_id}/parse.
    """
    # Get parsed resume data
    parsed_result = await db.execute(
        select(ParsedResumeData).where(ParsedResumeData.resume_id == resume_id)
    )
    parsed_data = parsed_result.scalar_one_or_none()
    
    if not parsed_data:
        raise HTTPException(
            status_code=404,
            detail=f"Resume {resume_id} has not been parsed yet. Use POST /resumes/{resume_id}/parse first."
        )
    
    # Get job
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=404,
            detail=f"Job with ID {job_id} not found. Use GET /jobs to see available jobs."
        )
    
    # Convert parsed data to dict for matching
    parsed_dict = {
        'technical_skills': parsed_data.technical_skills or [],
        'soft_skills': parsed_data.soft_skills or [],
        'work_experience': parsed_data.work_experience or [],
        'projects': parsed_data.projects or []
    }
    
    job_description = f"{job.title} {job.description} {job.requirements or ''}"
    
    # Perform matching
    match_result = resume_parser_service.match_skills_to_job(parsed_dict, job_description)
    relevant_experience = resume_parser_service.extract_relevant_experience(parsed_dict, job_description)
    relevant_projects = resume_parser_service.extract_relevant_projects(parsed_dict, job_description)
    
    return ResumeMatchResponse(
        matching_skills=match_result['matching_skills'],
        total_resume_skills=match_result['total_resume_skills'],
        matching_count=match_result['matching_count'],
        relevance_score=match_result['relevance_score'],
        relevant_experience=[WorkExperience(**exp) for exp in relevant_experience],
        relevant_projects=[Project(**proj) for proj in relevant_projects]
    )


# RAG Endpoints
@app.post("/cover-letters/generate-rag/{resume_id}/{job_id}", 
          response_model=RAGCoverLetterResponse,
          summary="Generate cover letter using RAG",
          description="Generate a cover letter using Retrieval-Augmented Generation for better quality")
async def generate_cover_letter_rag(
    resume_id: int,
    job_id: int,
    tone: str = "professional",
    additional_info: str = "",
    db: AsyncSession = Depends(get_db)
):
    """
    Generate cover letter using RAG approach - retrieves only relevant resume sections
    and uses focused context for better, more targeted generation.
    """
    rag_service = ResumeJobMatchingRAG(db)
    result = await rag_service.generate_cover_letter_with_rag(
        resume_id=resume_id,
        job_id=job_id,
        tone=tone,
        additional_info=additional_info
    )
    
    return RAGCoverLetterResponse(
        content=result['content'],
        matching_skills=result['matching_skills'],
        relevance_score=result['relevance_score'],
        relevant_sections_used=result['relevant_sections_used'],
        rag_method="resume_job_matching"
    )


@app.post("/recruiting/find-candidates",
          response_model=RecruitingRAGResponse,
          summary="Find best candidates using RAG",
          description="Search across all resumes to find best candidates for a job using RAG")
async def find_best_candidates(
    job_description: str,
    top_k: int = 5,
    db: AsyncSession = Depends(get_db)
):
    """
    Multi-resume RAG search - finds best candidates by searching all resumes
    and generating comprehensive analysis of matches.
    """
    rag_service = MultiResumeRAGSearch(db)
    result = await rag_service.find_best_candidates(
        job_description=job_description,
        top_k=top_k
    )
    
    # Extract job title from description (first line or up to 100 chars)
    job_title = job_description.split('\n')[0][:100]
    
    return RecruitingRAGResponse(
        candidates=[
            CandidateMatch(
                vector_db_id=c['vector_db_id'],
                similarity_score=c['similarity_score'],
                resume_preview=c['resume_preview'],
                filename=c['filename']
            ) for c in result['candidates']
        ],
        analysis=result['analysis'],
        total_candidates=len(result['candidates']),
        job_title=job_title,
        rag_method="multi_resume_search"
    )


@app.post("/jobs/recommend/{resume_id}",
          response_model=JobRecommendationResponse,
          summary="Get personalized job recommendations",
          description="Get personalized job recommendations for a resume using RAG")
async def recommend_jobs(
    resume_id: int,
    top_k: int = 5,
    db: AsyncSession = Depends(get_db)
):
    """
    Job search RAG - finds best job matches for a candidate and generates
    personalized recommendations with application tips.
    """
    rag_service = JobSearchRAG(db)
    result = await rag_service.recommend_jobs(
        resume_id=resume_id,
        top_k=top_k
    )
    
    return JobRecommendationResponse(
        jobs=[
            JobRecommendation(
                vector_db_id=j['vector_db_id'],
                similarity_score=j['similarity_score'],
                title=j['title'],
                company=j['company'],
                description_preview=j['description_preview'],
                matching_skills=j['matching_skills'],
                skill_match_count=len(j['matching_skills'])
            ) for j in result['jobs']
        ],
        recommendations=result['recommendations'],
        total_jobs=len(result['jobs']),
        candidate_name=result['candidate_name'],
        rag_method="job_search"
    )


@app.post("/resumes/{resume_id}/comprehensive-match/{job_id}",
          response_model=ComprehensiveMatchResponse,
          summary="Get comprehensive match analysis with RAG",
          description="Comprehensive matching analysis combining vector search and LLM analysis")
async def comprehensive_match(
    resume_id: int,
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Comprehensive match using RAG - combines structural matching with AI-generated
    analysis for deep insights into candidate-job fit.
    """
    rag_service = ResumeJobMatchingRAG(db)
    
    # Get resume and job
    resume_result = await db.execute(select(Resume).filter(Resume.id == resume_id))
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    job_result = await db.execute(select(Job).filter(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Get parsed data
    parsed_result = await db.execute(
        select(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id)
    )
    parsed = parsed_result.scalar_one_or_none()
    if not parsed:
        raise HTTPException(status_code=404, detail="Resume not parsed. Please parse resume first.")
    
    # Extract relevant sections
    parsed_dict = {
        'first_name': parsed.first_name,
        'last_name': parsed.last_name,
        'email': parsed.email,
        'phone': parsed.phone,
        'skills': parsed.skills or [],
        'work_experience': parsed.work_experience or [],
        'education': parsed.education or [],
        'projects': parsed.projects or []
    }
    
    job_description = f"{job.title} {job.description} {job.requirements or ''}"
    
    # Extract relevant sections
    relevant_experience = rag_service._extract_relevant_experience(parsed_dict, job_description)
    relevant_projects = rag_service._extract_relevant_projects(parsed_dict, job_description)
    matching_skills = rag_service._extract_relevant_skills(parsed_dict, job_description)
    
    # Calculate relevance score
    total_skills = len(parsed_dict.get('skills', []))
    relevance_score = len(matching_skills) / total_skills if total_skills > 0 else 0.0
    
    # Generate AI analysis
    context = f"""
Job: {job.title} at {job.company}
Requirements: {job.requirements or 'Not specified'}

Candidate: {parsed.first_name} {parsed.last_name}
Matching Skills: {', '.join(matching_skills)}
Relevant Experience: {len(relevant_experience)} positions
Relevant Projects: {len(relevant_projects)} projects
Skill Match Rate: {relevance_score:.1%}
"""
    
    prompt = f"""Based on this candidate-job match, provide a comprehensive analysis:

{context}

Provide analysis covering:
1. Overall fit assessment
2. Key strengths for this role
3. Potential gaps or areas for growth
4. Recommendation (strong fit / moderate fit / weak fit)
"""
    
    analysis = await rag_service._call_ollama(prompt)
    
    return ComprehensiveMatchResponse(
        relevance_score=relevance_score,
        matching_skills=matching_skills,
        analysis=analysis,
        relevant_experience_count=len(relevant_experience),
        relevant_projects_count=len(relevant_projects),
        rag_method="comprehensive_analysis"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
