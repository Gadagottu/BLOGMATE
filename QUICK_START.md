# FastAPI Backend - Quick Start Guide

## 🚀 3-Step Setup

### Step 1: Install
```bash
pip install -r backend/requirements.txt
```

### Step 2: Start Server
```bash
# Windows
start_api.bat

# Linux/Mac
./start_api.sh

# Or manually
python -m uvicorn backend.main:app --reload
```

### Step 3: Test
Open http://localhost:8000/docs

---

## 📡 Quick API Reference

### Generate Blog
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"topic":"Neural Networks","domain":"ml"}'
```

### Get All Blogs
```bash
curl http://localhost:8000/blogs
```

### Get ML Blogs
```bash
curl http://localhost:8000/blogs/ml
```

### Get Single Blog
```bash
curl http://localhost:8000/blog/ml/neural-networks-explained
```

### Get Stats
```bash
curl http://localhost:8000/stats
```

---

## 🔗 Important URLs

- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📚 Documentation

- **Complete API Guide**: `API_GUIDE.md`
- **Setup Instructions**: `FASTAPI_SETUP.md`
- **React Examples**: `backend/REACT_EXAMPLE.md`
- **Backend Details**: `backend/README.md`
- **Summary**: `BACKEND_SUMMARY.md`

---

## 🧪 Test

```bash
python backend/test_api.py
```

---

## ⚡ React Integration

```javascript
// Generate blog
const response = await fetch('http://localhost:8000/generate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    topic: 'Deep Learning',
    domain: 'dl'
  })
});
const data = await response.json();

// Get blogs
const blogs = await fetch('http://localhost:8000/blogs')
  .then(r => r.json());

// Get single blog
const blog = await fetch('http://localhost:8000/blog/ml/deep-learning')
  .then(r => r.json());
```

---

## 🎯 Key Features

✅ Wraps existing system (no code changes)  
✅ 8 REST endpoints  
✅ Async/await  
✅ CORS enabled  
✅ Auto-generated docs  
✅ Production-ready  

---

## 🐛 Troubleshooting

**Port in use?**
```bash
uvicorn backend.main:app --port 8001
```

**Import errors?**
```bash
# Run from project root
python -m uvicorn backend.main:app --reload
```

**No blogs?**
```bash
python blogboard/run.py --domain ml --topic "Test"
```

---

## 📊 Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/generate` | Generate blog |
| GET | `/blogs` | Get all blogs |
| GET | `/blogs/{domain}` | Get by domain |
| GET | `/blog/{domain}/{slug}` | Get single blog |
| GET | `/domains` | List domains |
| GET | `/stats` | Get statistics |
| GET | `/health` | Health check |

---

**That's it! You're ready to go! 🎉**

For detailed docs, see `API_GUIDE.md`
