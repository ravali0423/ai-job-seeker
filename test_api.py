import requests
import json

BASE_URL = "http://localhost:8000"


def test_upload_resume(file_path: str):
    """Test uploading a resume"""
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/upload-resume/", files=files)
    
    print("Upload Resume Response:")
    print(json.dumps(response.json(), indent=2))
    print("\n")
    return response.json()


def test_list_resumes():
    """Test listing all resumes"""
    response = requests.get(f"{BASE_URL}/resumes/")
    print("List Resumes Response:")
    print(json.dumps(response.json(), indent=2))
    print("\n")
    return response.json()


def test_get_resume(resume_id: int):
    """Test getting a specific resume"""
    response = requests.get(f"{BASE_URL}/resumes/{resume_id}")
    print(f"Get Resume {resume_id} Response:")
    print(json.dumps(response.json(), indent=2))
    print("\n")
    return response.json()


def test_search_resumes(query: str, n_results: int = 5):
    """Test searching resumes"""
    params = {"query": query, "n_results": n_results}
    response = requests.post(f"{BASE_URL}/search-resumes/", params=params)
    print(f"Search Resumes '{query}' Response:")
    print(json.dumps(response.json(), indent=2))
    print("\n")
    return response.json()


if __name__ == "__main__":
    print("Testing AI Job Seeker API\n")
    print("=" * 50)
    
    # Test uploading a resume (replace with actual file path)
    # upload_result = test_upload_resume("path/to/your/resume.pdf")
    
    # Test listing resumes
    list_result = test_list_resumes()
    
    # Test getting a specific resume (if you have uploaded one)
    # if list_result.get('resumes'):
    #     resume_id = list_result['resumes'][0]['id']
    #     test_get_resume(resume_id)
    
    # Test searching resumes
    # test_search_resumes("python developer", n_results=3)
    
    print("=" * 50)
    print("All tests completed!")
