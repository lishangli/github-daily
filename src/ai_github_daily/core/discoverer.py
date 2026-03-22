"""
GitHub Repository Discoverer for AI/LLM projects.
"""

import os
import time
import base64
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import urllib.request
import urllib.parse
import urllib.error
import json


class GitHubDiscoverer:
    """Discover AI/LLM projects from GitHub."""
    
    API_BASE = "https://api.github.com"
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize the discoverer.
        
        Args:
            token: GitHub Personal Access Token (optional, increases rate limits)
        """
        self.token = token or os.environ.get("GITHUB_TOKEN")
    
    def _make_request(self, url: str, params: Dict = None, timeout: int = 30) -> dict:
        """Make a GitHub API request."""
        if params:
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-GitHub-Daily/1.0"
        }
        
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        
        request = urllib.request.Request(url, headers=headers)
        
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 403:
                raise Exception("Rate limit exceeded. Consider setting GITHUB_TOKEN.")
            raise Exception(f"HTTP Error {e.code}: {e.reason}")
        except urllib.error.URLError as e:
            raise Exception(f"URL Error: {e.reason}")
    
    def search_by_topic(
        self,
        topic: str,
        sort: str = "stars",
        order: str = "desc",
        per_page: int = 100,
        page: int = 1
    ) -> List[dict]:
        """
        Search repositories by topic.
        
        Args:
            topic: GitHub topic to search
            sort: Sort by (stars, forks, updated)
            order: Sort order (asc, desc)
            per_page: Results per page (max 100)
            page: Page number
            
        Returns:
            List of repository dictionaries
        """
        url = f"{self.API_BASE}/search/repositories"
        params = {
            "q": f"topic:{topic}",
            "sort": sort,
            "order": order,
            "per_page": per_page,
            "page": page
        }
        
        data = self._make_request(url, params)
        return data.get("items", [])
    
    def search_by_keywords(
        self,
        keywords: List[str],
        created_after: Optional[datetime] = None,
        min_stars: int = 0,
        language: Optional[str] = None,
        per_page: int = 100
    ) -> List[dict]:
        """
        Search repositories by keywords with filters.
        
        Args:
            keywords: List of keywords to search
            created_after: Only repos created after this date
            min_stars: Minimum number of stars
            language: Filter by programming language
            per_page: Results per page
            
        Returns:
            List of repository dictionaries
        """
        query_parts = []
        
        # Add keywords (OR logic)
        query_parts.append(" OR ".join(keywords))
        
        # Add filters
        if created_after:
            query_parts.append(f"created:>{created_after.strftime('%Y-%m-%d')}")
        
        if min_stars > 0:
            query_parts.append(f"stars:>={min_stars}")
        
        if language:
            query_parts.append(f"language:{language}")
        
        query = " ".join(query_parts)
        
        url = f"{self.API_BASE}/search/repositories"
        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": per_page
        }
        
        data = self._make_request(url, params)
        return data.get("items", [])
    
    def search_trending(
        self,
        topics: List[str],
        days: int = 7,
        per_page: int = 100
    ) -> List[dict]:
        """
        Search trending new repositories.
        
        Args:
            topics: List of topics to search
            days: Number of days to look back
            per_page: Results per page
            
        Returns:
            List of repository dictionaries
        """
        since = datetime.now() - timedelta(days=days)
        
        # Build query with topics (OR logic) and date filter
        topic_query = " OR ".join([f"topic:{t}" for t in topics])
        query = f"({topic_query}) created:>{since.strftime('%Y-%m-%d')}"
        
        url = f"{self.API_BASE}/search/repositories"
        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": per_page
        }
        
        data = self._make_request(url, params)
        return data.get("items", [])
    
    def search_high_growth(
        self,
        topics: List[str],
        min_stars: int = 100,
        days: int = 30,
        per_page: int = 100
    ) -> List[dict]:
        """
        Search for high-growth repositories created in the last N days.
        
        Args:
            topics: List of topics to search
            min_stars: Minimum star count
            days: Number of days to look back
            per_page: Results per page
            
        Returns:
            List of repository dictionaries
        """
        since = datetime.now() - timedelta(days=days)
        
        topic_query = " OR ".join([f"topic:{t}" for t in topics])
        query = f"({topic_query}) created:>{since.strftime('%Y-%m-%d')} stars:>={min_stars}"
        
        url = f"{self.API_BASE}/search/repositories"
        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": per_page
        }
        
        data = self._make_request(url, params)
        return data.get("items", [])
    
    def get_repo_details(self, owner: str, repo: str) -> dict:
        """
        Get detailed repository information.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Repository dictionary
        """
        url = f"{self.API_BASE}/repos/{owner}/{repo}"
        return self._make_request(url)
    
    def get_repo_readme(self, owner: str, repo: str) -> Optional[str]:
        """
        Get repository README content.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            README content or None
        """
        url = f"{self.API_BASE}/repos/{owner}/{repo}/readme"
        
        try:
            headers = {
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "AI-GitHub-Daily/1.0"
            }
            if self.token:
                headers["Authorization"] = f"token {self.token}"
            
            request = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
                content = data.get("content", "")
                return base64.b64decode(content).decode("utf-8")
        except Exception:
            return None
    
    def get_repo_topics(self, owner: str, repo: str) -> List[str]:
        """
        Get repository topics.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            List of topics
        """
        url = f"{self.API_BASE}/repos/{owner}/{repo}/topics"
        
        try:
            headers = {
                "Accept": "application/vnd.github.mercy-preview+json",
                "User-Agent": "AI-GitHub-Daily/1.0"
            }
            if self.token:
                headers["Authorization"] = f"token {self.token}"
            
            request = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
                return data.get("names", [])
        except Exception:
            return []