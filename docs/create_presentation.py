#!/usr/bin/env python3
"""
Generate AI Job Seeker Platform Presentation
Creates a comprehensive PowerPoint presentation covering all aspects of the platform
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Define color scheme
    TITLE_COLOR = RGBColor(31, 78, 121)  # Dark Blue
    ACCENT_COLOR = RGBColor(68, 114, 196)  # Blue
    TEXT_COLOR = RGBColor(51, 51, 51)  # Dark Gray
    
    def add_title_slide(title, subtitle):
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
        
        # Add title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_p = title_frame.paragraphs[0]
        title_p.font.size = Pt(44)
        title_p.font.bold = True
        title_p.font.color.rgb = TITLE_COLOR
        title_p.alignment = PP_ALIGN.CENTER
        
        # Add subtitle
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(9), Inches(1.5))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = subtitle
        subtitle_p = subtitle_frame.paragraphs[0]
        subtitle_p.font.size = Pt(24)
        subtitle_p.font.color.rgb = ACCENT_COLOR
        subtitle_p.alignment = PP_ALIGN.CENTER
        
        return slide
    
    def add_content_slide(title, content_items):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        
        # Add title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_p = title_frame.paragraphs[0]
        title_p.font.size = Pt(32)
        title_p.font.bold = True
        title_p.font.color.rgb = TITLE_COLOR
        
        # Add content
        content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(5.5))
        text_frame = content_box.text_frame
        text_frame.word_wrap = True
        
        for item in content_items:
            p = text_frame.add_paragraph()
            p.text = item
            p.font.size = Pt(14)
            p.font.color.rgb = TEXT_COLOR
            p.level = 0
            p.space_after = Pt(10)
        
        return slide
    
    # Slide 1: Title Slide
    add_title_slide(
        "AI Job Seeker Platform",
        "Complete Job Application Suite with RAG Enhancement\nVersion 3.0.0"
    )
    
    # Slide 2: Overview
    add_content_slide(
        "Platform Overview",
        [
            "🎯 Complete end-to-end job application platform",
            "📊 22 RESTful API Endpoints",
            "🛠️ 17 OpenWebUI Tool Functions",
            "🤖 3 RAG (Retrieval-Augmented Generation) Approaches",
            "🐳 Full Docker Deployment Ready",
            "",
            "Tech Stack:",
            "• FastAPI - High-performance backend",
            "• OpenWebUI - Modern chat interface",
            "• ChromaDB - Vector storage & similarity search",
            "• Ollama - Local LLM for AI generation",
            "• SQLAlchemy - Database management",
            "• JSearch API - Real-time job search"
        ]
    )
    
    # Slide 3: Platform Architecture
    add_content_slide(
        "Platform Architecture",
        [
            "Multi-Layer Architecture:",
            "",
            "1️⃣ OpenWebUI (Port 3000) - User Interface Layer",
            "   • Natural language chat interface",
            "   • 17 custom tools integrated",
            "   • File upload & management",
            "",
            "2️⃣ FastAPI Backend (Port 8000) - Business Logic Layer",
            "   • 22 REST API endpoints",
            "   • Request orchestration & validation",
            "   • RAG implementation",
            "",
            "3️⃣ Data & AI Layer",
            "   • Ollama (Port 11434) - LLM text generation",
            "   • ChromaDB - Vector embeddings & search",
            "   • SQLAlchemy - Structured data storage",
            "   • JSearch API - External job search"
        ]
    )
    
    # Slide 4: OpenWebUI Integration
    add_content_slide(
        "OpenWebUI - The User Experience Layer",
        [
            "What is OpenWebUI?",
            "• Modern, intuitive chat interface for AI interactions",
            "• Built-in tool/function calling system",
            "• File upload and management capabilities",
            "• Multi-user support with authentication",
            "• Conversation history & state persistence",
            "",
            "Integration Benefits:",
            "✅ Natural Language Interface - No API knowledge needed",
            "✅ Tool Auto-Discovery - All 17 functions available in chat",
            "✅ Context Awareness - Maintains conversation state",
            "✅ User-Friendly - Zero technical knowledge required",
            "✅ Rich Formatting - Markdown support for results",
            "",
            "Access: http://localhost:3000"
        ]
    )
    
    # Slide 5: Core Features
    add_content_slide(
        "Core Features & Capabilities",
        [
            "📄 Resume Management",
            "• Upload PDF/DOCX files • Text extraction & parsing",
            "• Structured data extraction • Vector embeddings for search",
            "",
            "💼 Job Search & Management",
            "• Real-time job search via JSearch API • Auto-save with embeddings",
            "• Semantic job matching • Personalized recommendations",
            "",
            "🤖 AI-Powered Generation",
            "• Standard & RAG-enhanced cover letters",
            "• Resume-job matching analysis • Candidate ranking",
            "• Comprehensive fit analysis",
            "",
            "🔍 Data Intelligence",
            "• Semantic search across resumes • Skills extraction & matching",
            "• Experience relevance scoring • Project-job alignment"
        ]
    )
    
    # Slide 6: RAG Implementation
    add_content_slide(
        "RAG Implementation - The Game Changer",
        [
            "Why RAG?",
            "• 40-60% more relevant content vs standard generation",
            "• Focused context using only relevant sections",
            "• Higher quality outputs with targeted information",
            "",
            "Three RAG Approaches:",
            "",
            "1️⃣ Resume-Job Matching RAG",
            "   Quality cover letters using targeted resume data",
            "",
            "2️⃣ Multi-Resume RAG Search (Recruiting)",
            "   Find best candidates across all resumes",
            "",
            "3️⃣ Job Search RAG (Job Seeker)",
            "   Personalized job recommendations with AI tips",
            "",
            "Quality Metrics: Relevance Score, Matching Skills, Sections Used"
        ]
    )
    
    # Slide 7: API Endpoints
    add_content_slide(
        "22 RESTful API Endpoints",
        [
            "Resume Endpoints (9):",
            "• POST /upload-resume/ - Upload & vectorize",
            "• GET /resumes/ - List all | GET /resumes/{id} - Get details",
            "• POST /search-resumes/ - Semantic search",
            "• POST /resumes/{id}/parse - AI parsing",
            "• POST /resumes/{id}/match-job/{job_id} - Match analysis",
            "",
            "Job Endpoints (5):",
            "• POST /jobs/search/ - Search & auto-save",
            "• GET /jobs/ - List all | GET /jobs/{id} - Details",
            "• POST /jobs/recommend/{resume_id} - RAG recommendations",
            "",
            "Cover Letter Endpoints (4):",
            "• POST /cover-letters/generate/ - Standard generation",
            "• POST /cover-letters/generate-rag/{resume_id}/{job_id} - RAG",
            "",
            "RAG/Recruiting (1) + System (3)"
        ]
    )
    
    # Slide 8: OpenWebUI Tools
    add_content_slide(
        "17 OpenWebUI Tool Functions",
        [
            "Resume Management (5):",
            "upload_resume() • list_resumes() • download_resume()",
            "search_resumes() • parse_resume()",
            "",
            "Job Management (4):",
            "search_jobs() • save_job() • list_jobs() • match_resume_to_job()",
            "",
            "Cover Letter Generation (4):",
            "generate_cover_letter() • generate_cover_letter_rag() ⭐",
            "list_cover_letters() • get_cover_letter()",
            "",
            "RAG-Enhanced Intelligence (4) 🚀:",
            "• generate_cover_letter_rag() - Better quality with metrics",
            "• find_best_candidates() - Recruiting tool",
            "• recommend_jobs() - Personalized matches + tips",
            "• comprehensive_match_analysis() - Deep insights"
        ]
    )
    
    # Slide 9: External Integrations
    add_content_slide(
        "External Integrations",
        [
            "1️⃣ Ollama (Local LLM) 🤖",
            "• Purpose: AI text generation",
            "• Models: llama3.2, deepseek-r1:8b",
            "• Use: Cover letters, parsing, analysis, recommendations",
            "",
            "2️⃣ JSearch RapidAPI 🔍",
            "• Purpose: Real-time job search",
            "• Features: Job listings, auto-save, vector embeddings",
            "",
            "3️⃣ Sentence Transformers 📊",
            "• Model: all-MiniLM-L6-v2",
            "• Purpose: Text embeddings for semantic search",
            "",
            "4️⃣ ChromaDB 💾",
            "• Purpose: Vector storage & similarity search",
            "• Collections: resumes, jobs"
        ]
    )
    
    # Slide 10: Docker Deployment
    add_content_slide(
        "Docker Deployment Architecture",
        [
            "Unified Docker Setup (docker-compose.unified.yml):",
            "",
            "Services:",
            "🌐 open-webui (Port 3000) - Chat interface",
            "🚀 ai-job-seeker-api (Port 8000) - FastAPI backend",
            "",
            "Shared Volumes:",
            "📁 shared-uploads/ - Resume files (both services)",
            "📁 shared-vector-db/ - ChromaDB embeddings (both services)",
            "📁 shared-data/ - SQLite database",
            "📁 open-webui-data/ - User data",
            "",
            "Key Benefits:",
            "✅ One command deployment: docker-compose up -d",
            "✅ Shared file access between services",
            "✅ Internal networking • Auto-restart • Health checks"
        ]
    )
    
    # Slide 11: User Journey
    add_content_slide(
        "Complete User Journey (OpenWebUI)",
        [
            "Step 1: User opens OpenWebUI → Creates account/logs in",
            "",
            "Step 2: Upload Resume",
            'User: "Upload my resume" → File uploaded → Vectorized',
            "",
            "Step 3: Parse Resume",
            'User: "Parse my resume" → AI extracts skills, experience',
            "",
            "Step 4: Search Jobs",
            'User: "Find Python jobs in Seattle" → Jobs auto-saved',
            "",
            "Step 5: Match Analysis",
            'User: "How well do I match job #3?" → 78% match shown',
            "",
            "Step 6: Generate Cover Letter",
            'User: "Create cover letter for job #3" → RAG-enhanced letter',
            "",
            "Step 7: Get Recommendations",
            'User: "What other jobs fit me?" → 5 personalized matches',
            "",
            "✨ No Code Required! Everything through natural conversation"
        ]
    )
    
    # Slide 12: Data Flow
    add_content_slide(
        "Data Flow & Processing Pipeline",
        [
            "1️⃣ Resume Upload & Processing:",
            "Upload → Extract Text → Generate Embeddings → Store (ChromaDB + SQLite)",
            "",
            "2️⃣ Resume Parsing:",
            "Resume → AI (Ollama) or Regex → Extract structured data → Store",
            "",
            "3️⃣ Job Search & Save:",
            "Query → JSearch API → Check Duplicates → Embeddings → Store",
            "",
            "4️⃣ RAG Cover Letter Generation:",
            "Resume + Job → Match Skills → Extract Relevant Sections",
            "→ Build Context → Ollama Generation → Quality Metrics",
            "",
            "5️⃣ Semantic Search:",
            "Query → Generate Embedding → ChromaDB Search",
            "→ Rank by Similarity → Return Results"
        ]
    )
    
    # Slide 13: Key Achievements
    add_content_slide(
        "Key Achievements & Metrics",
        [
            "Current Achievements ✅",
            "✓ 22 RESTful API endpoints with full CRUD operations",
            "✓ 17 OpenWebUI functions for natural language interaction",
            "✓ 3 RAG implementations for superior quality (40-60% better)",
            "✓ Full Docker deployment with one command",
            "✓ Real-time job search integration via JSearch API",
            "✓ AI-powered parsing with Ollama",
            "✓ Semantic search across all resumes and jobs",
            "✓ Comprehensive documentation (8+ guides)",
            "",
            "Performance Metrics 📊",
            "• Resume parsing: ~5-10 seconds",
            "• Cover letter generation: ~10-15 seconds",
            "• Semantic search: <1 second",
            "• RAG enhancement: 40-60% better relevance"
        ]
    )
    
    # Slide 14: Future Roadmap
    add_content_slide(
        "Future Enhancements & Roadmap",
        [
            "Planned Features 🚀",
            "1. Multi-Job Strategy - Batch cover letter generation",
            "2. Resume Optimization - ATS compatibility suggestions",
            "3. Interview Prep - AI-generated questions & tips",
            "4. Career Path Analysis - Progression recommendations",
            "5. Performance Tracking - Application success analytics",
            "6. A/B Testing - Optimize cover letter approaches",
            "7. Authentication - JWT/OAuth integration",
            "8. PostgreSQL - Production database migration",
            "",
            "Technical Improvements 🔧",
            "• Add rate limiting & caching (Redis)",
            "• Implement monitoring (Sentry/DataDog)",
            "• Kubernetes deployment for scalability",
            "• CI/CD pipeline automation",
            "• Enhanced error handling & logging"
        ]
    )
    
    # Slide 15: Access & Resources
    add_content_slide(
        "Access Points & Resources",
        [
            "🌐 Access URLs:",
            "• OpenWebUI: http://localhost:3000",
            "• FastAPI Backend: http://localhost:8000",
            "• API Documentation: http://localhost:8000/docs",
            "• Ollama Service: http://localhost:11434",
            "",
            "📚 Documentation:",
            "• README.md - Project overview",
            "• API_REFERENCE.md - Complete API documentation",
            "• QUICKSTART.md - Getting started guide",
            "• DOCKER_SETUP.md - Docker deployment",
            "• RAG_FEATURES.md - RAG implementation details",
            "• OPENWEBUI_INTEGRATION.md - OpenWebUI setup",
            "",
            "🚀 Quick Start:",
            "docker-compose -f docker-compose.unified.yml up -d",
            "",
            "📧 GitHub: github.com/ai-job-seeker"
        ]
    )
    
    # Save presentation
    prs.save('AI_Job_Seeker_Presentation.pptx')
    print("✅ Presentation created successfully: AI_Job_Seeker_Presentation.pptx")

if __name__ == "__main__":
    create_presentation()
