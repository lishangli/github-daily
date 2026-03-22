#!/usr/bin/env python3
"""
AI-GitHub-Daily: Daily AI/LLM project discovery and recommendation.

Usage:
    ai-github-daily run                    # Full daily run
    ai-github-daily search "llm agent"     # Search by keyword
    ai-github-daily report                 # Generate report
    ai-github-daily stats                  # Show statistics
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.discoverer import GitHubDiscoverer
from core.scorer import RepositoryScorer
from report.generator import ReportGenerator


def cmd_run(args):
    """Run the full daily discovery pipeline."""
    print("🔍 AI-GitHub-Daily: Discovering AI/LLM projects...")
    print()
    
    # Initialize components
    token = os.environ.get("GITHUB_TOKEN")
    discoverer = GitHubDiscoverer(token=token)
    scorer = RepositoryScorer()
    report_gen = ReportGenerator(output_dir=args.output_dir)
    
    all_repos = []
    
    # Strategy 1: Topic-based search
    print("📋 Searching by AI/LLM topics...")
    ai_topics = [
        "llm", "large-language-model", "gpt", "chatgpt",
        "transformer", "huggingface", "langchain", "openai",
        "generative-ai", "prompt-engineering", "rag",
        "vector-database", "embedding", "fine-tuning",
        "multimodal", "ai-agent", "diffusion"
    ]
    
    for topic in ai_topics[:5]:  # Limit to avoid rate limits
        try:
            repos = discoverer.search_by_topic(topic, per_page=30)
            all_repos.extend(repos)
            print(f"   {topic}: {len(repos)} repos")
        except Exception as e:
            print(f"   {topic}: Error - {e}")
    
    # Strategy 2: Trending new repos
    print("\n🆕 Searching trending new projects...")
    try:
        trending = discoverer.search_trending(
            topics=["llm", "ai", "machine-learning"],
            days=7,
            per_page=50
        )
        all_repos.extend(trending)
        print(f"   Found {len(trending)} trending repos")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Deduplicate
    seen = set()
    unique_repos = []
    for repo in all_repos:
        repo_id = repo.get("id")
        if repo_id and repo_id not in seen:
            seen.add(repo_id)
            unique_repos.append(repo)
    
    print(f"\n📊 Total unique repos: {len(unique_repos)}")
    
    # Score repos
    print("\n⭐ Scoring repositories...")
    scored_repos = []
    for repo in unique_repos:
        scores = scorer.score(repo)
        repo.update(scores)
        scored_repos.append(repo)
    
    # Sort by final score
    scored_repos.sort(key=lambda x: x.get("final_score", 0), reverse=True)
    
    # Take top N
    top_repos = scored_repos[:args.top_n]
    
    # Generate report
    print("\n📝 Generating report...")
    date = datetime.now().strftime("%Y-%m-%d")
    report_path = report_gen.generate_daily_report(top_repos, date=date)
    
    print(f"\n✅ Done! Report saved to: {report_path}")
    
    # Print summary
    print("\n" + "="*60)
    print(f"TOP {min(5, len(top_repos))} RECOMMENDATIONS:")
    print("="*60)
    for i, repo in enumerate(top_repos[:5], 1):
        print(f"\n{i}. {repo.get('full_name')}")
        print(f"   ⭐ {repo.get('stargazers_count', 0):,} stars")
        print(f"   📊 Score: {repo.get('final_score', 0):.2f}")
        print(f"   📝 {repo.get('description', 'No description')[:60]}...")
    
    # Save JSON data
    json_path = Path(args.output_dir) / f"daily_{date}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(top_repos, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n📦 JSON data saved to: {json_path}")


def cmd_search(args):
    """Search GitHub for AI/LLM projects."""
    token = os.environ.get("GITHUB_TOKEN")
    discoverer = GitHubDiscoverer(token=token)
    
    print(f"🔍 Searching for: {args.query}")
    
    try:
        repos = discoverer.search_by_keywords(
            keywords=[args.query],
            min_stars=args.min_stars,
            per_page=args.limit
        )
        
        print(f"\nFound {len(repos)} repositories:\n")
        
        for i, repo in enumerate(repos, 1):
            print(f"{i}. {repo.get('full_name')}")
            print(f"   ⭐ {repo.get('stargazers_count', 0):,}")
            print(f"   {repo.get('description', 'No description')[:60]}...")
            print()
        
        # Save results
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(repos, f, ensure_ascii=False, indent=2, default=str)
            print(f"Results saved to: {args.output}")
            
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


def cmd_report(args):
    """Generate report from cached data."""
    print("📝 Generating report from cached data...")
    # Implementation would load from cache/DB
    print("This feature requires cached data. Run 'ai-github-daily run' first.")


def cmd_stats(args):
    """Show statistics."""
    print("📊 AI-GitHub-Daily Statistics")
    print()
    # Implementation would query the database
    print("Database: ./data/ai_github_daily.db")
    print("Reports: ./reports/")
    print()
    print("Run 'ai-github-daily run' to populate data.")


def main():
    parser = argparse.ArgumentParser(
        description="AI-GitHub-Daily: Daily AI/LLM project discovery",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run command
    p_run = subparsers.add_parser("run", help="Run daily discovery pipeline")
    p_run.add_argument("--top-n", type=int, default=20, help="Number of top recommendations")
    p_run.add_argument("--output-dir", default="./reports", help="Output directory")
    p_run.set_defaults(func=cmd_run)
    
    # Search command
    p_search = subparsers.add_parser("search", help="Search GitHub for projects")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--min-stars", type=int, default=0, help="Minimum stars")
    p_search.add_argument("--limit", type=int, default=20, help="Max results")
    p_search.add_argument("--output", "-o", help="Output file")
    p_search.set_defaults(func=cmd_search)
    
    # Report command
    p_report = subparsers.add_parser("report", help="Generate report from cache")
    p_report.set_defaults(func=cmd_report)
    
    # Stats command
    p_stats = subparsers.add_parser("stats", help="Show statistics")
    p_stats.set_defaults(func=cmd_stats)
    
    args = parser.parse_args()
    
    if args.command:
        return args.func(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())