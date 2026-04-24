"""
FastAPI Backend for BlogBoard AI Blog Generator

This API wraps the existing LangGraph-based blog generation system
without modifying any internal agent logic.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging

from backend.services.blog_service import BlogService
from backend.services.generation_service import GenerationService
from backend.utils.exceptions import (
    BlogNotFoundException,
    GenerationFailedException,
    ArticleNotFoundException
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="BlogBoard API",
    description="AI-powered blog generation and management API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
blog_service = BlogService()
generation_service = GenerationService()

# ============================================================================
# Request/Response Models
# ============================================================================

class GenerateRequest(BaseModel):
    """Request model for blog generation"""
    topic: str = Field(..., description="The topic for the blog article", min_length=3)
    domain: str = Field(..., description="Domain category (ml, dl, nlp, cv, genai, statistics, ainews)")
    subtopics: Optional[str] = Field(None, description="Optional subtopics to cover")
    dry_run: bool = Field(False, description="If true, runs in preview mode without LLM calls")

    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Neural Networks Explained",
                "domain": "ml",
                "subtopics": "backpropagation, activation functions",
                "dry_run": False
            }
        }


class GenerateResponse(BaseModel):
    """Response model for blog generation"""
    success: bool
    message: str
    article: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class BlogListResponse(BaseModel):
    """Response model for blog list"""
    total: int
    blogs: List[Dict[str, Any]]


class BlogDetailResponse(BaseModel):
    """Response model for single blog detail"""
    metadata: Dict[str, Any]
    content: str


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "BlogBoard API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "blog_service": "operational",
            "generation_service": "operational"
        }
    }


@app.post("/generate", response_model=GenerateResponse, tags=["Generation"])
async def generate_blog(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate a new blog article using the existing LangGraph system.
    
    This endpoint wraps the existing run.py script and executes the
    full blog generation pipeline including:
    - Topic selection (or use provided topic)
    - Content generation via Groq LLM
    - Validation and quality control
    - Storage to local/R2
    
    Args:
        request: Generation parameters (topic, domain, subtopics, dry_run)
        
    Returns:
        GenerateResponse with article metadata or error details
    """
    logger.info(f"Received generation request: domain={request.domain}, topic={request.topic}")
    
    try:
        # Validate domain
        valid_domains = ["ml", "dl", "nlp", "cv", "genai", "statistics", "ainews"]
        if request.domain not in valid_domains:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid domain. Must be one of: {', '.join(valid_domains)}"
            )
        
        # Execute blog generation
        result = await generation_service.generate_blog(
            topic=request.topic,
            domain=request.domain,
            subtopics=request.subtopics,
            dry_run=request.dry_run
        )
        
        if result["success"]:
            logger.info(f"Blog generated successfully: {result.get('slug', 'unknown')}")
            return GenerateResponse(
                success=True,
                message="Blog article generated successfully",
                article=result.get("article")
            )
        else:
            logger.error(f"Generation failed: {result.get('error')}")
            return GenerateResponse(
                success=False,
                message="Blog generation failed",
                error=result.get("error")
            )
            
    except GenerationFailedException as e:
        logger.error(f"Generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error during generation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/blogs", response_model=BlogListResponse, tags=["Blogs"])
async def get_all_blogs(
    domain: Optional[str] = None,
    limit: Optional[int] = None,
    sort: str = "newest"
):
    """
    Get all blog articles across all domains or filtered by domain.
    
    Args:
        domain: Optional domain filter (ml, dl, nlp, cv, genai, statistics, ainews)
        limit: Optional limit on number of results
        sort: Sort order - 'newest' or 'oldest' (default: newest)
        
    Returns:
        BlogListResponse with list of all articles
    """
    logger.info(f"Fetching blogs: domain={domain}, limit={limit}, sort={sort}")
    
    try:
        blogs = await blog_service.get_all_blogs(
            domain=domain,
            limit=limit,
            sort=sort
        )
        
        return BlogListResponse(
            total=len(blogs),
            blogs=blogs
        )
        
    except Exception as e:
        logger.error(f"Error fetching blogs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch blogs: {str(e)}")


@app.get("/blogs/{domain}", response_model=BlogListResponse, tags=["Blogs"])
async def get_blogs_by_domain(
    domain: str,
    limit: Optional[int] = None,
    sort: str = "newest"
):
    """
    Get all blog articles for a specific domain.
    
    Args:
        domain: Domain category (ml, dl, nlp, cv, genai, statistics, ainews)
        limit: Optional limit on number of results
        sort: Sort order - 'newest' or 'oldest' (default: newest)
        
    Returns:
        BlogListResponse with filtered articles
    """
    logger.info(f"Fetching blogs for domain: {domain}")
    
    try:
        blogs = await blog_service.get_blogs_by_domain(
            domain=domain,
            limit=limit,
            sort=sort
        )
        
        return BlogListResponse(
            total=len(blogs),
            blogs=blogs
        )
        
    except BlogNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching blogs for domain {domain}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch blogs: {str(e)}")


@app.get("/blog/{domain}/{slug}", response_model=BlogDetailResponse, tags=["Blogs"])
async def get_blog_by_slug(domain: str, slug: str):
    """
    Get a single blog article by domain and slug, including full markdown content.
    
    Args:
        domain: Domain category
        slug: Article slug (URL-friendly identifier)
        
    Returns:
        BlogDetailResponse with metadata and full content
    """
    logger.info(f"Fetching blog: domain={domain}, slug={slug}")
    
    try:
        blog = await blog_service.get_blog_by_slug(domain=domain, slug=slug)
        
        return BlogDetailResponse(
            metadata=blog["metadata"],
            content=blog["content"]
        )
        
    except ArticleNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching blog {domain}/{slug}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch blog: {str(e)}")


@app.get("/domains", tags=["Metadata"])
async def get_domains():
    """
    Get list of all available domains with metadata.
    
    Returns:
        List of domain configurations
    """
    return {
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


@app.get("/stats", tags=["Metadata"])
async def get_stats():
    """
    Get statistics about the blog system.
    
    Returns:
        Statistics including total articles, articles per domain, etc.
    """
    try:
        stats = await blog_service.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error fetching stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch statistics: {str(e)}")


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler for unexpected errors"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


# ============================================================================
# Startup/Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Execute on application startup"""
    logger.info("BlogBoard API starting up...")
    logger.info("All services initialized successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Execute on application shutdown"""
    logger.info("BlogBoard API shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
