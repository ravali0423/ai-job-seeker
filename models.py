from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    upload_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    file_size = Column(Integer)
    file_type = Column(String)
    extracted_text = Column(Text)
    vector_db_id = Column(String, unique=True, index=True)
    
    # Relationships
    cover_letters = relationship("CoverLetter", back_populates="resume", cascade="all, delete-orphan")
    parsed_data = relationship("ParsedResumeData", back_populates="resume", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Resume(id={self.id}, filename={self.filename}, uploaded={self.upload_timestamp})>"


class ParsedResumeData(Base):
    __tablename__ = "parsed_resume_data"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False, unique=True)
    
    # Personal Information
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, index=True)
    phone = Column(String)
    location = Column(String)
    linkedin_url = Column(String)
    github_url = Column(String)
    portfolio_url = Column(String)
    
    # Professional Summary
    summary = Column(Text)
    
    # Skills - stored as JSON array
    technical_skills = Column(JSON)  # ["Python", "FastAPI", "Docker"]
    soft_skills = Column(JSON)  # ["Leadership", "Communication"]
    
    # Experience - stored as JSON array of objects
    work_experience = Column(JSON)  # [{"title": "...", "company": "...", "duration": "...", "description": "..."}]
    
    # Education - stored as JSON array of objects
    education = Column(JSON)  # [{"degree": "...", "school": "...", "year": "...", "gpa": "..."}]
    
    # Projects - stored as JSON array of objects
    projects = Column(JSON)  # [{"name": "...", "description": "...", "technologies": [...]}]
    
    # Certifications
    certifications = Column(JSON)  # ["AWS Certified", "Google Cloud Professional"]
    
    # Years of experience (calculated)
    years_of_experience = Column(Float)
    
    # Metadata
    parsed_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    parser_version = Column(String, default="1.0")
    
    # Relationship
    resume = relationship("Resume", back_populates="parsed_data")
    
    def __repr__(self):
        return f"<ParsedResumeData(resume_id={self.resume_id}, name={self.first_name} {self.last_name})>"


class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    company = Column(String, nullable=False, index=True)
    location = Column(String)
    job_type = Column(String)  # Full-time, Part-time, Contract, etc.
    salary_range = Column(String)
    description = Column(Text, nullable=False)
    requirements = Column(Text)
    url = Column(String)
    source = Column(String)  # LinkedIn, Indeed, Manual, etc.
    posted_date = Column(DateTime)
    created_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    vector_db_id = Column(String, unique=True, index=True)
    
    # Relationships
    cover_letters = relationship("CoverLetter", back_populates="job", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Job(id={self.id}, title={self.title}, company={self.company})>"


class CoverLetter(Base):
    __tablename__ = "cover_letters"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    content = Column(Text, nullable=False)
    generated_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    model_used = Column(String)  # Which AI model was used
    
    # Relationships
    resume = relationship("Resume", back_populates="cover_letters")
    job = relationship("Job", back_populates="cover_letters")
    
    def __repr__(self):
        return f"<CoverLetter(id={self.id}, resume_id={self.resume_id}, job_id={self.job_id})>"
