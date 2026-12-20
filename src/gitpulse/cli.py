from __future__ import annotations

import argparse
import sys

from . import __version__
from .core import GitError, read_commits, summarize
from .report import render


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="gitpulse", description="Insights from git history.")
    p.add_argument("repo", nargs="?", default=".", help="path to a git repository (default: .)")
    p.add_argument("--since", help='only commits after this date, e.g. "6 months ago"')
    p.add_argument("--top", type=int, default=10, help="number of hotspot files (default 10)")
    p.add_argument("--format", choices=["text", "markdown", "json"], default="text")
    p.add_argument("--version", action="version", version=f"gitpulse {__version__}")
    a = p.parse_args(argv)
    try:
        commits = read_commits(a.repo, a.since)
    except GitError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(render(summarize(commits, a.top), a.format), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
