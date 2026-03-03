#!/usr/bin/env python3
"""Build the static site from JSON data + Jinja2 templates."""

import json
import os
import re
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

# Paths relative to project root
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "_data"
TEMPLATE_DIR = ROOT / "_templates"
ARTICLES_DIR = ROOT / "articles"


def slugify(date_str, title):
    """Create a URL-friendly slug from date and title."""
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    # Truncate long slugs
    if len(slug) > 60:
        slug = slug[:60].rsplit("-", 1)[0]
    return f"{date_str}-{slug}"


def load_articles():
    """Load all article JSON files from _data/."""
    articles = []
    if not DATA_DIR.exists():
        return articles
    for fp in sorted(DATA_DIR.glob("*.json"), reverse=True):
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["slug"] = fp.stem
        articles.append(data)
    # Sort by date descending
    articles.sort(key=lambda a: a.get("date", ""), reverse=True)
    return articles


def build():
    """Generate all HTML pages."""
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
    year = datetime.now().year
    articles = load_articles()

    # Ensure output directories exist
    ARTICLES_DIR.mkdir(exist_ok=True)

    # Build index.html
    tmpl = env.get_template("index.html")
    html = tmpl.render(articles=articles, root="", active="home", year=year)
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"  Built index.html ({len(articles)} articles)")

    # Build about.html
    tmpl = env.get_template("about.html")
    html = tmpl.render(root="", active="about", year=year)
    (ROOT / "about.html").write_text(html, encoding="utf-8")
    print("  Built about.html")

    # Build individual article pages
    tmpl = env.get_template("article.html")
    for article in articles:
        html = tmpl.render(article=article, root="../", active="", year=year)
        out_path = ARTICLES_DIR / f"{article['slug']}.html"
        out_path.write_text(html, encoding="utf-8")
        print(f"  Built articles/{article['slug']}.html")

    print(f"\nDone! {len(articles) + 2} pages generated.")


if __name__ == "__main__":
    build()
