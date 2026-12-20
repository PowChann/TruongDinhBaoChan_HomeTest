"""Gemini File Search store helpers for uploading and syncing Markdown articles."""

import hashlib
import math
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, TypeVar

import tiktoken
from google import genai
from google.genai import errors, types

DEFAULT_CHUNK_SIZE = 512
DEFAULT_CHUNK_OVERLAP = 128
POLL_INTERVAL_SECONDS = 5
MAX_RETRIES = 6
MAX_METADATA_LEN = 512

T = TypeVar("T")

DISPLAY_NAME_META_RE = re.compile(r"^id=([^|]+)\|h=([0-9a-f]{12,64})\|")
_ENCODER = None


def _get_encoder():
    global _ENCODER
    if _ENCODER is None:
        _ENCODER = tiktoken.get_encoding("cl100k_base")
    return _ENCODER


def make_client(api_key: str | None = None) -> genai.Client:
    """Create a Gemini client from GEMINI_API_KEY."""
    key = (api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if not key:
        raise ValueError("Missing GEMINI_API_KEY environment variable.")
    return genai.Client(api_key=key)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def estimate_chunks(
    text: str,
    max_tokens: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> int:
    """Estimate chunk count with tiktoken (the API does not expose chunk counts)."""
    total_tokens = len(_get_encoder().encode(text))
    if total_tokens == 0:
        return 0
    if total_tokens <= max_tokens:
        return 1
    step = max(1, max_tokens - overlap)
    return 1 + math.ceil((total_tokens - max_tokens) / step)


def parse_article_info(path: Path) -> dict[str, str]:
    """Read an article Markdown file and extract article_id, url, text, and hash."""
    text = path.read_text(encoding="utf-8")
    article_id = path.stem.split("-", 1)[0]
    url = ""
    for line in text.splitlines()[:5]:
        if line.startswith("Article URL:"):
            url = line.removeprefix("Article URL:").strip()
            break
    return {
        "article_id": article_id,
        "url": url[:MAX_METADATA_LEN],
        "text": text,
        "hash": sha256_text(text),
        "filename": path.name,
    }


def build_display_name(article_id: str, content_hash: str, filename: str) -> str:
    """Encode article_id and short hash into display_name as a metadata fallback."""
    prefix = f"id={article_id}|h={content_hash[:16]}|"
    return (prefix + filename)[:200]


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None)
        if code in (429, 500, 502, 503, 504):
            return True
    message = str(exc).upper()
    return "RESOURCE_EXHAUSTED" in message or "429" in message or "UNAVAILABLE" in message


def call_with_retry(fn: Callable[[], T], label: str) -> T:
    """Retry rate-limited (429) or transient server errors with exponential backoff."""
    delay = 5.0
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return fn()
        except Exception as exc:
            if not _is_retryable(exc) or attempt == MAX_RETRIES:
                raise
            print(f"  retry {attempt}/{MAX_RETRIES} for {label} after error: {exc} (sleep {delay:.0f}s)")
            time.sleep(delay)
            delay = min(delay * 2, 120.0)
    raise RuntimeError(f"Unreachable retry state for {label}")


def find_store_by_name(client: genai.Client, display_name: str) -> types.FileSearchStore | None:
    """Find an existing File Search store matching display_name."""
    for store in client.file_search_stores.list():
        if store.display_name == display_name:
            return store
    return None


def get_or_create_store(client: genai.Client, display_name: str) -> types.FileSearchStore:
    """Reuse an existing File Search store by display_name, or create it once."""
    existing = find_store_by_name(client, display_name)
    if existing is not None:
        print(f"reusing store: {existing.name} (display_name={existing.display_name})")
        return existing
    created = client.file_search_stores.create(config={"display_name": display_name})
    print(f"created store: {created.name} (display_name={created.display_name})")
    return created


def _extract_metadata(doc: types.Document) -> tuple[str | None, str | None, str | None]:
    """Read article_id, hash, and url from custom_metadata, falling back to display_name."""
    meta: dict[str, str] = {}
    for item in doc.custom_metadata or []:
        if item.key and item.string_value is not None:
            meta[item.key] = item.string_value

    article_id = meta.get("article_id")
    content_hash = meta.get("hash")
    url = meta.get("url")

    if (not article_id or not content_hash) and doc.display_name:
        match = DISPLAY_NAME_META_RE.match(doc.display_name)
        if match:
            article_id = article_id or match.group(1)
            content_hash = content_hash or match.group(2)

    return article_id, content_hash, url


def list_store_state(client: genai.Client, store_name: str) -> dict[str, dict[str, str]]:
    """List documents in the store and map article_id -> {hash, document_name, url}."""
    state: dict[str, dict[str, str]] = {}
    for doc in call_with_retry(
        lambda: list(client.file_search_stores.documents.list(parent=store_name)),
        "documents.list",
    ):
        article_id, content_hash, url = _extract_metadata(doc)
        if not article_id or not doc.name:
            continue
        state[article_id] = {
            "hash": content_hash or "",
            "document_name": doc.name,
            "url": url or "",
            "display_name": doc.display_name or "",
        }
    return state


def hash_matches(stored_hash: str, current_hash: str) -> bool:
    """Compare full sha256 hashes, or prefix when falling back to display_name."""
    if not stored_hash:
        return False
    if len(stored_hash) < len(current_hash):
        return current_hash.startswith(stored_hash)
    return stored_hash == current_hash


def upload_article(
    client: genai.Client,
    store_name: str,
    path: Path,
    *,
    max_tokens: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
    poll_interval: int = POLL_INTERVAL_SECONDS,
) -> dict[str, Any]:
    """Upload one Markdown file with chunking_config and custom_metadata, then wait."""
    info = parse_article_info(path)
    display_name = build_display_name(info["article_id"], info["hash"], info["filename"])
    custom_metadata = [
        {"key": "article_id", "string_value": info["article_id"][:MAX_METADATA_LEN]},
        {"key": "hash", "string_value": info["hash"][:MAX_METADATA_LEN]},
        {"key": "url", "string_value": info["url"][:MAX_METADATA_LEN]},
    ]
    config = {
        "display_name": display_name,
        "mime_type": "text/markdown",
        "custom_metadata": custom_metadata,
        "chunking_config": {
            "white_space_config": {
                "max_tokens_per_chunk": max_tokens,
                "max_overlap_tokens": overlap,
            }
        },
    }

    operation = call_with_retry(
        lambda: client.file_search_stores.upload_to_file_search_store(
            file_search_store_name=store_name,
            file=str(path),
            config=config,
        ),
        f"upload {path.name}",
    )

    while not operation.done:
        time.sleep(poll_interval)
        operation = call_with_retry(
            lambda: client.operations.get(operation),
            f"poll {path.name}",
        )

    if operation.error:
        raise RuntimeError(f"indexing failed for {path.name}: {operation.error}")

    doc_name = getattr(getattr(operation, "response", None), "document_name", None)
    chunk_est = estimate_chunks(info["text"], max_tokens=max_tokens, overlap=overlap)
    return {
        "article_id": info["article_id"],
        "document_name": doc_name,
        "display_name": display_name,
        "estimated_chunks": chunk_est,
    }


def delete_document(client: genai.Client, document_name: str) -> None:
    """Delete an old document (and its chunks) from a File Search store."""
    call_with_retry(
        lambda: client.file_search_stores.documents.delete(
            name=document_name,
            config={"force": True},
        ),
        f"delete {document_name}",
    )


def get_store_counts(client: genai.Client, store_name: str) -> dict[str, int]:
    """Fetch current document counts and byte size from the store."""
    store = call_with_retry(
        lambda: client.file_search_stores.get(name=store_name),
        "store.get",
    )
    return {
        "active": int(store.active_documents_count or 0),
        "pending": int(store.pending_documents_count or 0),
        "failed": int(store.failed_documents_count or 0),
        "size_bytes": int(store.size_bytes or 0),
    }


def sync_articles(
    client: genai.Client,
    store_name: str,
    paths: list[Path],
) -> dict[str, int]:
    """Upload only new or changed articles, comparing sha256 hashes with the store.

    ADDED: article_id not in the store. UPDATED: hash differs; the new version is
    uploaded first, then the old document is deleted. SKIPPED: hash is the same.
    A failure on one article is logged and the run continues.
    Chunk counts are tiktoken estimates because the API does not report them.
    """
    state = list_store_state(client, store_name)
    counts = {"added": 0, "updated": 0, "skipped": 0, "failed": 0, "estimated_chunks": 0}

    for number, path in enumerate(paths, start=1):
        info = parse_article_info(path)
        existing = state.get(info["article_id"])

        if existing and hash_matches(existing["hash"], info["hash"]):
            counts["skipped"] += 1
            continue

        status = "updated" if existing else "added"
        try:
            result = upload_article(client, store_name, path)
            if existing:
                delete_document(client, existing["document_name"])
        except Exception as exc:
            counts["failed"] += 1
            print(f"[{number}/{len(paths)}] FAILED {path.name}: {exc}")
            continue

        counts[status] += 1
        counts["estimated_chunks"] += result["estimated_chunks"]
        print(f"[{number}/{len(paths)}] {status.upper()} {path.name}")

    return counts
