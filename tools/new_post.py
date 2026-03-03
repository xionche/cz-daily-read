#!/usr/bin/env python3
"""Create a new article summary post.

Usage:
    python tools/new_post.py                    # interactive mode
    python tools/new_post.py --from-rss         # pick from RSS results first
    python tools/new_post.py --title "Title"    # quick-create with title
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "_data"


def slugify(date_str, title):
    """Create a URL-friendly slug from date and title."""
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    if len(slug) > 60:
        slug = slug[:60].rsplit("-", 1)[0]
    return f"{date_str}-{slug}"


def prompt_input(label, default=""):
    """Prompt user for input with an optional default."""
    if default:
        val = input(f"  {label} [{default}]: ").strip()
        return val if val else default
    else:
        return input(f"  {label}: ").strip()


def create_post(title="", authors=None, journal="", doi="", url="", keywords=None):
    """Create a new post JSON file."""
    DATA_DIR.mkdir(exist_ok=True)
    today = date.today().isoformat()

    print("\n  === New Article Summary ===\n")

    if not title:
        title = prompt_input("Article title")
    else:
        print(f"  Title: {title}")

    if not authors:
        authors_str = prompt_input("Authors (comma-separated)")
        authors = [a.strip() for a in authors_str.split(",") if a.strip()]
    else:
        print(f"  Authors: {', '.join(authors)}")

    if not journal:
        journal = prompt_input("Journal name")
    else:
        print(f"  Journal: {journal}")

    if not doi:
        doi = prompt_input("DOI (e.g., 10.1029/2024WR037000)", "")

    if not url and doi:
        url = f"https://doi.org/{doi}"

    if not keywords:
        kw_str = prompt_input("Keywords (comma-separated)", "critical zone, hydrological modeling")
        keywords = [k.strip() for k in kw_str.split(",") if k.strip()]

    # Number of figures
    num_figs_str = prompt_input("Number of key figures to discuss", "3")
    try:
        num_figs = int(num_figs_str)
    except ValueError:
        num_figs = 3

    # Build article data
    slug = slugify(today, title)
    img_dir = ROOT / "images"
    img_dir.mkdir(exist_ok=True)

    article = {
        "date": today,
        "title": title,
        "authors": authors,
        "journal": journal,
        "doi": doi,
        "url": url,
        "keywords": keywords,
        "background": "TODO: What is the scientific question? What gap in knowledge does this paper address?",
        "method": "TODO: What methods did the authors use? (e.g., field surveys, numerical modeling, data analysis)",
        "conclusions": "TODO: What are the main findings and their significance?",
        "figures": [
            {
                "number": i + 1,
                "image": f"images/{slug}-fig{i + 1}.png",
                "description": f"TODO: Describe Figure {i + 1} — what it shows and why it matters.",
            }
            for i in range(num_figs)
        ],
    }
    filepath = DATA_DIR / f"{slug}.json"

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(article, f, indent=2, ensure_ascii=False)

    print(f"\n  Created: {filepath.relative_to(ROOT)}")
    print(f"\n  Next steps:")
    print(f"  1. Edit the JSON file to fill in background, method, and conclusions")
    print(f"  2. Save figure images to images/{slug}-fig1.png, fig2.png, etc.")
    print(f"  3. Run: python tools/build.py\n")

    return filepath


def from_rss():
    """Run fetch_rss.py and let user pick an article to create a post from."""
    fetch_script = ROOT / "tools" / "fetch_rss.py"

    # Import and run fetch_rss to get articles
    sys.path.insert(0, str(fetch_script.parent))
    from fetch_rss import JOURNALS, fetch_journal, display_results

    print("\nFetching articles from journal RSS feeds...\n")
    all_articles = []
    for name, url in JOURNALS:
        try:
            articles = fetch_journal(name, url)
            all_articles.extend(articles)
        except Exception as e:
            print(f"  Warning: Failed to fetch {name}: {e}")

    if not all_articles:
        print("No articles found.")
        return

    display_results(all_articles)

    choice = input("Select an article number (or 'q' to quit): ").strip()
    if choice.lower() == "q":
        return

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(all_articles):
            a = all_articles[idx]
            create_post(
                title=a["title"],
                authors=a["authors"],
                journal=a["journal"],
                doi=a["doi"],
                url=a["url"],
            )
        else:
            print("Invalid selection.")
    except ValueError:
        print("Invalid input.")


def main():
    parser = argparse.ArgumentParser(description="Create a new article summary post")
    parser.add_argument("--from-rss", action="store_true", help="Pick article from RSS feeds")
    parser.add_argument("--title", type=str, help="Article title (skip interactive prompt)")
    args = parser.parse_args()

    if args.from_rss:
        from_rss()
    elif args.title:
        create_post(title=args.title)
    else:
        create_post()


if __name__ == "__main__":
    main()
