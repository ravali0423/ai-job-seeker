#!/usr/bin/env python3
"""
Test script for the AI Job Seeker Tool
This script tests the tool functions to ensure they work correctly
"""

import sys
import os

# Add parent directory to path to import the tool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_job_seeker import Tools

def main():
    print("🧪 Testing AI Job Seeker Tool")
    print("=" * 60)
    
    # Initialize the tool
    tools = Tools()
    print(f"✓ Tool initialized with base URL: {tools.base_url}\n")
    
    # Test 1: List resumes
    print("Test 1: Listing resumes...")
    print("-" * 60)
    result = tools.list_resumes()
    print(result)
    print()
    
    # Test 2: List jobs
    print("Test 2: Listing saved jobs...")
    print("-" * 60)
    result = tools.list_jobs()
    print(result)
    print()
    
    # Test 3: Search jobs
    print("Test 3: Searching for Python developer jobs...")
    print("-" * 60)
    result = tools.search_jobs(
        query="Python developer",
        location="Remote",
        n_results=3
    )
    print(result)
    print()
    
    # Test 4: List cover letters
    print("Test 4: Listing cover letters...")
    print("-" * 60)
    result = tools.list_cover_letters()
    print(result)
    print()
    
    print("=" * 60)
    print("✅ All tests completed!")
    print()
    print("📝 Next steps:")
    print("  1. Upload a resume using: tools.upload_resume('/path/to/resume.pdf')")
    print("  2. Search and save jobs")
    print("  3. Generate cover letters")
    print()
    print("💡 Make sure the API server is running:")
    print("   cd .. && uvicorn main:app --reload")

if __name__ == "__main__":
    main()
