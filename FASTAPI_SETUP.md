# FastAPI Backend - Setup & Usage

## ✅ What Was Created

A production-ready FastAPI backend that wraps your existing BlogBoard system **without modifying any internal logic**.

### File Structure

```
backend/
├── main.py                      # FastAPI app with all endpoints
├── services/
│   ├── __init__.py
│   ├── blog_service.py          # Reads blogs from storage
│   └── generation_service.py    # Wraps run.py for generation
├── utils/
│   ├── __init__.py
│   └── exceptions.py            # Custom exceptions
├── requirements.txt             # FastAPI dependencies
├── test_api.py                  # Test suite
└── README.md                    # Detailed documentation

start_api.bat                    # Windows startup script
start_api.sh                     # Linux/Mac startup script
API_GUIDE.md                     # Complete API documentation
FASTAPI_SETUP.md                 # This file
```

---

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
pip install -r backend/requirements.txt
```

This installs:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation
- `python-multipart` - File uploads support

### Step 2: Start the Server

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

### Step 3: Test It

Open your browser:
- **Swagger UI**: http://localhost:8000/docs
- **API**: http://localhost:8000

Or use curl:
```bash
curl http://localhost:8000/health
```

---

## 📡 Available Endpoints

### 1. Generate Blog
```bash
POST /generate
```

**Example:**
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Neural Networks Explained",
    "domain": "ml",
    "subtopics": "backpropagation, activation functions",
    "dry_run": false
  }'
```

### 2. Get All Blogs
```bash
GET /blogs
GET /blogs?domain=ml
GET /blogs?domain=ml&limit=10&sort=newest
```

### 3. Get Blogs by Domain
```bash
GET /blogs/{domain}
```

**Example:**
```bash
curl "http://localhost:8000/blogs/ml"
```

### 4. Get Single Blog
```bash
GET /blog/{domain}/{slug}
```

**Example:**
```bash
curl "http://localhost:8000/blog/ml/neural-networks-explained"
```

### 5. Get Domains
```bash
GET /domains
```

### 6. Get Statistics
```bash
GET /stats
```

---

## 🧪 Testing

### Automated Tests

```bash
# Start server first, then:
python backend/test_api.py
```

### Manual Testing

1. Open http://localhost:8000/docs
2. Click "Try it out" on any endpoint
3. Fill parameters and click "Execute"

---

## 🔧 How It Works

### Architecture

```
React Frontend
     ↓
FastAPI Backend (backend/main.py)
     ↓
Services Layer (backend/services/)
     ↓
Existing System (blogboard/run.py + LangGraph)
     ↓
Storage (blogboard/web/blogs/)
```

### Key Points

1. **Non-Invasive**: Zero changes to existing agent logic
2. **Direct Integration**: Imports and calls `graph.invoke()` directly
3. **Same Storage**: Uses existing local/R2 storage system
4. **Same Workflow**: Runs the exact same LangGraph pipeline

### Generation Flow

```python
# What happens when you call POST /generate

1. FastAPI receives request
2. GenerationService validates parameters
3. Builds initial_state (same as run.py)
4. Calls graph.invoke(initial_state, config)
   ↓
   [Tutorial/News Agent] → [Validator] → [Storage]
5. Returns article metadata to API
6. API returns JSON response
```

---

## 💻 Integration Examples

### React/JavaScript

```javascript
const generateBlog = async (topic, domain) => {
  const response = await fetch('http://localhost:8000/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic, domain })
  });
  return response.json();
};

const blogs = await fetch('http://localhost:8000/blogs').then(r => r.json());
```

### Python

```python
import requests

result = requests.post('http://localhost:8000/generate', json={
    'topic': 'Deep Learning',
    'domain': 'dl'
})
print(result.json())
```

---

## 📊 API Response Examples

### Generate Blog (Success)

```json
{
  "success": true,
  "message": "Blog article generated successfully",
  "article": {
    "domain": "ml",
    "topic": "Neural Networks",
    "title": "Understanding Neural Networks",
    "slug": "understanding-neural-networks",
    "date": "2026-04-24",
    "read_time": "5 min",
    "description": "A comprehensive guide..."
  }
}
```

### Get Blogs

```json
{
  "total": 15,
  "blogs": [
    {
      "id": "blogs/ml/neural-networks.md",
      "category": "ml",
      "title": "Neural Networks Explained",
      "date": "2026-04-24",
      "readTime": "5 min"
    }
  ]
}
```

### Get Single Blog

```json
{
  "metadata": {
    "title": "Neural Networks Explained",
    "date": "2026-04-24",
    "category": "ml"
  },
  "content": "# Neural Networks Explained\n\n..."
}
```

---

## 🔒 Production Deployment

### Using Gunicorn

```bash
pip install gunicorn

gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install -e . && pip install -r backend/requirements.txt
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t blogboard-api .
docker run -p 8000:8000 blogboard-api
```

---

## ⚙️ Configuration

### CORS (for React frontend)

Already configured in `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Environment Variables

The API uses the same `.env` file as the CLI:

```env
GROQ_API_KEY=your_key_here
R2__ACCOUNT_ID=placeholder
R2__ACCESS_KEY_ID=placeholder
R2__SECRET_ACCESS_KEY=placeholder
R2__BUCKET_NAME=placeholder
```

---

## 🐛 Troubleshooting

### "Module not found" errors

```bash
# Make sure you're in project root
cd /path/to/BlogBoard-AI-Blog-Generator
python -m uvicorn backend.main:app --reload
```

### Port already in use

```bash
# Use different port
uvicorn backend.main:app --port 8001
```

### No blogs returned

```bash
# Generate a test blog first
python blogboard/run.py --domain ml --topic "Test"
```

### Generation fails

- Check `.env` has `GROQ_API_KEY`
- Check API key is valid
- Look at server logs for errors

---

## 📚 Documentation

- **API Guide**: See `API_GUIDE.md` for complete endpoint documentation
- **Backend README**: See `backend/README.md` for detailed setup
- **Swagger UI**: http://localhost:8000/docs (interactive docs)
- **ReDoc**: http://localhost:8000/redoc (alternative docs)

---

## ✨ Features

- ✅ RESTful API design
- ✅ Async/await for performance
- ✅ CORS enabled for React
- ✅ Comprehensive error handling
- ✅ Type safety with Pydantic
- ✅ Auto-generated documentation
- ✅ Production-ready logging
- ✅ Test suite included
- ✅ Zero changes to existing code

---

## 🎯 Next Steps

1. **Start the server**: `start_api.bat` or `start_api.sh`
2. **Test it**: Open http://localhost:8000/docs
3. **Generate a blog**: Use the `/generate` endpoint
4. **Build React frontend**: Use the API endpoints
5. **Deploy**: Follow production deployment guide

---

## 📞 Support

- Check server logs for errors
- Use Swagger UI for testing: http://localhost:8000/docs
- Run test suite: `python backend/test_api.py`
- Read `API_GUIDE.md` for examples

---

**The API is ready to use! Your existing CLI still works, and now you have a REST API too! 🎉**
