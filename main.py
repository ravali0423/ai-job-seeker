from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os
import shutil
from datetime import datetime
import uuid

from database import get_db, init_db
from models import Resume
from config import get_settings
from services.resume_processor import ResumeProcessor
from services.vector_db import VectorDBService

app = FastAPI(
    title="AI Job Seeker - Resume Upload API",
    description="Upload resumes and create vector embeddings for intelligent search",
    version="1.0.0"
)

settings = get_settings()
vector_db = VectorDBService()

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
        "message": "AI Job Seeker Resume Upload API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload-resume/",
            "list": "/resumes/",
            "get": "/resumes/{resume_id}",
            "search": "/search-resumes/"
        }
    }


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


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
