# ai-github-daily

Daily AI/LLM project discovery and recommendation from GitHub.

## Triggers

- "discover new ai projects"
- "find llm tools on github"
- "github ai recommendations"
- "daily ai tools"
- "ai-github-daily"
- "推荐一些ai项目"
- "发现新ai工具"

## Commands

### Run Daily Discovery

```bash
cd /home/lishangli/repos/ai-github-daily
python3 src/ai_github_daily/cli.py run --top-n 20
```

### Search Specific Topics

```bash
python3 src/ai_github_daily/cli.py search "llm agent" --min-stars 100 --limit 20
```

### Search Multiple Keywords

```bash
python3 src/ai_github_daily/cli.py search "vector database" --min-stars 50
python3 src/ai_github_daily/cli.py search "rag pipeline" --min-stars 30
```

### Generate Report Only

```bash
python3 src/ai_github_daily/cli.py report
```

## Output

- **Markdown Report**: `reports/daily_YYYY-MM-DD.md`
- **JSON Data**: `reports/daily_YYYY-MM-DD.json`
- **SQLite Database**: `data/ai_github_daily.db` (future)

## Configuration

1. Copy example config:
```bash
cp config.example.yaml config.yaml
```

2. Set GitHub token (optional, increases rate limits):
```bash
export GITHUB_TOKEN="your-github-token"
```

Get your token at: https://github.com/settings/tokens

## Scoring System

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Popularity | 25% | Star count (logarithmic) |
| Growth | 25% | Recent star growth |
| Activity | 20% | Recent commits, issues |
| Relevance | 15% | AI/LLM topic matching |
| Quality | 15% | Documentation, practices |

## Categories

- 🌟 **Top Picks**: Highest scored projects
- 🆕 **New Projects**: Created within last 7 days
- 🚀 **Rising Stars**: High growth rate
- 📂 **By Topic**: LLM, Agents, RAG, Vector DB, Multimodal, etc.

## Safety

- ✅ All data stored locally
- ✅ No telemetry or tracking
- ✅ GitHub token optional
- ✅ Uses only standard Python library

## Example Usage

```
User: discover new ai projects
AI: Running daily discovery...
[Shows top AI/LLM projects from GitHub with scores and descriptions]

User: find llm inference tools on github
AI: Searching for "llm inference"...
[Shows relevant projects sorted by stars/score]
```