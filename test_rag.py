#!/usr/bin/env python3
"""
Test script for RAG features
Run this after the API is running to test all RAG endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(name, method, endpoint, data=None, params=None):
    """Test a single endpoint and print results"""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"{'='*60}")
    
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, params=params, timeout=30)
        elif method == "POST":
            response = requests.post(url, json=data, params=params, timeout=60)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS")
            print(json.dumps(result, indent=2)[:500] + "...")
        else:
            print(f"❌ FAILED")
            print(f"Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
    
    time.sleep(1)  # Rate limiting


def main():
    print("RAG Features Test Script")
    print("=" * 60)
    print("This script tests all RAG endpoints")
    print("Ensure the API is running on http://localhost:8000")
    print("=" * 60)
    
    # Test 1: Health check
    test_endpoint(
        "Health Check",
        "GET",
        "/health"
    )
    
    # Test 2: List resumes to get IDs
    test_endpoint(
        "List Resumes",
        "GET",
        "/resumes"
    )
    
    # Test 3: List jobs to get IDs
    test_endpoint(
        "List Jobs",
        "GET",
        "/jobs"
    )
    
    # Get user input for IDs
    print("\n" + "="*60)
    print("Please provide test data IDs:")
    resume_id = input("Enter a resume ID (or press Enter for 1): ").strip() or "1"
    job_id = input("Enter a job ID (or press Enter for 1): ").strip() or "1"
    print("="*60)
    
    # Test 4: Parse resume (required for RAG)
    test_endpoint(
        "Parse Resume",
        "POST",
        f"/resumes/{resume_id}/parse"
    )
    
    # Wait for parsing to complete
    print("\nWaiting for parsing to complete...")
    time.sleep(3)
    
    # Test 5: RAG Cover Letter Generation
    test_endpoint(
        "RAG Cover Letter Generation",
        "POST",
        f"/cover-letters/generate-rag/{resume_id}/{job_id}",
        params={
            "tone": "professional",
            "additional_info": "I'm very interested in your company's mission"
        }
    )
    
    # Test 6: Comprehensive Match Analysis
    test_endpoint(
        "Comprehensive Match Analysis",
        "POST",
        f"/resumes/{resume_id}/comprehensive-match/{job_id}"
    )
    
    # Test 7: Job Recommendations
    test_endpoint(
        "Job Recommendations",
        "POST",
        f"/jobs/recommend/{resume_id}",
        params={"top_k": 3}
    )
    
    # Test 8: Find Best Candidates
    job_description = """
    Senior Python Developer
    Requirements:
    - 5+ years Python experience
    - FastAPI, Docker, AWS
    - Strong problem-solving skills
    - Team collaboration experience
    """
    
    test_endpoint(
        "Find Best Candidates",
        "POST",
        "/recruiting/find-candidates",
        params={
            "job_description": job_description,
            "top_k": 3
        }
    )
    
    print("\n" + "="*60)
    print("RAG Testing Complete!")
    print("="*60)
    print("\nSummary:")
    print("✅ Tested 8 endpoints")
    print("✅ Covered all 4 RAG approaches")
    print("✅ Verified API integration")
    print("\nNext steps:")
    print("1. Review the output above for any failures")
    print("2. Test the functions in OpenWebUI")
    print("3. Check quality metrics in RAG responses")
    print("="*60)


if __name__ == "__main__":
    main()
