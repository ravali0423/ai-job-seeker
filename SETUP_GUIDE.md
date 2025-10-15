# Setup Guide - AI Job Seeker with Ollama & JSearch API

This guide will help you set up the AI Job Seeker API with Ollama for AI-powered cover letter generation and JSearch RapidAPI for real job searching.

## Prerequisites

1. **Python 3.10+**
2. **Ollama** (for AI cover letter generation)
3. **JSearch RapidAPI Key** (for job searching)

## Step 1: Install Ollama

### macOS

```bash
# Download and install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Or use Homebrew
brew install ollama
```

### Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Windows

Download from: https://ollama.com/download

## Step 2: Start Ollama and Download a Model

```bash
# Start Ollama server (if not already running)
ollama serve

# In another terminal, download a model
# Recommended models:
ollama pull llama2        # Good balance of speed and quality (4GB)
ollama pull mistral       # Fast and efficient (4GB)
ollama pull llama3        # Latest, most capable (4.7GB)
ollama pull phi           # Very fast, smaller (2.7GB)

# Verify the model is installed
ollama list
```

The Ollama server will run on `http://localhost:11434` by default.

## Step 3: Get JSearch RapidAPI Key

1. Go to https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
2. Sign up or log in
3. Subscribe to the API (free tier available)
4. Copy your API key

## Step 4: Set Up the Project

```bash
# Clone or navigate to your project
cd ai-job-seeker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 5: Configure Environment Variables

Copy the example environment file and update it:

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```env
DATABASE_URL=sqlite+aiosqlite:///./resumes.db
UPLOAD_DIR=./uploads
VECTOR_DB_DIR=./vector_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2  # or mistral, llama3, phi, etc.

# JSearch RapidAPI Configuration
JSEARCH_API_URL=https://jsearch.p.rapidapi.com/search
JSEARCH_API_KEY=your_actual_rapidapi_key_here
JSEARCH_API_HOST=jsearch.p.rapidapi.com
```

**Important**: Replace `your_actual_rapidapi_key_here` with your actual RapidAPI key!

## Step 6: Run the Application

```bash
# Make sure Ollama is running in another terminal
ollama serve

# Start the FastAPI server
uvicorn main:app --reload
```

The API will be available at:

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Step 7: Verify Setup

### Check Health Status

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "healthy",
  "database": "connected",
  "ollama": {
    "status": "online",
    "available_models": ["llama2:latest"],
    "current_model": "llama2",
    "model_available": true
  },
  "job_search_api": "configured"
}
```

### Check Ollama Status

```bash
curl http://localhost:8000/ollama/status
```

## Testing the Features

### 1. Test Job Search (with Real API)

```bash
curl -X POST "http://localhost:8000/jobs/search/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python developer",
    "location": "Remote",
    "n_results": 5
  }'
```

This will return real job listings from JSearch API!

### 2. Upload a Resume

```bash
curl -X POST "http://localhost:8000/upload-resume/" \
  -F "file=@/path/to/your/resume.pdf"
```

### 3. Save a Job

```bash
curl -X POST "http://localhost:8000/jobs/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "company": "Tech Corp",
    "description": "We are looking for an experienced Python developer...",
    "location": "Remote",
    "job_type": "Full-time",
    "salary_range": "$120,000 - $160,000"
  }'
```

### 4. Generate AI Cover Letter (with Ollama)

```bash
curl -X POST "http://localhost:8000/cover-letters/generate/" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_id": 1,
    "job_id": 1,
    "tone": "professional"
  }'
```

This will use Ollama to generate a personalized cover letter!

## Choosing the Right Ollama Model

| Model         | Size  | Speed     | Quality   | Best For              |
| ------------- | ----- | --------- | --------- | --------------------- |
| **llama2**    | 4GB   | Medium    | Good      | Balanced, general use |
| **mistral**   | 4GB   | Fast      | Good      | Quick generation      |
| **llama3**    | 4.7GB | Medium    | Excellent | Best quality          |
| **phi**       | 2.7GB | Very Fast | Decent    | Low resource systems  |
| **codellama** | 4GB   | Medium    | Good      | Tech-focused content  |

To change the model, update `OLLAMA_MODEL` in `.env` and restart the server.

## Troubleshooting

### Ollama Not Connecting

**Error**: "Cannot connect to Ollama"

**Solutions**:

1. Make sure Ollama is running: `ollama serve`
2. Check if Ollama is accessible: `curl http://localhost:11434/api/tags`
3. Verify the model is downloaded: `ollama list`
4. Check your `OLLAMA_BASE_URL` in `.env`

### JSearch API Errors

**Error**: "Error calling JSearch API"

**Solutions**:

1. Verify your API key is correct in `.env`
2. Check if you've exceeded your API quota
3. Ensure you're subscribed to the JSearch API on RapidAPI
4. The system will fall back to mock data if the API fails

### Cover Letter is Template-Based

If you see "This is a template cover letter" in the output:

1. Ollama is not running or not accessible
2. The specified model is not downloaded
3. Check logs for error messages

### Slow Cover Letter Generation

- Ollama generation can take 10-60 seconds depending on:
  - Model size (larger = slower but better)
  - Your hardware (CPU/GPU)
  - Resume and job description length
- Consider using a smaller model like `phi` for faster results

## Production Recommendations

1. **Use a GPU** - Ollama runs much faster with GPU acceleration
2. **Choose the right model** - Balance speed vs quality based on your needs
3. **Monitor API quotas** - JSearch has rate limits on free tier
4. **Add caching** - Cache job search results to reduce API calls
5. **Scale Ollama** - Run Ollama on a separate server for better performance
6. **Database** - Switch to PostgreSQL for production
7. **Add authentication** - Secure your API endpoints

## Advanced Configuration

### Running Ollama on a Different Server

If Ollama is running on a different machine:

```env
OLLAMA_BASE_URL=http://your-ollama-server:11434
```

### Using Multiple Models

You can switch models per request by modifying the cover letter generator service.

### Customizing Generation Parameters

Edit `services/cover_letter_generator.py` to adjust:

- `temperature` - Creativity (0.0-1.0)
- `top_p` - Sampling diversity
- `max_tokens` - Response length

## Support

- **Ollama Docs**: https://ollama.com/docs
- **JSearch API**: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
- **FastAPI Docs**: https://fastapi.tiangolo.com

## Next Steps

Once everything is working:

1. Try different Ollama models to find the best fit
2. Experiment with different tones (professional, enthusiastic, formal)
3. Integrate with OpenWebUI for a complete AI assistant
4. Explore the API documentation at http://localhost:8000/docs
