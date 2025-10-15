from sqlalchemy import Column, Integer, String, DateTime, Text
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
    
    def __repr__(self):
        return f"<Resume(id={self.id}, filename={self.filename}, uploaded={self.upload_timestamp})>"
