"""Scrape help-center articles once, then exit."""

import sys

from scraper import scrape_articles


def main() -> int:
    try:
        count = scrape_articles()
    except Exception as exc:
        print(f"scrape failed: {exc}", file=sys.stderr)
        return 1
    print(f"articles_written={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
