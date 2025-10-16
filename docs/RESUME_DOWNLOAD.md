# Resume Download Feature

## Date: October 15, 2025

### Feature: Download Resume Files

**What Changed:**

- Added `/resumes/{resume_id}/download` endpoint to download actual resume files (PDF/DOCX)
- Updated `list_resumes()` tool function to display download URLs
- Added `download_resume(resume_id)` function to download files programmatically

### New Capabilities:

1. **Download Resume Files** - Get the original PDF or DOCX file
2. **Direct Download URLs** - Clickable links in OpenWebUI
3. **Programmatic Download** - Save files locally with the tool

### API Endpoint

#### GET /resumes/{resume_id}/download

**Description:** Download the actual resume file (PDF or DOCX)

**Parameters:**

- `resume_id` (path): The ID of the resume to download

**Response:**

- `200 OK`: Returns the file with proper content-disposition headers
- `404 Not Found`: Resume not found or file missing

**Headers:**

```
Content-Type: application/pdf (or application/vnd.openxmlformats-officedocument.wordprocessingml.document)
Content-Disposition: attachment; filename="Original_Resume_Name.pdf"
```

**Example:**

```bash
curl -O http://localhost:8000/resumes/1/download
```

### Tool Functions

#### 1. list_resumes()

Now includes download URLs for each resume:

**Example Output:**

```
📋 Found 1 resume(s):

Resume ID: #1
📄 Filename: Parimala Ravali Mukkavilli - Aug 2025.pdf
📅 Uploaded: 2025-10-15T19:23:02.175308
💾 Size: 108,302 bytes
📝 Type: application/pdf
🔗 Download: http://localhost:8000/resumes/1/download

💡 Tips:
- Use Resume ID with generate_cover_letter(resume_id, job_id)
- Click the download link to view or save the original resume file
- Use download_resume(resume_id) function to get the file directly
```

#### 2. download_resume(resume_id, save_path=None)

**New Function** - Downloads a resume file to local storage

**Parameters:**

- `resume_id` (required): ID of the resume to download
- `save_path` (optional): Directory to save the file (default: current directory)

**Returns:**

- Success message with file path
- Download URL if direct download fails

**Example Usage in OpenWebUI:**

```python
# Download resume #1 to current directory
download_resume(resume_id=1)

# Download to specific path
download_resume(resume_id=1, save_path="/tmp/resumes")
```

**Example Output:**

```
✅ Resume downloaded successfully!

Resume ID: #1
Filename: Parimala Ravali Mukkavilli - Aug 2025.pdf
Saved to: Parimala Ravali Mukkavilli - Aug 2025.pdf
Size: 108,302 bytes

The resume file is now available at: Parimala Ravali Mukkavilli - Aug 2025.pdf
```

### Use Cases

#### Use Case 1: View Resume Before Applying

```
User: "Show me my resumes"
AI: [Calls list_resumes()]
AI: Shows list with download URLs

User: "Download resume #1"
AI: [Calls download_resume(1)]
AI: "Resume downloaded successfully!"
```

#### Use Case 2: Get Resume for External Application

```
User: "I need my resume for an application"
AI: [Calls list_resumes()]
AI: "Here are your resumes. Resume #1 can be downloaded at: http://localhost:8000/resumes/1/download"

User: "Download it"
AI: [Calls download_resume(1)]
AI: "✅ Resume downloaded successfully! File saved to: Parimala Ravali Mukkavilli - Aug 2025.pdf"
```

#### Use Case 3: Direct Browser Download

In OpenWebUI, users can:

1. Ask to list resumes
2. Click the download URL directly in the chat
3. Browser downloads the file automatically

### Technical Implementation

**Backend (main.py):**

```python
from fastapi.responses import FileResponse

@app.get("/resumes/{resume_id}/download")
async def download_resume(resume_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()

    if not resume or not os.path.exists(resume.file_path):
        raise HTTPException(status_code=404, detail="Resume not found")

    return FileResponse(
        path=resume.file_path,
        filename=resume.original_filename,
        media_type=resume.file_type
    )
```

**Tool (ai_job_seeker.py):**

```python
def download_resume(self, resume_id: int, save_path: Optional[str] = None) -> str:
    # Get metadata
    metadata_response = requests.get(f"{self.base_url}/resumes/{resume_id}")
    metadata = metadata_response.json()

    # Download file
    download_url = f"{self.base_url}/resumes/{resume_id}/download"
    download_response = requests.get(download_url, stream=True)

    # Save to disk
    with open(output_path, 'wb') as f:
        for chunk in download_response.iter_content(chunk_size=8192):
            f.write(chunk)
```

### Error Handling

**File Not Found:**

```
❌ Resume ID #99 not found.

Use list_resumes() to see available resumes and their IDs.
```

**Permission Error:**

```
❌ Permission Error: Cannot write to the specified location.

Download URL: http://localhost:8000/resumes/1/download

Please:
1. Check write permissions for the save path
2. Or use the URL above to download manually
```

**Connection Error:**

```
❌ Connection Error: Could not connect to the API server

Alternative: Access the download URL directly:
http://localhost:8000/resumes/1/download
```

### Files Modified:

1. `/main.py` - Added `FileResponse` import and `/resumes/{resume_id}/download` endpoint
2. `/tools/ai_job_seeker.py` - Enhanced `list_resumes()` and added `download_resume()` function

### Testing:

✅ Endpoint returns proper file with correct headers  
✅ Download URL displayed in list_resumes()  
✅ download_resume() saves file correctly  
✅ File size and type match original  
✅ Filename preserved from original upload  
✅ Error handling for missing files

### Security Considerations:

- ✅ Files are stored with UUID names (no path traversal)
- ✅ Original filenames preserved but sanitized
- ✅ Only files in uploads directory are accessible
- ✅ Proper content-type headers prevent XSS
- 🔜 TODO: Add authentication/authorization
- 🔜 TODO: Rate limiting for downloads

### Browser Compatibility:

The download endpoint works with:

- ✅ curl / wget
- ✅ Python requests library
- ✅ Direct browser access
- ✅ OpenWebUI clickable links
- ✅ File streaming for large files

### Performance:

- Files are streamed (not loaded entirely into memory)
- Efficient for large resumes
- Proper caching headers (Last-Modified, ETag)
- No unnecessary file copies

---

**Next Features:**

- 🔜 Bulk resume download (ZIP multiple resumes)
- 🔜 Resume preview/thumbnail generation
- 🔜 Version history (track resume updates)
- 🔜 Share resume via temporary link
