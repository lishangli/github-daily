#!/bin/bash
# Quick start script for AI-GitHub-Daily

set -e

cd "$(dirname "$0")"

echo "🤖 AI-GitHub-Daily - Quick Start"
echo "================================"
echo ""

# Check if GITHUB_TOKEN is set
if [ -z "$GITHUB_TOKEN" ]; then
    echo "⚠️  GITHUB_TOKEN not set. Rate limits will be lower."
    echo "   Get your token at: https://github.com/settings/tokens"
    echo "   Then: export GITHUB_TOKEN=your_token"
    echo ""
fi

# Create necessary directories
mkdir -p reports data

# Run based on argument
case "${1:-run}" in
    run)
        echo "🔍 Running daily discovery..."
        python3 src/ai_github_daily/cli.py run --top-n "${2:-20}" --output-dir reports
        ;;
    search)
        if [ -z "$2" ]; then
            echo "Usage: ./run.sh search \"query\""
            exit 1
        fi
        echo "🔍 Searching for: $2"
        python3 src/ai_github_daily/cli.py search "$2" --limit "${3:-20}"
        ;;
    test)
        echo "🧪 Running tests..."
        python3 tests/test_scorer.py
        ;;
    help|--help|-h)
        echo "Usage: ./run.sh [command]"
        echo ""
        echo "Commands:"
        echo "  run [N]       Run daily discovery (top N recommendations, default 20)"
        echo "  search QUERY  Search GitHub for projects"
        echo "  test          Run tests"
        echo "  help          Show this help"
        ;;
    *)
        python3 src/ai_github_daily/cli.py "$@"
        ;;
esac