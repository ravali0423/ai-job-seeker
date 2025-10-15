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
