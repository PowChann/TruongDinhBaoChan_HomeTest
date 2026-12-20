"""Daily job: scrape help-center articles, upload only new or changed ones, then exit."""

import os
import sys

from dotenv import load_dotenv

import store
from scraper import ARTICLES_DIR, scrape_articles


def main() -> int:
    load_dotenv()
    store_name = (os.getenv("FILE_SEARCH_STORE_NAME") or "").strip()
    if not store_name:
        print("Missing FILE_SEARCH_STORE_NAME environment variable.", file=sys.stderr)
        return 1
    try:
        client = store.make_client()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    try:
        scraped = scrape_articles()
        file_store = store.get_or_create_store(client, store_name)
    except Exception as exc:
        print(f"could not start the run: {exc}", file=sys.stderr)
        return 1

    counts = store.sync_articles(client, file_store.name, sorted(ARTICLES_DIR.glob("*.md")))
    print(
        f"added={counts['added']} updated={counts['updated']} "
        f"skipped={counts['skipped']} failed={counts['failed']} "
        f"files={scraped} chunks~{counts['estimated_chunks']} (estimate, uploaded this run)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
