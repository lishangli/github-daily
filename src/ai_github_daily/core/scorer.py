"""
Repository Scoring System for AI/LLM projects.
"""

import math
from datetime import datetime, timedelta
from typing import Dict, Optional, Set


class RepositoryScorer:
    """
    Multi-dimensional scoring system for GitHub repositories.
    
    Scoring Dimensions:
    - Popularity (25%): Based on star count
    - Growth (25%): Based on recent star growth
    - Activity (20%): Based on recent commits and engagement
    - Relevance (15%): Based on AI/LLM topic matching
    - Quality (15%): Based on documentation and practices
    """
    
    # Scoring weights
    WEIGHTS = {
        'popularity': 0.25,
        'growth': 0.25,
        'activity': 0.20,
        'relevance': 0.15,
        'quality': 0.15
    }
    
    # AI/LLM related topics
    AI_TOPICS: Set[str] = {
        "llm", "large-language-model", "gpt", "chatgpt", "claude",
        "transformer", "huggingface", "langchain", "openai", "anthropic",
        "generative-ai", "prompt-engineering", "rag", 
        "retrieval-augmented-generation", "vector-database", "embedding", 
        "embeddings", "fine-tuning", "finetuning", "lora", "peft",
        "multimodal", "vision-language", "diffusion", "ai-agent", 
        "autonomous-agents", "text-to-image", "stable-diffusion",
        "text-to-speech", "speech-recognition", "machine-learning",
        "deep-learning", "neural-network", "pytorch", "tensorflow",
        "jax", "onnx", "nlp", "natural-language-processing",
        "computer-vision", "reinforcement-learning", "agents"
    }
    
    # AI/LLM keywords for relevance scoring
    AI_KEYWORDS: Set[str] = {
        "llm", "gpt", "chatgpt", "claude", "transformer", "bert",
        "ai", "artificial intelligence", "machine learning", 
        "deep learning", "neural", "nlp", "natural language",
        "embedding", "vector", "rag", "agent", "multimodal",
        "diffusion", "fine-tuning", "finetuning", "lora",
        "inference", "serving", "huggingface", "langchain",
        "openai", "anthropic", "attention", "tokenization"
    }
    
    def score(self, repo: dict, stars_history: Optional[Dict] = None) -> dict:
        """
        Calculate all scores for a repository.
        
        Args:
            repo: Repository dictionary from GitHub API
            stars_history: Optional dict of {date: star_count}
            
        Returns:
            Dictionary with all scores
        """
        popularity = self._score_popularity(repo.get("stargazers_count", 0))
        growth = self._score_growth(repo, stars_history)
        activity = self._score_activity(repo)
        relevance = self._score_relevance(repo)
        quality = self._score_quality(repo)
        
        final = (
            popularity * self.WEIGHTS['popularity'] +
            growth * self.WEIGHTS['growth'] +
            activity * self.WEIGHTS['activity'] +
            relevance * self.WEIGHTS['relevance'] +
            quality * self.WEIGHTS['quality']
        )
        
        return {
            'popularity_score': round(popularity, 2),
            'growth_score': round(growth, 2),
            'activity_score': round(activity, 2),
            'relevance_score': round(relevance, 2),
            'quality_score': round(quality, 2),
            'final_score': round(final, 2)
        }
    
    def _score_popularity(self, stars: int) -> float:
        """
        Score based on star count (logarithmic scale).
        
        Scale:
        - <50 stars: 0.5
        - 50+ stars: 1.0
        - 100+ stars: 1.3
        - 500+ stars: 2.0
        - 1K+ stars: 2.3
        - 5K+ stars: 3.0
        - 10K+ stars: 3.3
        - 50K+ stars: 4.0
        - 100K+ stars: 4.3
        - Max: 5.0
        """
        if stars < 50:
            return 0.5
        return min(5.0, 1.0 + math.log10(max(1, stars / 50)))
    
    def _score_growth(
        self, 
        repo: dict, 
        stars_history: Optional[Dict] = None
    ) -> float:
        """
        Score based on recent growth.
        
        If stars_history is available, calculate actual growth.
        Otherwise, estimate based on repo age and total stars.
        """
        if not stars_history:
            return self._estimate_growth(repo)
        
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        month_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        
        stars_today = stars_history.get(today, 0)
        stars_week_ago = stars_history.get(week_ago, stars_today)
        stars_month_ago = stars_history.get(month_ago, stars_today)
        
        if stars_week_ago == 0:
            return 5.0 if stars_today > 0 else 0.0
        
        growth_7d = (stars_today - stars_week_ago) / stars_week_ago
        growth_30d = (stars_today - stars_month_ago) / stars_month_ago
        
        # Normalize to 0-5 scale
        score_7d = min(5.0, growth_7d * 10)  # 50% growth = 5.0
        score_30d = min(5.0, growth_30d * 5)  # 100% growth = 5.0
        
        return score_7d * 0.4 + score_30d * 0.6
    
    def _estimate_growth(self, repo: dict) -> float:
        """Estimate growth score based on repo age and stars."""
        created_str = repo.get("created_at", "")
        if not created_str:
            return 1.0
        
        try:
            created = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
            age_days = (datetime.now(created.tzinfo) - created).days
        except Exception:
            return 1.0
        
        stars = repo.get("stargazers_count", 0)
        
        # New repos with good star count
        if age_days < 7:
            return min(5.0, stars / 20)
        elif age_days < 30:
            return min(5.0, stars / 100)
        elif age_days < 90:
            return min(4.0, stars / 300)
        else:
            # Older repos - moderate growth score
            return 1.5 if stars > 1000 else 1.0
    
    def _score_activity(self, repo: dict) -> float:
        """
        Score based on recent activity.
        
        Factors:
        - Time since last update
        - Time since last push
        - Open issues count
        """
        score = 0.0
        
        # Check last update time
        updated_str = repo.get("updated_at", "")
        if updated_str:
            try:
                updated = datetime.fromisoformat(updated_str.replace("Z", "+00:00"))
                days_since_update = (datetime.now(updated.tzinfo) - updated).days
                
                if days_since_update <= 7:
                    score += 2.0
                elif days_since_update <= 30:
                    score += 1.5
                elif days_since_update <= 90:
                    score += 1.0
                else:
                    score += 0.3
            except Exception:
                score += 0.5
        
        # Check open issues
        open_issues = repo.get("open_issues_count", 0)
        if open_issues > 0:
            score += min(1.0, open_issues / 10)
        
        # Check forks (indicates community engagement)
        forks = repo.get("forks_count", 0)
        if forks > 10:
            score += 0.5
        if forks > 100:
            score += 0.5
        
        return min(5.0, score)
    
    def _score_relevance(self, repo: dict) -> float:
        """
        Score based on AI/LLM relevance.
        
        Factors:
        - Topic matching
        - Description keywords
        - Name keywords
        """
        score = 0.0
        
        # Check topics
        topics = set(t.lower() for t in repo.get("topics", []))
        matched_topics = topics & self.AI_TOPICS
        score += min(2.5, len(matched_topics) * 0.5)
        
        # Check description
        description = (repo.get("description") or "").lower()
        for keyword in self.AI_KEYWORDS:
            if keyword in description:
                score += 0.3
        
        # Check name
        name = repo.get("name", "").lower()
        for keyword in self.AI_KEYWORDS:
            if keyword in name:
                score += 0.2
        
        return min(5.0, score)
    
    def _score_quality(self, repo: dict) -> float:
        """
        Score based on project quality indicators.
        
        Factors:
        - Has description
        - Has license
        - Has homepage
        - Has topics
        - Fork count
        """
        score = 0.0
        
        # Has description
        if repo.get("description"):
            score += 1.0
        
        # Has license
        if repo.get("license"):
            score += 0.5
        
        # Has homepage/documentation
        if repo.get("homepage"):
            score += 0.5
        
        # Has topics (good categorization)
        if repo.get("topics"):
            score += 0.5
        
        # Fork count indicates community interest
        forks = repo.get("forks_count", 0)
        if forks > 10:
            score += 0.5
        if forks > 100:
            score += 0.5
        
        # Watchers count
        watchers = repo.get("watchers_count", 0)
        if watchers > 100:
            score += 0.5
        if watchers > 1000:
            score += 0.5
        
        return min(5.0, score)