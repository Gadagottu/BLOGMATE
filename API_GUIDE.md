# BlogBoard API - Complete Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install FastAPI and dependencies
pip install -r backend/requirements.txt
```

### 2. Start the Server

**Windows:**
```cmd
start_api.bat
```

**Linux/Mac:**
```bash
chmod +x start_api.sh
./start_api.sh
```

**Or manually:**
```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access the API

- **API Base URL**: http://localhost:8000
- **Interactive Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc

---

## 📚 API Endpoints

### Health & Metadata

#### `GET /` - Root Health Check
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "status": "healthy",
  "service": "BlogBoard API",
  "version": "1.0.0"
}
```

#### `GET /health` - Detailed Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "blog_service": "operational",
    "generation_service": "operational"
  }
}
```

#### `GET /domains` - Get Available Domains
```bash
curl http://localhost:8000/domains
```

**Response:**
```json
{
  "domains": [
    {"id": "ml", "label": "Machine Learning", "shortLabel": "ML"},
    {"id": "dl", "label": "Deep Learning", "shortLabel": "DL"},
    {"id": "nlp", "label": "Natural Language Processing", "shortLabel": "NLP"},
    {"id": "cv", "label": "Computer Vision", "shortLabel": "CV"},
    {"id": "genai", "label": "Generative AI", "shortLabel": "Gen AI"},
    {"id": "statistics", "label": "Statistics for AI", "shortLabel": "Stats"},
    {"id": "ainews", "label": "AI News", "shortLabel": "AI News"}
  ]
}
```

#### `GET /stats` - Get System Statistics
```bash
curl http://localhost:8000/stats
```

**Response:**
```json
{
  "total_articles": 25,
  "by_domain": {
    "ml": 8,
    "dl": 5,
    "nlp": 4,
    "cv": 3,
    "genai": 3,
    "statistics": 1,
    "ainews": 1
  },
  "latest_article": {
    "id": "blogs/ml/neural-networks.md",
    "title": "Neural Networks Explained",
    "date": "2026-04-24"
  }
}
```

---

### Blog Generation

#### `POST /generate` - Generate New Blog Article

**Request:**
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Transformer Architecture Deep Dive",
    "domain": "dl",
    "subtopics": "attention mechanism, positional encoding, multi-head attention",
    "dry_run": false
  }'
```

**Request Body Schema:**
```json
{
  "topic": "string (required, min 3 chars)",
  "domain": "string (required, one of: ml, dl, nlp, cv, genai, statistics, ainews)",
  "subtopics": "string (optional)",
  "dry_run": "boolean (optional, default: false)"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Blog article generated successfully",
  "article": {
    "domain": "dl",
    "topic": "Transformer Architecture Deep Dive",
    "title": "Understanding Transformer Architecture",
    "description": "A comprehensive guide to transformer models...",
    "slug": "understanding-transformer-architecture",
    "date": "2026-04-24",
    "read_time": "8 min",
    "md_path": "local://blogs/dl/understanding-transformer-architecture.md",
    "subtopics": "attention mechanism, positional encoding, multi-head attention"
  }
}
```

**Error Response (400/500):**
```json
{
  "success": false,
  "error": "Invalid domain. Must be one of: ml, dl, nlp, cv, genai, statistics, ainews",
  "status_code": 400
}
```

**Notes:**
- Generation typically takes 30-60 seconds
- Uses your Groq API key (consumes credits)
- Set `dry_run: true` to test without LLM calls
- The existing LangGraph workflow handles all generation logic

---

### Blog Retrieval

#### `GET /blogs` - Get All Blogs

**Basic Request:**
```bash
curl http://localhost:8000/blogs
```

**With Filters:**
```bash
# Filter by domain
curl "http://localhost:8000/blogs?domain=ml"

# Limit results
curl "http://localhost:8000/blogs?limit=10"

# Sort order
curl "http://localhost:8000/blogs?sort=oldest"

# Combined
curl "http://localhost:8000/blogs?domain=ml&limit=5&sort=newest"
```

**Query Parameters:**
- `domain` (optional): Filter by domain (ml, dl, nlp, cv, genai, statistics, ainews)
- `limit` (optional): Maximum number of results
- `sort` (optional): Sort order - "newest" (default) or "oldest"

**Response:**
```json
{
  "total": 15,
  "blogs": [
    {
      "id": "blogs/ml/neural-networks.md",
      "category": "ml",
      "topic": "Neural Networks",
      "subtopics": "backpropagation, activation functions",
      "title": "Understanding Neural Networks",
      "description": "A comprehensive guide to neural networks...",
      "date": "2026-04-24",
      "tags": ["ml"],
      "readTime": "5 min",
      "file": "blogs/ml/neural-networks.md"
    }
  ]
}
```

#### `GET /blogs/{domain}` - Get Blogs by Domain

```bash
curl http://localhost:8000/blogs/ml
curl "http://localhost:8000/blogs/dl?limit=5&sort=newest"
```

**Response:** Same format as `/blogs`

#### `GET /blog/{domain}/{slug}` - Get Single Blog with Content

```bash
curl http://localhost:8000/blog/ml/neural-networks-explained
```

**Response:**
```json
{
  "metadata": {
    "id": "blogs/ml/neural-networks-explained.md",
    "category": "ml",
    "title": "Neural Networks Explained",
    "description": "...",
    "date": "2026-04-24",
    "tags": ["ml"],
    "readTime": "5 min"
  },
  "content": "# Neural Networks Explained\n\nNeural networks are...\n\n## Architecture\n\n..."
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Article not found: ml/invalid-slug",
  "status_code": 404
}
```

---

## 🔧 Integration Examples

### JavaScript/React

```javascript
// Generate blog
async function generateBlog(topic, domain, subtopics = null) {
  const response = await fetch('http://localhost:8000/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic, domain, subtopics, dry_run: false })
  });
  
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  
  return await response.json();
}

