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
from models import Resume, Job, CoverLetter
from config import get_settings
from services.resume_processor import ResumeProcessor
from services.vector_db import VectorDBService
from services.job_search import JobSearchService
from services.cover_letter_generator import CoverLetterGenerator
from schemas import (
    JobCreate, JobResponse, JobListResponse,
    JobSearchRequest, JobSearchResponse, JobSearchResult,
    CoverLetterGenerateRequest, CoverLetterResponse, CoverLetterListResponse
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


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
