"""
Blog Service

Handles reading and managing blog articles from the storage system.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from backend.utils.exceptions import BlogNotFoundException, ArticleNotFoundException

logger = logging.getLogger(__name__)


class BlogService:
    """Service for reading and managing blog articles"""
    
    def __init__(self):
        self.web_dir = Path(__file__).parent.parent.parent / "blogboard" / "web"
        self.blogs_dir = self.web_dir / "blogs"
        
        # Ensure directories exist
        if not self.blogs_dir.exists():
            logger.warning(f"Blogs directory not found: {self.blogs_dir}")
    
    async def get_all_blogs(
        self,
        domain: Optional[str] = None,
        limit: Optional[int] = None,
        sort: str = "newest"
    ) -> List[Dict[str, Any]]:
        """
        Get all blog articles, optionally filtered by domain.
        
        Args:
            domain: Optional domain filter
            limit: Optional limit on results
            sort: Sort order ('newest' or 'oldest')
            
        Returns:
            List of blog article metadata
        """
        all_blogs = []
        
        if domain:
            # Get blogs for specific domain
            blogs = await self._load_domain_articles(domain)
            all_blogs.extend(blogs)
        else:
            # Get blogs from all domains
            domains = ["ml", "dl", "nlp", "cv", "genai", "statistics", "ainews"]
            for dom in domains:
                try:
                    blogs = await self._load_domain_articles(dom)
                    all_blogs.extend(blogs)
                except BlogNotFoundException:
                    # Skip domains with no articles
                    continue
        
        # Sort by date
        all_blogs.sort(
            key=lambda x: x.get("date", ""),
            reverse=(sort == "newest")
        )
        
        # Apply limit if specified
        if limit:
            all_blogs = all_blogs[:limit]
        
        return all_blogs
    
    async def get_blogs_by_domain(
        self,
        domain: str,
        limit: Optional[int] = None,
        sort: str = "newest"
    ) -> List[Dict[str, Any]]:
        """
        Get all blog articles for a specific domain.
        
        Args:
            domain: Domain category
            limit: Optional limit on results
            sort: Sort order ('newest' or 'oldest')
            
        Returns:
            List of blog article metadata
        """
        blogs = await self._load_domain_articles(domain)
        
        # Sort by date
        blogs.sort(
            key=lambda x: x.get("date", ""),
            reverse=(sort == "newest")
        )
        
        # Apply limit if specified
        if limit:
            blogs = blogs[:limit]
        
        return blogs
    
    async def get_blog_by_slug(
        self,
        domain: str,
        slug: str
    ) -> Dict[str, Any]:
        """
        Get a single blog article by domain and slug, including full content.
        
        Args:
            domain: Domain category
            slug: Article slug
            
        Returns:
            Dict with metadata and content
        """
        # Load articles.json for the domain
        articles = await self._load_domain_articles(domain)
        
        # Find the article by slug
        article = None
        for art in articles:
            # Check if slug matches (handle both with and without .md extension)
            art_slug = art.get("id", "").split("/")[-1].replace(".md", "")
            if art_slug == slug or art.get("id") == f"blogs/{domain}/{slug}.md":
                article = art
                break
        
        if not article:
            raise ArticleNotFoundException(f"Article not found: {domain}/{slug}")
        
        # Read the markdown content
        md_file = self.blogs_dir / domain / f"{slug}.md"
        
        if not md_file.exists():
            raise ArticleNotFoundException(f"Markdown file not found: {md_file}")
        
        try:
            content = md_file.read_text(encoding="utf-8")
        except Exception as e:
            logger.error(f"Error reading markdown file {md_file}: {str(e)}")
            raise ArticleNotFoundException(f"Failed to read article content: {str(e)}")
        
        return {
            "metadata": article,
            "content": content
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the blog system.
        
        Returns:
            Dict with statistics
        """
        domains = ["ml", "dl", "nlp", "cv", "genai", "statistics", "ainews"]
        stats = {
            "total_articles": 0,
            "by_domain": {},
            "latest_article": None
        }
        
        all_articles = []
        
        for domain in domains:
            try:
                articles = await self._load_domain_articles(domain)
                count = len(articles)
                stats["by_domain"][domain] = count
                stats["total_articles"] += count
                all_articles.extend(articles)
            except BlogNotFoundException:
                stats["by_domain"][domain] = 0
        
        # Find latest article
        if all_articles:
            all_articles.sort(key=lambda x: x.get("date", ""), reverse=True)
            stats["latest_article"] = all_articles[0]
        
        return stats
    
    async def _load_domain_articles(self, domain: str) -> List[Dict[str, Any]]:
        """
        Load articles.json for a specific domain.
        
        Args:
            domain: Domain category
            
        Returns:
            List of article metadata
            
        Raises:
            BlogNotFoundException: If articles.json doesn't exist or is empty
        """
        articles_file = self.blogs_dir / domain / "articles.json"
        
        if not articles_file.exists():
            raise BlogNotFoundException(f"No articles found for domain: {domain}")
        
        try:
            with open(articles_file, "r", encoding="utf-8") as f:
                articles = json.load(f)
            
            if not articles:
                raise BlogNotFoundException(f"No articles found for domain: {domain}")
            
            return articles
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {articles_file}: {str(e)}")
            raise BlogNotFoundException(f"Invalid articles data for domain: {domain}")
        except Exception as e:
            logger.error(f"Error loading articles for {domain}: {str(e)}")
            raise BlogNotFoundException(f"Failed to load articles for domain: {domain}")
