"""Report Markdown quality for the scraped help-center articles."""

import re
import sys
from pathlib import Path

ARTICLES_DIR = Path(__file__).resolve().parent / "articles"
MIN_FILES = 30
MIN_BODY_CHARS = 40

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)(?!`).*?(?<!`)\1")
HTML_TAG_RE = re.compile(
    r"</?(?:a|abbr|article|aside|b|blockquote|br|code|div|em|figcaption|figure|"
    r"footer|h[1-6]|header|hr|i|iframe|img|li|main|nav|ol|p|pre|script|section|"
    r"span|strong|style|table|tbody|td|th|thead|tr|ul|video|source)\b[^>\n]*>",
    re.IGNORECASE,
)


def visible_text(markdown: str) -> str:
    """Text outside fenced code blocks and inline code spans."""
    visible_lines: list[str] = []
    active_fence: str | None = None

    for line in markdown.splitlines():
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if active_fence is None:
                active_fence = marker
            elif marker[0] == active_fence[0] and len(marker) >= len(active_fence):
                active_fence = None
            continue
        if active_fence is None:
            visible_lines.append(INLINE_CODE_RE.sub("", line))

    return "\n".join(visible_lines)


def body_text(markdown: str) -> str:
    lines = markdown.splitlines()
    if len(lines) < 5:
        return ""
    return "\n".join(lines[4:-2]).strip()


def article_url_problem(markdown: str) -> str | None:
    lines = markdown.splitlines()
    if len(lines) < 5 or not lines[0].startswith("# "):
        return "missing title or Article URL lines"
    opening = lines[2]
    closing = lines[-1]
    if not opening.startswith("Article URL:") or not closing.startswith("Article URL:"):
        return "missing Article URL line"
    if opening != closing:
        return "opening and closing Article URL lines differ"
    if not opening.removeprefix("Article URL:").strip().startswith("http"):
        return "Article URL is empty"
    return None


def check_articles() -> int:
    paths = sorted(ARTICLES_DIR.glob("*.md"))
    leftover_html: list[str] = []
    missing_url: list[str] = []
    too_short: list[str] = []

    for path in paths:
        text = path.read_text(encoding="utf-8")
        if HTML_TAG_RE.search(visible_text(text)):
            leftover_html.append(path.name)
        problem = article_url_problem(text)
        if problem:
            missing_url.append(f"{path.name} ({problem})")
        if len(body_text(text)) < MIN_BODY_CHARS:
            too_short.append(path.name)

    print(f"files: {len(paths)} (need >= {MIN_FILES})")
    print(f"leftover_html: {len(leftover_html)}")
    print(f"article_url_problems: {len(missing_url)}")
    print(f"too_short: {len(too_short)} (body under {MIN_BODY_CHARS} characters)")

    for label, names in (
        ("leftover_html", leftover_html),
        ("article_url_problems", missing_url),
        ("too_short", too_short),
    ):
        for name in names[:30]:
            print(f"  {label}: {name}")
        if len(names) > 30:
            print(f"  {label}: ... {len(names) - 30} more")

    failed = (
        len(paths) < MIN_FILES
        or leftover_html
        or missing_url
        or too_short
    )
    print("RESULT: FAIL" if failed else "RESULT: OK")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(check_articles())
