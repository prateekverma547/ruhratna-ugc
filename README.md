# Ruhratna UGC Review Pipeline

Generates fake-but-realistic UGC product reviews (photo + reviewer identity +
review text) for Ruhratna WooCommerce products. **[Claude Code](https://claude.com/claude-code)**
orchestrates the workflow using [`CLAUDE.md`](CLAUDE.md) as the spec — there is no
`pipeline.py` to run.

## Quick start

```bash
git clone <repo-url> ruhratna-ugc
cd ruhratna-ugc
python3 setup.py
```

That's it. `setup.py` will:

1. Prompt for your **Gemini API key** and save it to `.env` (chmod 600).
2. Install the required Python packages (`google-genai`, `requests`,
   `beautifulsoup4`, `lxml`, `pillow`, `python-dotenv`, `urllib3<2`) into
   whichever `python3` you ran it with.
3. Copy the bundled [`skills/`](skills/) folder into `~/.claude/skills/` so
   Claude Code can load the `nanobanana` and `nano-banana-prompt` skills.

Then open this folder in Claude Code and paste a Ruhratna product URL:

> `https://ruhratna.com/shop/meira-textured-square-gold-plated-brass-earrings/`

Claude reads [`CLAUDE.md`](CLAUDE.md) and runs the 4-step pipeline directly —
scrape → generate UGC image → synthesise review data → append to
`reviews.csv`. The finished image lands in `output/` as
`review_[SKU]_[YYYYMMDD_HHMMSS].png`.

## Requirements

- **Python 3.9+** on `PATH` as `python3`
- **A Gemini API key** — free at <https://aistudio.google.com/apikey>
- **Claude Code** — the CLI or IDE extension (<https://claude.com/claude-code>)

## Files

| Path | What it does |
|---|---|
| [`CLAUDE.md`](CLAUDE.md)     | Master workflow. Auto-loaded by Claude Code when this folder is opened. |
| [`setup.py`](setup.py)       | One-time install (API key + pip deps + skills). Safe to re-run. |
| [`scraper.py`](scraper.py)   | Scrapes a Ruhratna product page; downloads the main image to `input/product.png`. |
| [`csv_writer.py`](csv_writer.py) | Appends one row to `reviews.csv`. Reads JSON from `--json`, `--json-file`, or stdin. |
| [`skills/`](skills/)         | Bundled Claude Code skills (committed to git so the repo is self-contained). |
| `.env`                       | Your API key + `REVIEW_BASE_URL`. Created by `setup.py`. **Git-ignored.** |
| [`.env.example`](.env.example) | Template showing the variables `.env` should contain. |
| `input/`, `output/`, `reviews.csv` | Runtime artefacts. Git-ignored. |

## Environment variables

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Auth for Gemini image generation. |
| `REVIEW_BASE_URL` | Base URL for the WordPress uploads folder where review images are hosted. `csv_writer.py` prepends this to each image filename (and swaps `.png` → `.webp`) so the CSV's `media` column is a full public URL. **Update this when the WordPress upload folder path changes** — typically at the start of a new month (e.g. `.../uploads/2026/04` → `.../uploads/2026/05`). |

## Running it manually (without Claude Code)

You can also exercise the pieces by hand:

```bash
# 1. Scrape a product
python3 scraper.py "https://ruhratna.com/shop/<slug>/"

# 2. Generate a UGC image (load key first)
set -a; source .env; set +a
python3 ~/.claude/skills/nanobanana/scripts/generate.py \
  "UGC selfie of a young Indian woman wearing the earrings from the reference..." \
  -i input/product.png \
  -o "output/review_RR-BRER01_$(date +%Y%m%d_%H%M%S).png" \
  -r 1:1

# 3. Append a review row
python3 csv_writer.py --json '{
  "review_content": "...",
  "review_score":   5,
  "date":           "2026-04-01",
  "product_sku":    "RR-BRER01",
  "display_name":   "Ananya Mehrotra",
  "email":          "ananya.mehrotra28@gmail.com",
  "media":          "review_RR-BRER01_20260401_120355.png"
}'
# csv_writer.py rewrites `media` into a full public URL using REVIEW_BASE_URL
# from .env, e.g. https://ruhratna.com/wp-content/uploads/2026/04/review_RR-BRER01_20260401_120355.webp
```

## Troubleshooting

- **`503 UNAVAILABLE` from Gemini** — the image model is sometimes overloaded.
  Wait a minute and retry.
- **`TLSV1_ALERT_PROTOCOL_VERSION`** from the scraper on macOS — you're hitting
  the system Python's LibreSSL. `setup.py` pins `urllib3<2` to avoid this; if
  you still see it, re-run `python3 setup.py`.
- **Skill not found** — re-run `python3 setup.py` to refresh `~/.claude/skills/`.
