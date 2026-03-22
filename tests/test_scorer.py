"""Tests for the scorer module."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ai_github_daily.core.scorer import RepositoryScorer


def test_scorer_basic():
    """Test basic scoring functionality."""
    scorer = RepositoryScorer()
    
    repo = {
        "full_name": "test/repo",
        "stargazers_count": 1000,
        "description": "A great LLM project for AI agents",
        "topics": ["llm", "ai-agent", "rag"],
        "language": "Python",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2025-03-20T00:00:00Z",
        "open_issues_count": 50,
        "forks_count": 100,
        "license": {"name": "MIT"},
    }
    
    scores = scorer.score(repo)
    
    assert "final_score" in scores
    assert 0 <= scores["final_score"] <= 5
    assert scores["relevance_score"] > 0  # Should match AI topics


def test_scorer_popularity():
    """Test popularity scoring."""
    scorer = RepositoryScorer()
    
    # Low stars
    score1 = scorer._score_popularity(10)
    assert score1 < 1.0
    
    # Medium stars
    score2 = scorer._score_popularity(1000)
    assert 1.0 < score2 < 3.0
    
    # High stars
    score3 = scorer._score_popularity(10000)
    assert score3 > score2


def test_scorer_relevance():
    """Test relevance scoring with AI topics."""
    scorer = RepositoryScorer()
    
    # Repo with AI topics
    repo1 = {
        "topics": ["llm", "transformer", "gpt"],
        "description": "A large language model project",
        "name": "awesome-llm-tool"
    }
    score1 = scorer._score_relevance(repo1)
    
    # Repo without AI topics
    repo2 = {
        "topics": ["web", "frontend"],
        "description": "A web framework",
        "name": "web-framework"
    }
    score2 = scorer._score_relevance(repo2)
    
    assert score1 > score2


if __name__ == "__main__":
    test_scorer_basic()
    test_scorer_popularity()
    test_scorer_relevance()
    print("✅ All tests passed!")