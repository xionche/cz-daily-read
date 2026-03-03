#!/usr/bin/env python3
"""Fetch and filter recent articles from journal RSS feeds.

Usage:
    python tools/fetch_rss.py              # fetch from all journals
    python tools/fetch_rss.py --journal 1  # fetch from a specific journal (by number)
"""

import argparse
import re
import textwrap

import feedparser

# ── Journal RSS Feeds ──
# Each entry: (journal_name, feed_url)
# These are RSS/Atom feeds for recent articles from Q2+ JCR journals
# relevant to critical zone, near-surface geophysics, and hydrology.
JOURNALS = [
    (
        "Water Resources Research",
        "https://agupubs.onlinelibrary.wiley.com/feed/19447973/most-recent",
    ),
    (
        "Journal of Hydrology",
        "https://rss.sciencedirect.com/publication/science/00221694",
    ),
    (
        "Hydrology and Earth System Sciences",
        "https://hess.copernicus.org/xml/rss2_0.xml",
    ),
    (
        "Vadose Zone Journal",
        "https://acsess.onlinelibrary.wiley.com/feed/15391663/most-recent",
    ),
    (
        "Geophysics",
        "https://pubs.geoscienceworld.org/rss/site_5/advanceAccess.xml",
    ),
    (
        "Near Surface Geophysics",
        "https://onlinelibrary.wiley.com/feed/18730604/most-recent",
    ),
    (
        "Advances in Water Resources",
        "https://rss.sciencedirect.com/publication/science/03091708",
    ),
    (
        "JGR: Earth Surface",
        "https://agupubs.onlinelibrary.wiley.com/feed/21699011/most-recent",
    ),
    (
        "Hydrogeology Journal",
        "https://link.springer.com/search.rss?search-within=Journal&facet-journal-id=10040&query=",
    ),
    (
        "Environmental Modelling & Software",
        "https://rss.sciencedirect.com/publication/science/13648152",
    ),
]

# ── Keywords for filtering ──
KEYWORDS = [
    r"critical\s*zone",
    r"geophys",
    r"hydrol",
    r"\bERT\b",
    r"resistiv",
    r"groundwater",
    r"vadose",
    r"subsurface",
    r"watershed",
    r"soil\s*moisture",
    r"seismic",
    r"\bGPR\b",
    r"permea",
    r"aquifer",
    r"recharge",
    r"unsaturated",
    r"porosity",
    r"conductiv",
    r"tracer",
    r"infiltrat",
]

KEYWORD_PATTERN = re.compile("|".join(KEYWORDS), re.IGNORECASE)


def matches_keywords(text):
    """Check if text matches any of the research keywords."""
    return bool(KEYWORD_PATTERN.search(text))


def clean_html(text):
    """Strip HTML tags from a string."""
    return re.sub(r"<[^>]+>", "", text) if text else ""


def fetch_journal(name, url):
    """Fetch and parse a single journal feed."""
    print(f"  Fetching {name}...")
    feed = feedparser.parse(url)
    results = []
    for entry in feed.entries:
        title = clean_html(entry.get("title", ""))
        summary = clean_html(entry.get("summary", entry.get("description", "")))
        combined = f"{title} {summary}"

        if not matches_keywords(combined):
            continue

        # Extract DOI if available
        doi = ""
        link = entry.get("link", "")
        if "doi.org" in link:
            doi = link.split("doi.org/")[-1]
        elif entry.get("prism_doi"):
            doi = entry["prism_doi"]
        elif entry.get("dc_identifier", "").startswith("10."):
            doi = entry["dc_identifier"]

        # Extract authors
        authors = []
        if "authors" in entry:
            authors = [a.get("name", "") for a in entry["authors"]]
        elif "author" in entry:
            authors = [entry["author"]]

        # Extract date
        date = entry.get("published", entry.get("updated", ""))

        results.append(
            {
                "title": title,
                "authors": authors,
                "journal": name,
                "date": date,
                "doi": doi,
                "url": link,
                "abstract": summary[:500],
            }
        )
    return results


def display_results(articles):
    """Display filtered articles for user selection."""
    if not articles:
        print("\nNo matching articles found. Try broadening your search or check again later.")
        return

    print(f"\n{'='*80}")
    print(f"  Found {len(articles)} matching articles")
    print(f"{'='*80}\n")

    for i, a in enumerate(articles, 1):
        authors_str = ", ".join(a["authors"][:3])
        if len(a["authors"]) > 3:
            authors_str += " et al."
        print(f"[{i}] {a['title']}")
        print(f"    Journal:  {a['journal']}")
        if authors_str:
            print(f"    Authors:  {authors_str}")
        if a["date"]:
            print(f"    Date:     {a['date']}")
        if a["doi"]:
            print(f"    DOI:      {a['doi']}")
        if a["abstract"]:
            wrapped = textwrap.fill(a["abstract"][:200] + "...", width=76, initial_indent="    Abstract: ", subsequent_indent="              ")
            print(wrapped)
        print()

    return articles


def main():
    parser = argparse.ArgumentParser(description="Fetch recent papers from journal RSS feeds")
    parser.add_argument("--journal", "-j", type=int, help="Fetch from a specific journal (1-based index)")
    parser.add_argument("--no-filter", action="store_true", help="Show all articles, not just keyword matches")
    parser.add_argument("--list", "-l", action="store_true", help="List available journals")
    args = parser.parse_args()

    if args.list:
        print("\nAvailable journals:")
        for i, (name, _) in enumerate(JOURNALS, 1):
            print(f"  [{i}] {name}")
        return

    print("\nFetching articles from journal RSS feeds...\n")

    all_articles = []
    if args.journal:
        idx = args.journal - 1
        if 0 <= idx < len(JOURNALS):
            name, url = JOURNALS[idx]
            all_articles = fetch_journal(name, url)
        else:
            print(f"Invalid journal number. Use --list to see available journals (1-{len(JOURNALS)}).")
            return
    else:
        for name, url in JOURNALS:
            try:
                articles = fetch_journal(name, url)
                all_articles.extend(articles)
            except Exception as e:
                print(f"  Warning: Failed to fetch {name}: {e}")

    display_results(all_articles)


if __name__ == "__main__":
    main()
