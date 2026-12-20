"""Download published help-center articles and save them as Markdown."""

import re
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

ARTICLES_URL = (
    "https://support.optisigns.com/api/v2/help_center/en-us/articles.json?per_page=100"
)
SITE_ORIGIN = "https://support.optisigns.com"
ARTICLES_DIR = Path(__file__).resolve().parent / "articles"
DROP_TAGS = ["script", "style", "img", "iframe", "nav"]
MAX_TRIES = 5
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)(?!`).*?(?<!`)\1")
LITERAL_HTML_RE = re.compile(
    r"<(iframe|script|style|video|audio|object|embed)\b[^>]*>.*?</\1>",
    re.IGNORECASE,
)


def _wrap_literal_html_segment(text: str) -> str:
    """Wrap literal HTML examples outside code spans in inline code."""

    def repl(match: re.Match[str]) -> str:
        snippet = match.group(0).replace(r"\_", "_").replace("**", "")
        fence = "``" if "`" in snippet else "`"
        if snippet.startswith("`") or snippet.endswith("`"):
            return f"{fence} {snippet} {fence}"
        return f"{fence}{snippet}{fence}"

    parts: list[str] = []
    pos = 0
    for code_match in INLINE_CODE_RE.finditer(text):
        parts.append(LITERAL_HTML_RE.sub(repl, text[pos : code_match.start()]))
        parts.append(code_match.group(0))
        pos = code_match.end()
    parts.append(LITERAL_HTML_RE.sub(repl, text[pos:]))
    return "".join(parts)


def wrap_literal_html(markdown: str) -> str:
    """Keep literal HTML embed snippets inside Markdown inline code."""
    lines: list[str] = []
    active_fence: str | None = None

    for line in markdown.splitlines():
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if active_fence is None:
                active_fence = marker
            elif marker[0] == active_fence[0] and len(marker) >= len(active_fence):
                active_fence = None
            lines.append(line)
            continue

        if active_fence is not None:
            lines.append(line)
            continue

        lines.append(_wrap_literal_html_segment(line))

    return "\n".join(lines)


def fetch_json(url: str) -> dict:
    """GET JSON, retrying on rate limits, server errors, and dropped connections."""
    delay_seconds = 1.0
    last_error: Exception | None = None

    for _ in range(MAX_TRIES):
        try:
            response = requests.get(
                url,
                timeout=30,
                headers={"User-Agent": "help-center-sync", "Accept": "application/json"},
            )
            if response.status_code == 429 or response.status_code >= 500:
                last_error = requests.HTTPError(
                    f"HTTP {response.status_code} for {url}",
                    response=response,
                )
            else:
                response.raise_for_status()
                return response.json()
        except requests.RequestException as exc:
            last_error = exc

        time.sleep(delay_seconds)
        delay_seconds *= 2

    raise RuntimeError(f"could not fetch {url} after {MAX_TRIES} tries") from last_error


def iter_published_articles():
    """Follow next_page until it is null. Skip drafts."""
    url = ARTICLES_URL
    page_number = 0

    while url:
        payload = fetch_json(url)
        page_number += 1
        articles = payload.get("articles") or []
        print(f"fetched page {page_number}: {len(articles)} articles")
        for article in articles:
            if article.get("draft"):
                continue
            yield article
        url = payload.get("next_page")


def html_to_markdown(html: str) -> str:
    """Turn article HTML into Markdown. Drop media and chrome. Keep headings, lists, code, links."""
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup.find_all(DROP_TAGS):
        tag.decompose()

    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if not isinstance(href, str):
            continue
        if href.startswith("/") and not href.startswith("//"):
            anchor["href"] = SITE_ORIGIN + href
        elif href.startswith("//"):
            anchor["href"] = "https:" + href

    text = markdownify(str(soup), heading_style="ATX", bullets="-")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = wrap_literal_html(text)
    return text.strip()


def filename_for(article: dict) -> str:
    article_id = str(article["id"])
    tail = urlsplit(article.get("html_url") or "").path.rstrip("/").split("/")[-1]
    prefix = f"{article_id}-"
    slug = tail[len(prefix) :] if tail.startswith(prefix) else tail
    slug = re.sub(r'[<>:"/\\|?*]', "", slug).strip(" .") or "article"
    return f"{article_id}-{slug[:120]}.md"


def render_article(article: dict) -> str:
    title = " ".join((article.get("title") or "Untitled").split())
    article_url = article.get("html_url") or ""
    body = html_to_markdown(article.get("body") or "")
    return (
        f"# {title}\n\n"
        f"Article URL: {article_url}\n\n"
        f"{body}\n\n"
        f"Article URL: {article_url}\n"
    )


def scrape_articles() -> int:
    """Write one Markdown file per published article. Replace stale files in articles/."""
    ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    written_names: set[str] = set()

    for article in iter_published_articles():
        path = ARTICLES_DIR / filename_for(article)
        path.write_text(render_article(article), encoding="utf-8", newline="\n")
        written_names.add(path.name)

    for old_path in ARTICLES_DIR.glob("*.md"):
        if old_path.name not in written_names:
            old_path.unlink()

    return len(written_names)
