# BlogBoard FastAPI Backend

A production-ready FastAPI backend that wraps the existing LangGraph-based blog generation system.

## Features

- ✅ **Non-invasive**: Wraps existing system without modifying agent logic
- ✅ **RESTful API**: Clean endpoints for blog generation and retrieval
- ✅ **Async Support**: Fully asynchronous for better performance
- ✅ **CORS Enabled**: Ready for React frontend integration
- ✅ **Error Handling**: Comprehensive error handling and logging
- ✅ **Type Safety**: Full Pydantic validation
- ✅ **Auto Documentation**: Swagger UI and ReDoc included

## Project Structure

```
backend/
├── main.py                      # FastAPI application entry point
├── services/
│   ├── __init__.py
│   ├── blog_service.py          # Blog reading/management
│   └── generation_service.py    # Blog generation wrapper
├── utils/
│   ├── __init__.py
│   └── exceptions.py            # Custom exceptions
├── requirements.txt             # Backend dependencies
└── README.md                    # This file
```

## Installation

### 1. Install Dependencies

The backend uses the same dependencies as the main project plus FastAPI:

```bash
# Install all project dependencies (if not already done)
pip install -e .

# Install backend-specific dependencies
pip install -r backend/requirements.txt
```

Or using uv:

```bash
uv pip install -r backend/requirements.txt
```

### 2. Ensure Environment Variables

Make sure your `.env` file is configured with at least:

```env
GROQ_API_KEY=your_groq_api_key_here

# For local development (placeholder values work)
R2__ACCOUNT_ID=placeholder
R2__ACCESS_KEY_ID=placeholder
R2__SECRET_ACCESS_KEY=placeholder
R2__BUCKET_NAME=placeholder

# Optional: For AI News generation
CONTENT__TAVILY_API_KEY=your_tavily_key
CONTENT__GUARDIAN_API_KEY=your_guardian_key
```

## Running the Server

### Development Mode (with auto-reload)

```bash
# From project root
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Or:

```bash
cd backend
python main.py
```

### Production Mode

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health Check

```bash
GET /
GET /health
```

### Generate Blog

```bash
POST /generate
Content-Type: application/json

{
  "topic": "Neural Networks Explained",
  "domain": "ml",
  "subtopics": "backpropagation, activation functions",
  "dry_run": false
}
```

**Response:**
```json
{
  "success": true,
  "message": "Blog article generated successfully",
  "article": {
    "domain": "ml",
    "topic": "Neural Networks Explained",
    "title": "Understanding Neural Networks",
    "slug": "understanding-neural-networks",
    "date": "2026-04-24",
    "read_time": "5 min",
    "description": "A comprehensive guide to neural networks..."
  }
}
```

### Get All Blogs

```bash
GET /blogs
GET /blogs?domain=ml
GET /blogs?domain=ml&limit=10&sort=newest
```

**Response:**
```json
{
  "total": 15,
  "blogs": [
    {
      "id": "blogs/ml/neural-networks.md",
      "category": "ml",
      "title": "Neural Networks Explained",
      "description": "...",
      "date": "2026-04-24",
      "tags": ["ml"],
      "readTime": "5 min"
    }
  ]
}
```

### Get Blogs by Domain

```bash
GET /blogs/{domain}
GET /blogs/ml
GET /blogs/dl?limit=5
```

### Get Single Blog

```bash
GET /blog/{domain}/{slug}
GET /blog/ml/neural-networks-explained
```

**Response:**
```json
{
  "metadata": {
    "id": "blogs/ml/neural-networks-explained.md",
    "title": "Neural Networks Explained",
    "date": "2026-04-24",
    ...
  },
  "content": "# Neural Networks Explained\n\n..."
}
```

### Get Domains

```bash
GET /domains
```

### Get Statistics

```bash
GET /stats
```

**Response:**
```json
{
  "total_articles": 25,
  "by_domain": {
    "ml": 8,
    "dl": 5,
    "nlp": 4,
    ...
  },
  "latest_article": {...}
}
```

## Testing with cURL

### Generate a blog:

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Transformer Architecture",
    "domain": "dl",
    "subtopics": "attention mechanism, positional encoding"
  }'
```

### Get all blogs:

```bash
curl "http://localhost:8000/blogs"
```

### Get ML blogs:

```bash
curl "http://localhost:8000/blogs/ml"
```

### Get specific blog:

```bash
curl "http://localhost:8000/blog/ml/transformer-architecture"
```

## Testing with Python

```python
import requests

# Generate blog
response = requests.post(
    "http://localhost:8000/generate",
    json={
        "topic": "Deep Learning Basics",
        "domain": "dl",
        "dry_run": False
    }
)
print(response.json())

# Get all blogs
response = requests.get("http://localhost:8000/blogs")
print(response.json())

# Get specific blog
response = requests.get("http://localhost:8000/blog/ml/deep-learning-basics")
print(response.json())
```

## Integration with React Frontend

The API is CORS-enabled and ready for React integration:

```javascript
// Generate blog
const generateBlog = async (topic, domain) => {
  const response = await fetch('http://localhost:8000/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic, domain })
  });
  return response.json();
};

// Get all blogs
const getBlogs = async () => {
  const response = await fetch('http://localhost:8000/blogs');
  return response.json();
};

// Get specific blog
const getBlog = async (domain, slug) => {
  const response = await fetch(`http://localhost:8000/blog/${domain}/${slug}`);
  return response.json();
};
```

## Error Handling

The API returns consistent error responses:

```json
{
  "success": false,
  "error": "Error message",
  "status_code": 404
}
```

Common status codes:
- `200`: Success
- `400`: Bad request (invalid parameters)
- `404`: Resource not found
- `500`: Internal server error

## Logging

Logs are written to stdout with the format:
```
2026-04-24 10:30:45 - backend.services.generation_service - INFO - Starting blog generation: ml/Neural Networks
```

## Production Deployment

### Using Gunicorn + Uvicorn Workers

```bash
gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### Using Docker

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY . .

RUN pip install -e .
RUN pip install -r backend/requirements.txt

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Notes

- The backend **does not modify** any existing agent logic
- It wraps the existing `run.py` system by importing and calling the graph directly
- All blog generation happens through the existing LangGraph workflow
- Storage uses the same local/R2 system as the CLI
- The API is fully async for better performance

## Troubleshooting

### Import Errors

If you get import errors, make sure you're running from the project root:

```bash
# From project root
python -m uvicorn backend.main:app --reload
```

### No Blogs Found

Make sure you've generated at least one blog:

```bash
python blogboard/run.py --domain ml --topic "Test Article"
```

### Port Already in Use

Change the port:

```bash
uvicorn backend.main:app --port 8001
```

## License

Same as the main BlogBoard project (MIT).
