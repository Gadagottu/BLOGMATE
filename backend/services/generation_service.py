"""
Generation Service

Handles blog generation by calling the existing run.py script.
Does NOT modify internal agent logic.
"""

import asyncio
import sys
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta

from backend.utils.exceptions import GenerationFailedException

logger = logging.getLogger(__name__)

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class GenerationService:
    """Service for generating blog articles using the existing system"""
    
    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.blogboard_path = self.project_root / "blogboard"
        
    async def generate_blog(
        self,
        topic: str,
        domain: str,
        subtopics: Optional[str] = None,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a blog article by calling the existing run.py system.
        
        This method imports and calls the main() function from run.py directly
        rather than using subprocess, which is more efficient and reliable.
        
        Args:
            topic: The blog topic
            domain: The domain category
            subtopics: Optional subtopics
            dry_run: Whether to run in preview mode
            
        Returns:
            Dict with success status and article metadata
        """
        logger.info(f"Starting blog generation: {domain}/{topic}")
        
        try:
            # Import the existing graph and run logic
            from blogboard.graph.graph import graph
            from blogboard.services.local_storage import LocalStorageService
            from blogboard.config.settings import app_settings
            
            # Build initial state (same as run.py)
            date_str = self._get_today_ist()
            
            initial_state = {
                "date": date_str,
                "dry_run": dry_run,
                "domain": domain,
                "topic": topic,
            }
            
            if subtopics:
                initial_state["subtopics"] = subtopics
            
            # Execute the graph (this runs the entire LangGraph workflow)
            config = {"configurable": {"thread_id": f"api-{datetime.now().timestamp()}"}}
            
            logger.info("Invoking LangGraph workflow...")
            final_state = await asyncio.to_thread(
                graph.invoke,
                initial_state,
                config
            )
            
            logger.info("LangGraph workflow completed")
            
            # Extract results
            if dry_run:
                return {
                    "success": True,
                    "article": {
                        "domain": final_state.get("domain"),
                        "topic": final_state.get("topic"),
                        "slug": final_state.get("slug", "dry-run-generated"),
                        "title": final_state.get("title", "Dry Run Generated Title"),
                        "date": date_str,
                        "dry_run": True
                    }
                }
            
            # Get the generated article metadata
            article_data = {
                "domain": final_state.get("domain"),
                "topic": final_state.get("topic"),
                "title": final_state.get("title"),
                "description": final_state.get("description"),
                "slug": final_state.get("slug"),
                "date": date_str,
                "read_time": final_state.get("read_time"),
                "md_path": final_state.get("md_path"),
                "subtopics": final_state.get("subtopics", "")
            }
            
            # Try to read the generated content
            use_local = app_settings.r2.ACCOUNT_ID == "placeholder"
            if use_local:
                storage = LocalStorageService()
                slug = article_data.get("slug", "")
                domain_val = article_data.get("domain", "")
                
                if slug and domain_val:
                    content = storage.get_object(f"blogs/{domain_val}/{slug}.md")
                    if content:
                        article_data["content_preview"] = content[:500] + "..."
            
            logger.info(f"Blog generated successfully: {article_data.get('title')}")
            
            return {
                "success": True,
                "article": article_data
            }
            
        except Exception as e:
            logger.error(f"Blog generation failed: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_today_ist(self) -> str:
        """Get today's date in IST timezone (same as run.py)"""
        ist = timezone(timedelta(hours=5, minutes=30))
        return datetime.now(ist).strftime("%Y-%m-%d")
