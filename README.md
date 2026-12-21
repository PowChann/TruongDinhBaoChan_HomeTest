# Help-center sync bot (Gemini File Search)

Scrapes the public help-center articles to Markdown, uploads them to a Gemini
File Search store through the API, and re-syncs once a day, uploading only new
or changed articles. `ask.py` queries the store with the OptiBot system prompt.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.sample .env             # then fill in the three values (never commit .env)
```

`.env`: `GEMINI_API_KEY` (Google AI Studio, free plan), `GEMINI_MODEL`
(`gemini-3.5-flash-lite`), `FILE_SEARCH_STORE_NAME` (store display name).

## Run locally

```bash
python main.py                  # scrape -> diff by hash -> upload delta -> exit 0
python check_md.py              # quality check of articles/ (expects RESULT: OK)
python ask.py "How do I add a YouTube video?"
```

`main.py` ends with one line, e.g. `added=0 updated=0 skipped=399 failed=0`.
It exits 1 only if the run cannot start (e.g. missing `GEMINI_API_KEY`).

## Run with Docker

```bash
docker build -t optibot .
docker run --rm -e GEMINI_API_KEY=... -e FILE_SEARCH_STORE_NAME=... optibot
```

## Chunking strategy

512 tokens per chunk with 128 tokens of overlap (25%). Support articles are
short and step-based, so small chunks keep retrieval precise, and the overlap
stops a step from being cut in half at a boundary. I first wanted 800/200, but
the API rejected it (`max_tokens_per_chunk` must be between 0 and 512).
Chunk counts in the logs (about 1530 for 399 articles) are **estimates** made
with tiktoken; the API does not report them.

## Delta detection

State lives in the store itself: each document has `custom_metadata`
(`article_id`, `hash` = sha256 of the Markdown, `url`). A run compares hashes:
new id -> added, different hash -> updated (new version uploaded first, then
the old one deleted), same hash -> skipped. No local manifest or database.

## Daily job

GitHub Actions (`.github/workflows/daily.yml`), every day at 02:00 UTC and on
manual dispatch. Repository secrets: `GEMINI_API_KEY`, `FILE_SEARCH_STORE_NAME`.

Job logs: [successful run](https://github.com/PowChann/TruongDinhBaoChan_HomeTest/actions/runs/50714914077)
(GitHub asks you to sign in to view logs) and
[all runs](https://github.com/PowChann/TruongDinhBaoChan_HomeTest/actions/workflows/daily.yml).
The `main.py` step ends with `added=0 updated=0 skipped=399 failed=0`:

![Job log](docs/job-logs.png)

## Sample answer

Output of `python ask.py "How do I add a YouTube video?"` (taken from `ask.py`,
not from the AI Studio UI, which cannot attach this store):

![Sample answer](docs/sample-answer.png)

## Model

`gemini-3.5-flash-lite`: listed by the docs as File Search capable, available
to my free key, and it followed the prompt rules in my test (5 bullets, one
`Article URL:` line). Fallback considered: `gemini-3.6-flash` (free per the
pricing page, but my one test hit a 503, so it is untested).

## What I cut

- Bonus `eval.py` (pass/fail table for sample questions).
- No automated tests; verified by running `main.py` twice (`skipped=399`) and a
  simulated edit on a throwaway store (`updated=1`). The per-article failure
  path was not exercised.
- Only GitHub Actions for scheduling; no separate cloud platform.