// Get all blogs
async function getAllBlogs(domain = null, limit = null) {
  const params = new URLSearchParams();
  if (domain) params.append('domain', domain);
  if (limit) params.append('limit', limit);
  
  const response = await fetch(`http://localhost:8000/blogs?${params}`);
  return await response.json();
}

// Get single blog
async function getBlog(domain, slug) {
  const response = await fetch(`http://localhost:8000/blog/${domain}/${slug}`);
  
  if (!response.ok) {
    throw new Error('Blog not found');
  }
  
  return await response.json();
}

// Usage
try {
  const result = await generateBlog('Deep Learning Basics', 'dl');
  console.log('Generated:', result.article.title);
  
  const blogs = await getAllBlogs('ml', 10);
  console.log(`Found ${blogs.total} ML blogs`);
  
  const blog = await getBlog('ml', 'deep-learning-basics');
  console.log('Content:', blog.content);
} catch (error) {
  console.error('Error:', error);
}
```

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

# Generate blog
def generate_blog(topic, domain, subtopics=None, dry_run=False):
    response = requests.post(
        f"{BASE_URL}/generate",
        json={
            "topic": topic,
            "domain": domain,
            "subtopics": subtopics,
            "dry_run": dry_run
        },
        timeout=120  # Generation can take time
    )
    response.raise_for_status()
    return response.json()

# Get all blogs
def get_all_blogs(domain=None, limit=None, sort="newest"):
    params = {}
    if domain:
        params['domain'] = domain
    if limit:
        params['limit'] = limit
    params['sort'] = sort
    
    response = requests.get(f"{BASE_URL}/blogs", params=params)
    response.raise_for_status()
    return response.json()

# Get single blog
def get_blog(domain, slug):
    response = requests.get(f"{BASE_URL}/blog/{domain}/{slug}")
    response.raise_for_status()
    return response.json()

# Usage
try:
    # Generate
    result = generate_blog("Neural Networks", "ml", dry_run=True)
    print(f"Generated: {result['article']['title']}")
    
    # List blogs
    blogs = get_all_blogs(domain="ml", limit=10)
    print(f"Found {blogs['total']} ML blogs")
    
    # Get specific blog
    blog = get_blog("ml", "neural-networks")
    print(f"Content length: {len(blog['content'])} chars")
    
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e}")
except Exception as e:
    print(f"Error: {e}")
```

### cURL Examples

```bash
# Generate blog (dry-run)
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{"topic":"Test Article","domain":"ml","dry_run":true}'

# Generate real blog
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{"topic":"Convolutional Neural Networks","domain":"cv","subtopics":"filters, pooling, stride"}'

# Get all blogs
curl "http://localhost:8000/blogs"

# Get ML blogs (latest 5)
curl "http://localhost:8000/blogs?domain=ml&limit=5&sort=newest"

# Get specific blog
curl "http://localhost:8000/blog/ml/convolutional-neural-networks"

# Get statistics
curl "http://localhost:8000/stats"

# Get domains
curl "http://localhost:8000/domains"
```

---

## 🧪 Testing

### Run Test Suite

```bash
# Make sure server is running first
python backend/test_api.py
```

This will test:
- ✅ Health checks
- ✅ Domain listing
- ✅ Statistics
- ✅ Blog retrieval (all, by domain, single)
- ✅ Blog generation (dry-run and real)

### Manual Testing with Swagger UI

1. Start the server
2. Open http://localhost:8000/docs
3. Click "Try it out" on any endpoint
4. Fill in parameters
5. Click "Execute"

---

## 🔒 Production Considerations

### Security

```python
# Update CORS in main.py for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### Rate Limiting

Consider adding rate limiting for the `/generate` endpoint:

```bash
pip install slowapi
```

### Environment Variables

```env
# Production settings
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
LOG_LEVEL=info
```

### Deployment

**Using Gunicorn:**
```bash
gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

**Using Docker:**
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install -e . && pip install -r backend/requirements.txt
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 📊 Response Times

- **Health checks**: < 10ms
- **Blog listing**: 10-50ms
- **Single blog retrieval**: 20-100ms
- **Blog generation (dry-run)**: 1-2 seconds
- **Blog generation (real)**: 30-60 seconds

---

## ❓ Troubleshooting

### Server won't start

```bash
# Check if port is in use
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac

# Use different port
uvicorn backend.main:app --port 8001
```

### Import errors

```bash
# Make sure you're in project root
cd /path/to/BlogBoard-AI-Blog-Generator
python -m uvicorn backend.main:app --reload
```

### No blogs found

```bash
# Generate a test blog first
python blogboard/run.py --domain ml --topic "Test Article"
```

### Generation fails

- Check `.env` file has `GROQ_API_KEY`
- Check API key is valid
- Check internet connection
- Look at server logs for details

---

## 📝 Notes

- The API **wraps** the existing system, doesn't replace it
- CLI still works: `python blogboard/run.py --domain ml --topic "..."`
- All agent logic remains unchanged
- Storage uses the same local/R2 system
- Generation uses the same LangGraph workflow

---

## 🆘 Support

For issues or questions:
1. Check server logs
2. Test with Swagger UI at `/docs`
3. Run test suite: `python backend/test_api.py`
4. Check this guide for examples

---

**Happy coding! 🚀**
