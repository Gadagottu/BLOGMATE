# BlogBoard System Architecture

## Complete System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACES                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   CLI Tool   │    │ React Frontend│    │  Swagger UI  │      │
│  │              │    │               │    │              │      │
│  │ run.py       │    │ Components    │    │ /docs        │      │
│  │ --domain ml  │    │ API calls     │    │ Interactive  │      │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘      │
│         │                   │                    │               │
└─────────┼───────────────────┼────────────────────┼───────────────┘
          │                   │                    │
          │                   ↓                    │
          │         ┌─────────────────────┐       │
          │         │   FastAPI Backend   │←──────┘
          │         │   (Port 8000)       │
          │         │                     │
          │         │  - CORS enabled     │
          │         │  - Async/await      │
          │         │  - Error handling   │
          │         │  - Type validation  │
          │         └──────────┬──────────┘
          │                    │
          │                    ↓
          │         ┌─────────────────────┐
          │         │   Services Layer    │
          │         ├─────────────────────┤
          │         │  BlogService        │
          │         │  - Read blogs       │
          │         │  - Get metadata     │
          │         │                     │
          │         │  GenerationService  │
          │         │  - Wrap run.py      │
          │         │  - Call graph       │
          │         └──────────┬──────────┘
          │                    │
          └────────────────────┼──────────────────────┐
                               │                      │
                               ↓                      │
                    ┌──────────────────────┐          │
                    │   LangGraph System   │          │
                    │   (Existing Code)    │          │
                    ├──────────────────────┤          │
                    │                      │          │
                    │  ┌────────────────┐  │          │
                    │  │  Graph Router  │  │          │
                    │  └────────┬───────┘  │          │
                    │           │          │          │
                    │     ┌─────┴─────┐    │          │
                    │     ↓           ↓    │          │
                    │  ┌──────┐   ┌──────┐ │          │
                    │  │Tutorial│ │ News │ │          │
                    │  │ Agent  │ │Agent │ │          │
                    │  └───┬────┘ └───┬──┘ │          │
                    │      │          │    │          │
                    │      └────┬─────┘    │          │
                    │           ↓          │          │
                    │      ┌─────────┐     │          │
                    │      │Validator│     │          │
                    │      │  Agent  │     │          │
                    │      └────┬────┘     │          │
                    │           │          │          │
                    └───────────┼──────────┘          │
                                │                     │
                                ↓                     │
                     ┌──────────────────────┐         │
                     │   Storage System     │         │
                     ├──────────────────────┤         │
                     │                      │         │
                     │  Local Storage       │         │
                     │  blogboard/web/      │         │
                     │  └─ blogs/           │         │
                     │     ├─ ml/           │         │
                     │     ├─ dl/           │         │
                     │     └─ ...           │         │
                     │                      │         │
                     │  OR                  │         │
                     │                      │         │
                     │  R2 Cloud Storage    │         │
                     │  (Production)        │         │
                     │                      │         │
                     └──────────────────────┘         │
                                                      │
                                                      │
┌─────────────────────────────────────────────────────┘
│
│  External Services
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  │   Groq LLM   │  │Tavily Search │  │Guardian API  │
│  │              │  │              │  │              │
│  │ llama-3.3    │  │ Web search   │  │ News search  │
│  └──────────────┘  └──────────────┘  └──────────────┘
│
└─────────────────────────────────────────────────────────
```

---

## Request Flow Diagrams

### 1. Blog Generation Flow

```
User Request
    │
    ↓
POST /generate
{
  "topic": "Neural Networks",
  "domain": "ml"
}
    │
    ↓
FastAPI Endpoint
    │
    ├─ Validate input (Pydantic)
    ├─ Check domain is valid
    └─ Call GenerationService
        │
        ↓
    GenerationService.generate_blog()
        │
        ├─ Build initial_state
        │  {
        │    "date": "2026-04-24",
        │    "domain": "ml",
        │    "topic": "Neural Networks",
        │    "dry_run": false
        │  }
        │
        └─ Call graph.invoke(initial_state, config)
            │
            ↓
        LangGraph Workflow
            │
            ├─ Route to Tutorial Agent
            │   │
            │   ├─ Check recent history
            │   ├─ Generate content (Groq LLM)
            │   └─ Calculate read time
            │
            ↓
        Validator Agent
            │
            ├─ Review content quality
            ├─ Generate metadata
            │   - title
            │   - slug
            │   - description
            │
            └─ Save to storage
                │
                ├─ Save markdown file
                │  blogs/ml/neural-networks.md
                │
                └─ Update articles.json
                   blogs/ml/articles.json
            │
            ↓
        Return final_state
            │
            ↓
    Extract article metadata
        │
        ↓
    Return JSON Response
    {
      "success": true,
      "article": {
        "title": "Understanding Neural Networks",
        "slug": "understanding-neural-networks",
        "domain": "ml",
        "date": "2026-04-24",
        "read_time": "5 min"
      }
    }
```

---

### 2. Blog Retrieval Flow

```
User Request
    │
    ↓
GET /blogs?domain=ml&limit=10
    │
    ↓
FastAPI Endpoint
    │
    └─ Call BlogService.get_all_blogs()
        │
        ├─ Read articles.json files
        │  │
        │  ├─ blogs/ml/articles.json
        │  ├─ blogs/dl/articles.json
        │  └─ ...
        │
        ├─ Filter by domain (if specified)
        ├─ Sort by date
        └─ Apply limit
            │
            ↓
    Return JSON Response
    {
      "total": 10,
      "blogs": [
        {
          "id": "blogs/ml/neural-networks.md",
          "title": "Neural Networks",
          "date": "2026-04-24",
          ...
        }
      ]
    }
