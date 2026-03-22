#!/usr/bin/env python3
"""
Daily run script for AI-GitHub-Daily.
Can be scheduled with cron or run manually.
"""

import sys
import os
from pathlib import Path

# Add src to path
script_dir = Path(__file__).parent
project_root = script_dir.parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from ai_github_daily.cli import cmd_run
import argparse


def main():
    parser = argparse.ArgumentParser(description="Daily AI/LLM project discovery")
    parser.add_argument("--top-n", type=int, default=20, help="Number of recommendations")
    parser.add_argument("--output-dir", default=str(project_root / "reports"), help="Output directory")
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    
    return cmd_run(args)


if __name__ == "__main__":
    sys.exit(main())