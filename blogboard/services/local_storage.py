import json
from pathlib import Path
from typing import Optional, List, Dict, Any

from blogboard.config.settings import app_settings


class LocalStorageService:
    """
    A local file system storage service for development/testing.
    Saves articles to blogboard/web directory instead of R2.
    """

    def __init__(self):
        """Initializes the local storage with web directory as base."""
        self.base_dir = Path(__file__).parent.parent / "web"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def get_object(self, key: str) -> Optional[str]:
        """Fetches raw string data from local file system."""
        try:
            file_path = self.base_dir / key
            if file_path.exists():
                return file_path.read_text(encoding="utf-8")
            return None
        except Exception as e:
            print(f"[ERROR] Error reading {key}: {e}")
            return None

    def put_object(self, key: str, data: str, content_type: str = "text/plain") -> bool:
        """Saves string data to local file system."""
        try:
            file_path = self.base_dir / key
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(data, encoding="utf-8")
            print(f"  ✅ Saved locally: {file_path}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save {key}: {e}")
            return False

    def get_json(self, key: str) -> Optional[List[Dict[str, Any]]]:
        """Fetches and parses JSON from local file system."""
        data = self.get_object(key)
        if data:
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                print(f"[WARN] Failed to decode JSON from {key}. Starting fresh.")
                return []
        return []

    def get_articles_json(self, domain: str) -> List[Dict[str, Any]]:
        """Specific helper to fetch the articles registry for a domain."""
        return self.get_json(f"blogs/{domain}/articles.json") or []

    def save_articles_json(self, domain: str, articles: List[Dict[str, Any]]) -> bool:
        """Specific helper to save the articles registry for a domain."""
        json_str = json.dumps(articles, indent=2, ensure_ascii=False)
        return self.put_object(f"blogs/{domain}/articles.json", json_str, content_type="application/json")

    def get_recent_history(self, domain: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Fetches the N most recent articles for a specific domain to give context."""
        articles = self.get_articles_json(domain)
        sorted_articles = sorted(articles, key=lambda x: x.get("date", ""), reverse=True)
        recent = sorted_articles[:limit]
        
        # Prune heavy data to save on prompt tokens
        return [{
            "title": a.get("title"),
            "topic": a.get("topic"),
            "subtopics": a.get("subtopics", "")
        } for a in recent]

    def get_all_domains_last_updated(self) -> Dict[str, str]:
        """Scans all domains (from config tags) and returns latest update dates."""
        latest_dates = {}
        for domain_slug in app_settings.tags.model_dump().keys():
            articles = self.get_articles_json(domain_slug)
            if not articles:
                latest_dates[domain_slug] = "Never"
            else:
                sorted_articles = sorted(articles, key=lambda x: x.get("date", ""), reverse=True)
                latest_dates[domain_slug] = sorted_articles[0].get("date", "Unknown")
        return latest_dates
