# Resume Download Feature - Quick Reference

## Quick Start

### 1. List Resumes with Download Links

```python
list_resumes()
```

**Output:**

```
📋 Found 1 resume(s):

Resume ID: #1
📄 Filename: Parimala Ravali Mukkavilli - Aug 2025.pdf
📅 Uploaded: 2025-10-15T19:23:02.175308
💾 Size: 108,302 bytes
📝 Type: application/pdf
🔗 Download: http://localhost:8000/resumes/1/download  ← Click this!
```

### 2. Download Resume File

```python
download_resume(resume_id=1)
```

**Output:**

```
✅ Resume downloaded successfully!

Resume ID: #1
Filename: Parimala Ravali Mukkavilli - Aug 2025.pdf
Saved to: Parimala Ravali Mukkavilli - Aug 2025.pdf
Size: 108,302 bytes
```

### 3. Download to Specific Location

```python
download_resume(resume_id=1, save_path="/tmp/my_resumes")
```

## Direct API Access

### Using curl

```bash
# Download resume #1
curl -O http://localhost:8000/resumes/1/download

# Or specify output filename
curl -o my_resume.pdf http://localhost:8000/resumes/1/download
```

### Using wget

```bash
wget http://localhost:8000/resumes/1/download
```

### In Browser

Just paste this URL in your browser:

```
http://localhost:8000/resumes/1/download
```

## From Docker Container (OpenWebUI)

The download URL uses `host.docker.internal`:

```
http://host.docker.internal:8000/resumes/1/download
```

Click the link in OpenWebUI chat, and it will download automatically!

## Common Workflows

### Workflow 1: Review Resume Before Job Application

```
User: "Show me my resumes"
AI: list_resumes()
User: "Download resume #1"
AI: download_resume(1)
AI: "✅ Resume downloaded!"
```

### Workflow 2: Get Resume for External Use

```
User: "I need my resume file"
AI: list_resumes()
AI: "You can download it here: http://localhost:8000/resumes/1/download"
```

### Workflow 3: Verify Resume Content

```
User: "What's in my resume?"
AI: list_resumes()
User: "Download it so I can check"
AI: download_resume(1)
```

## Troubleshooting

### Error: Resume not found

```
Use list_resumes() to see available resume IDs
```

### Error: Permission denied

```
Check write permissions for the save directory
Use the download URL to download manually
```

### Error: Connection failed

```
Alternative: Click the download URL directly in your browser
http://localhost:8000/resumes/1/download
```

## Technical Details

- **File Format**: Original PDF or DOCX preserved
- **Filename**: Original filename maintained
- **Size Limit**: No limit (files are streamed)
- **Caching**: Browser caching enabled (ETag, Last-Modified headers)
- **Security**: Files stored with UUID names, no path traversal possible

## API Reference

### GET /resumes/{resume_id}/download

**Response Headers:**

```
Content-Type: application/pdf
Content-Disposition: attachment; filename="Resume.pdf"
Content-Length: 108302
Last-Modified: Wed, 15 Oct 2025 19:23:01 GMT
ETag: e14afc035e38ae170985236aaa3605b5
```

**Status Codes:**

- `200 OK`: File downloaded successfully
- `404 Not Found`: Resume or file not found
- `500 Internal Server Error`: Server error

## Examples

### Python Script

```python
import requests

# Download resume
url = "http://localhost:8000/resumes/1/download"
response = requests.get(url)

# Save to file
with open("my_resume.pdf", "wb") as f:
    f.write(response.content)

print(f"Downloaded {len(response.content)} bytes")
```

### JavaScript (Browser)

```javascript
// Download resume in browser
const downloadResume = async (resumeId) => {
  const url = `http://localhost:8000/resumes/${resumeId}/download`;
  const response = await fetch(url);
  const blob = await response.blob();

  // Create download link
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "resume.pdf";
  a.click();
};

downloadResume(1);
```

---

**Related Documentation:**

- [RESUME_DOWNLOAD.md](./RESUME_DOWNLOAD.md) - Full technical documentation
- [CHANGES.md](./CHANGES.md) - Recent changes and updates
- [API_REFERENCE.md](./API_REFERENCE.md) - Complete API documentation