```

---

### 3. Single Blog Retrieval Flow

```
User Request
    │
    ↓
GET /blog/ml/neural-networks-explained
    │
    ↓
FastAPI Endpoint
    │
    └─ Call BlogService.get_blog_by_slug()
        │
        ├─ Read articles.json
        │  blogs/ml/articles.json
        │
        ├─ Find article by slug
        │
        └─ Read markdown file
           blogs/ml/neural-networks-explained.md
            │
            ↓
    Return JSON Response
    {
      "metadata": {
        "title": "Neural Networks Explained",
        "date": "2026-04-24",
        ...
      },
      "content": "# Neural Networks\n\n..."
    }
```

---

## Component Responsibilities

### FastAPI Layer (`backend/main.py`)
- ✅ HTTP request handling
- ✅ Input validation (Pydantic)
- ✅ CORS middleware
- ✅ Error handling
- ✅ Response formatting
- ✅ API documentation

### Services Layer (`backend/services/`)

**BlogService:**
- ✅ Read articles.json files
- ✅ Read markdown files
- ✅ Filter and sort blogs
- ✅ Get statistics

**GenerationService:**
- ✅ Wrap existing run.py logic
- ✅ Build initial state
- ✅ Call graph.invoke()
- ✅ Extract results

### LangGraph System (`blogboard/`)
- ✅ Workflow orchestration
- ✅ Agent routing
- ✅ Content generation
- ✅ Validation loop
- ✅ Storage management

**Tutorial Agent:**
- ✅ Domain selection
- ✅ Topic generation
- ✅ Content creation
- ✅ History awareness

**News Agent:**
- ✅ Web research (Tavily/Guardian)
- ✅ News synthesis
- ✅ Citation management

**Validator Agent:**
- ✅ Quality control
- ✅ Metadata generation
- ✅ Revision loop (max 3)
- ✅ Storage operations

### Storage Layer
- ✅ Local file system (dev)
- ✅ Cloudflare R2 (production)
- ✅ Markdown files
- ✅ JSON metadata

---

## Data Flow

```
┌──────────────┐
│ User Input   │
│ - topic      │
│ - domain     │
│ - subtopics  │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ API Request  │
│ (JSON)       │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ Validation   │
│ (Pydantic)   │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ Initial State│
│ (Dict)       │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ LangGraph    │
│ Execution    │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ Final State  │
│ (Dict)       │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ Storage      │
│ (Files)      │
└──────┬───────┘
       │
       ↓
┌──────────────┐
│ API Response │
│ (JSON)       │
└──────────────┘
```

---

## Technology Stack

### Backend
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **Python 3.13** - Runtime

### Existing System
- **LangGraph** - Workflow orchestration
- **Groq** - LLM inference
- **LangChain** - Agent framework
- **Boto3** - S3/R2 client

### Storage
- **Local FS** - Development
- **Cloudflare R2** - Production
- **JSON** - Metadata
- **Markdown** - Content

### External APIs
- **Groq** - LLM (llama-3.3-70b)
- **Tavily** - Web search
- **Guardian** - News API

---

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│           Production Setup               │
├─────────────────────────────────────────┤
│                                          │
│  ┌────────────┐      ┌────────────┐    │
│  │   Nginx    │      │   React    │    │
│  │  (Reverse  │◄─────┤   Build    │    │
│  │   Proxy)   │      │  (Static)  │    │
│  └─────┬──────┘      └────────────┘    │
│        │                                 │
│        ↓                                 │
│  ┌────────────┐                         │
│  │ Gunicorn   │                         │
│  │ + Uvicorn  │                         │
│  │ Workers    │                         │
│  └─────┬──────┘                         │
│        │                                 │
│        ↓                                 │
│  ┌────────────┐      ┌────────────┐    │
│  │  FastAPI   │◄────►│ Cloudflare │    │
│  │   App      │      │     R2     │    │
│  └─────┬──────┘      └────────────┘    │
│        │                                 │
│        ↓                                 │
│  ┌────────────┐                         │
│  │   Groq     │                         │
│  │    API     │                         │
│  └────────────┘                         │
│                                          │
└─────────────────────────────────────────┘
```

---

## Security Layers

```
┌─────────────────────────────────────────┐
│              Security                    │
├─────────────────────────────────────────┤
│                                          │
│  1. CORS Configuration                   │
│     - Allowed origins                    │
│     - Allowed methods                    │
│                                          │
│  2. Input Validation                     │
│     - Pydantic models                    │
│     - Type checking                      │
│     - Length limits                      │
│                                          │
│  3. Error Handling                       │
│     - Custom exceptions                  │
│     - Sanitized responses                │
│     - Logging                            │
│                                          │
│  4. Rate Limiting (Optional)             │
│     - Per-endpoint limits                │
│     - IP-based throttling                │
│                                          │
│  5. API Key Management                   │
│     - Environment variables              │
│     - No hardcoded secrets               │
│                                          │
└─────────────────────────────────────────┘
```

---

**This architecture ensures:**
- ✅ Separation of concerns
- ✅ Scalability
- ✅ Maintainability
- ✅ Non-invasive integration
- ✅ Production readiness
