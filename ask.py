"""Ask a question against the Gemini File Search store from the command line."""

import os
import sys

from dotenv import load_dotenv
from google.genai import errors, types

from prompts import SYSTEM_PROMPT
from store import call_with_retry, find_store_by_name, make_client


def _format_citations(response) -> list[str]:
    lines: list[str] = []
    candidates = getattr(response, "candidates", None) or []
    if not candidates:
        return lines
    grounding = getattr(candidates[0], "grounding_metadata", None)
    chunks = getattr(grounding, "grounding_chunks", None) or []
    seen: set[str] = set()

    for idx, chunk in enumerate(chunks, start=1):
        ctx = getattr(chunk, "retrieved_context", None)
        if ctx is None:
            continue
        doc_name = getattr(ctx, "document_name", None) or ""
        title = getattr(ctx, "title", None) or ""
        uri = getattr(ctx, "uri", None) or ""
        meta = getattr(ctx, "custom_metadata", None) or []
        meta_text = ", ".join(
            f"{m.key}={m.string_value}"
            for m in meta
            if getattr(m, "key", None) and getattr(m, "string_value", None) is not None
        )
        key = f"{doc_name}|{title}|{uri}|{meta_text}"
        if key in seen:
            continue
        seen.add(key)
        parts = [f"[{idx}]"]
        if title:
            parts.append(f"file={title}")
        if doc_name:
            parts.append(f"source={doc_name}")
        if uri:
            parts.append(f"uri={uri}")
        if meta_text:
            parts.append(f"meta=({meta_text})")
        lines.append(" ".join(parts))

    return lines


def main() -> int:
    load_dotenv()
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Usage: python ask.py "Your question here"', file=sys.stderr)
        return 1

    model = (os.getenv("GEMINI_MODEL") or "").strip()
    store_display_name = (os.getenv("FILE_SEARCH_STORE_NAME") or "").strip()
    if not model:
        print("Missing GEMINI_MODEL environment variable.", file=sys.stderr)
        return 1
    if not store_display_name:
        print("Missing FILE_SEARCH_STORE_NAME environment variable.", file=sys.stderr)
        return 1

    try:
        client = make_client()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    store = find_store_by_name(client, store_display_name)
    if store is None:
        print(
            f"File Search store not found: {store_display_name}",
            file=sys.stderr,
        )
        return 1

    try:
        response = call_with_retry(
            lambda: client.models.generate_content(
                model=model,
                contents=question,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    tools=[
                        types.Tool(
                            file_search=types.FileSearch(
                                file_search_store_names=[store.name]
                            )
                        )
                    ],
                ),
            ),
            "generate_content",
        )
    except errors.APIError as exc:
        print(f"Gemini request failed: {exc.code} {exc.status}: {exc.message}", file=sys.stderr)
        return 1

    print(f"Model: {model}")
    print(f"Store: {store.display_name} ({store.name})")
    print(f"\n=== Question ===\n{question}")
    print(f"\n=== Answer ===\n{(response.text or '').strip()}")
    print("\n=== Citations ===")
    citations = _format_citations(response)
    if citations:
        for line in citations:
            print(line)
    else:
        print("(no grounding citations returned)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
