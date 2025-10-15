#!/usr/bin/env python3
"""
Test script for resume download functionality
"""

import sys
sys.path.insert(0, '/Users/rmukkavilli/github/ai-job-seeker/tools')

from ai_job_seeker import Tools

def test_download():
    print("Testing AI Job Seeker Resume Download")
    print("=" * 50)
    
    tools = Tools()
    
    # Test 1: List resumes with download URLs
    print("\n1. Listing resumes with download URLs...")
    print("-" * 50)
    result = tools.list_resumes()
    print(result)
    
    # Test 2: Download resume function (will fail if file can't be saved)
    print("\n2. Testing download_resume function...")
    print("-" * 50)
    result = tools.download_resume(resume_id=1)
    print(result)

if __name__ == "__main__":
    test_download()
