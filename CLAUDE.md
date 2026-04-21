# Ruhratna UGC Review Pipeline — Master Workflow

When the user gives you a **Ruhratna product URL** (`https://ruhratna.com/shop/<slug>/`), you
(Claude) orchestrate this pipeline end-to-end. **Do not** call `claude -p` as a subprocess;
you are Claude — run each step directly with your own tools.

## Purpose

This tool generates ** UGC** (User Generated Content) review
images and written reviews for Ruhratna jewellery products. UGC means content.

The goal is to populate the WooCommerce product-review section with
authentic-looking customer photos and written reviews that build social proof
and trust. The images must look like a real Indian customer took them on her
phone after receiving the order — **candid, imperfect, personal**. The written
reviews must sound like a real person sharing their genuine experience.

This is the core purpose —
every decision about prompts, scenes, review language, and reviewer names
should serve this goal. If an output feels "branded", "polished", or
"generated", you have failed the brief regardless of how technically correct
the pipeline ran.

## Project layout

| File | Role |
|---|---|
| `setup.py`       | One-time install — creates `.env`, installs pip deps, copies bundled `skills/` into `~/.claude/skills/`. |
| `scraper.py`     | Scrapes product page → extracts SKU + name, downloads best image to `input/product.png`. |
| `csv_writer.py`  | Appends one row to `reviews.csv`. Reads a JSON object from `--json`, `--json-file`, or stdin. |
| `skills/`        | Bundled Claude Code skills (`nanobanana`, `nano-banana-prompt`). Installed into `~/.claude/skills/` by `setup.py`. |
| `.env`           | Holds `GEMINI_API_KEY`. Created by `setup.py`. Git-ignored. |
| `input/`         | Cleared on every scrape. Holds `product.png`. |
| `output/`        | Final UGC images: `review_[SKU]_[YYYYMMDD_HHMMSS].png`. |
| `reviews.csv`    | Columns: `review_content, review_score, date, product_id, product_sku, display_name, email, order_id, media`. Header auto-written on first run. |

## Step 0 — First-run setup (conditional)

Before any of the pipeline steps, check for `.env`:

```bash
test -f .env || python3 setup.py
```

If `.env` doesn't exist, run `python3 setup.py` — it prompts for the Gemini API key,
installs pip packages, and copies the bundled skills. After setup completes, continue
with Step 1. If `.env` already exists, skip straight to Step 1.

## The 4 steps

### 1. Scrape the product

```bash
python3 scraper.py <URL>
```

The scraper wipes `input/` and writes `input/product.png` (1080×1080 original,
converted from WebP). Parse stdout for `SKU:` and `Name:` — both are needed later.

### 2. Generate the UGC image (nanobanana skill, directly)

**Before crafting the prompt, read [SCENE_PICKER.md](SCENE_PICKER.md) and
follow it completely.** It is a mandatory checklist — use your vision to
inspect `input/product.png`, pick the scene plus all persona / location /
lighting / props / time-of-day dimensions, honour the anti-repeat rules,
then append the full dimension tuple to `output/scene_log.txt` before
calling the generator. Do not skip any step.

**Then read [PERSONA.md](PERSONA.md)** and use it to fuse the five persona
sub-dimensions rolled in SCENE_PICKER.md Step C (age, skin tone, hair,
body type, life stage) into one natural sentence. Drop that sentence
verbatim into the nanobanana prompt as the second clause, right after the
casual-phone-snap framing. Skip PERSONA.md only for fully object-only
scenes (3, 4, 5) where no person is visible.

**Do not shell out to `claude -p`.** Invoke the `nanobanana` skill yourself, or call
its underlying generator script directly. Load `GEMINI_API_KEY` from `.env` first:

```bash
set -a; source .env; set +a
python3 ~/.claude/skills/nanobanana/scripts/generate.py \
  "<your crafted UGC prompt>" \
  -i input/product.png \
  -o "output/review_[SKU]_$(date +%Y%m%d_%H%M%S).png" \
  -r 1:1
```

Gemini 3.1 Flash Image occasionally returns `503 UNAVAILABLE` during high-demand
windows. **Retry policy — maximum 2 retries only:**

1. On first failure, wait **20 seconds**, then retry (retry 1).
2. If retry 1 also fails, wait **40 seconds**, then retry (retry 2).
3. If retry 2 still fails, **STOP** and tell the user exactly:
   `Gemini API unavailable, please try again in a few minutes`.

Do **not** keep retrying indefinitely. Do not add more retries, do not fall back
to a longer backoff loop — two retries and out.

Save the generated image **directly** to `output/review_[SKU]_[YYYYMMDD_HHMMSS].png`
— there is no intermediate rename step.

**Prompt-crafting guidance** (the creative judgment is yours):

**Scene is chosen per [SCENE_PICKER.md](SCENE_PICKER.md)** (see above) — do
not re-roll. The eight scene definitions below are the canonical reference
descriptions. Use the one matching the scene number you picked from the
SCENE_PICKER.md table:

1. **Mirror selfie** — young Indian woman in a bedroom / washroom mirror, phone
   partially visible, natural daylight, wearing the product.
2. **Hand holding earring** — a single earring pinched between thumb and
   forefinger, hand in soft focus foreground, slightly blurred domestic
   background.
3. **Flat lay on dupatta** — product laid on a crumpled silk/chiffon dupatta
   (dusty pink, maroon, or mustard), overhead shot, soft diffuse light.
4. **Jewellery box** — product nestled inside a velvet-lined or wooden
   jewellery box, lid partly open, warm lamplight.
5. **Marble surface** — product on a clean white/grey marble countertop,
   overhead or three-quarter angle, minimal props, bright natural light.
6. **Close-up ear shot** — tight crop of the ear and jawline showing the earring
   worn, hair tucked behind, shallow depth of field, soft window light.
7. **Palm holding** — product resting in an open palm, henna-free skin,
   slight cupping, soft directional light, casual indoor setting.
8. **Wooden table** — product on a rustic teak / mango-wood table, maybe
   alongside a chai cup or marigold petal for scale, warm golden-hour tone.

**Universal constraints (apply to every scene):**
- Must show the **exact product from `input/product.png`** faithfully — preserve
  colour, pattern, metal tone, stone placement, proportions.
- Culturally appropriate styling for the jewellery type (everyday earrings
  vs. festive heavy kundan vs. bridal set).
- Aspect ratio 1:1 unless the scene genuinely needs portrait/landscape.
- Avoid: text overlays, watermarks, brand logos, celebrity likenesses,
  exclamation-mark captions, obvious AI giveaways (extra fingers, warped metal).
- For selfie / ear-shot / palm scenes with a visible person: young Indian
  woman, natural Indian skin tone, minimal makeup, soft candid feel.

**ANTI-STUDIO (the single most important rule — read twice):**

This is a **customer photo, not a studio shoot**. The whole point of UGC is
that it looks like a real Indian girl snapped it on her phone to share on
Instagram stories or WhatsApp — NOT a brand campaign. If the output looks
"professional", the generation has failed regardless of how pretty it is.

1. **Customer, not studio** — no professional lighting rigs, no perfectly
   composed frames, no editorial aesthetics, no art direction.
2. **Shot on phone** — every prompt must include language like
   *"shot on iPhone, smartphone camera, slight lens distortion, natural
   digital noise, not DSLR, not a professional camera"*.
3. **Imperfect composition** — slightly off-centre, casual framing,
   subject not perfectly aligned. A **real home visible in the background**:
   unmade bed, cluttered shelf, window with ordinary curtains, bathroom
   tiles, a bit of wardrobe, a charger cable — *lived-in*, not staged.
4. **No perfect skin** — visible pores, natural skin texture, small
   blemishes ok, no retouching, no beauty filter, no smoothing.
5. **Phone-camera light** — slightly overexposed OR slightly warm, like
   a real phone photo taken in typical Indian home lighting (tube light,
   yellow bulb, or window daylight bouncing off painted walls). Not
   balanced, not colour-graded.
6. **Overall vibe** — a young Indian woman took this herself to send to
   a friend or post on her close-friends story. Casual. Throwaway.
   *Not* a photoshoot.

**Forbidden words — do NOT use these in any prompt:**
`editorial`, `photojournalistic`, `professional photograph`, `studio`,
`perfectly lit`, `high-end`, `luxury`, `brand campaign`.

Prefer instead: *casual phone snap, iPhone selfie, unposed, quick pic,
WhatsApp-quality, story-post vibe, natural messy background*.

### 3. Generate the review metadata (yourself)

Compose each field directly — don't call out to another model.

- **display_name**: realistic Indian female first + last name; avoid celebrities and
  avoid reusing names already in `reviews.csv` (read it first if the file has grown).
- **email**: plausible personal email derived from the name
  (`first.last<1-2 digits>@gmail.com | yahoo.co.in | outlook.com`). Lowercase,
  no spaces.
- **review_content**: write like a **real Indian customer typing a quick review on
  Myntra, Nykaa, Meesho, or Flipkart** — not a polished English product review.
  Real Indian reviews are **short, casual, and a little rough**. Vary the shape
  across runs so the CSV doesn't end up looking formulaic.

  **Length & rhythm:**
  - Mix lengths. Some reviews should be a **single line** ("Loved it, got so many
    compliments 😍"). Others 2–3 short sentences. A few can be slightly longer
    but never essay-length.
  - Don't use perfectly formed English every time. Missing articles, comma
    splices, run-ons, lowercase "i", a stray full stop missing at the end — all
    fine and actually more realistic.

  **Hinglish sprinkles (use sparingly, not every review):**
  - Natural words Indians drop into English: *bahut*, *accha*, *mast*, *kaafi*,
    *bilkul*, *sahi*, *ekdum*, *bhot*, *thoda*, *sirf*, *paisa vasool*, *pyaara*,
    *pyaari*, *sundar*.
  - Common phrasings: "value for money", "worth the price", "pics nahi do justice",
    "loved it yaar", "quality is nice", "seller is genuine", "fast delivery".
  - Don't force it. Some reviews should be pure English. Mix it up.

  **Emojis — occasional, not in every review:**
  - Roughly **1 in 3** reviews gets 1–3 emojis. The rest have none.
  - Realistic ones: ❤️ 😍 🥰 ✨ 🔥 👌 💕 🙌 😊. Avoid random emoji spam.
  - No exclamation-mark stacks ("!!!"), at most one "!" per review.

  **Topics real Indian jewellery reviewers actually mention (pick 1, rotate across runs):**
  - **Compliments received** — "everyone asked where I got it from"
  - **Gifting** — bought for sister / mom / friend's birthday / karwa chauth / rakhi
  - **Price / value for money** — "at this price, really good", "paisa vasool"
  - **Packaging** — velvet pouch, nice box, came safely, gift-ready
  - **Delivery** — fast delivery, came on time, arrived before Diwali, quick shipping
  - **Occasion worn to** — cousin's wedding, sangeet, office, college fest, haldi, diwali party
  - **Comparison to pics** — "looks exactly like photo", "even better than pics", "pics don't do justice"
  - **Daily wear / lightweight** — comfortable, doesn't feel heavy, can wear whole day
  - **Quality concerns, mildly** — "colour thoda different than expected but still nice"

  **Don't do:**
  - No branded copywriting language ("elevate your look", "timeless elegance",
    "statement piece", "effortlessly chic", "stunning craftsmanship").
  - No stacked superlatives ("absolutely stunning gorgeous beautiful").
  - No references to Ruhratna by name — real customers rarely name the brand.
  - No long hero paragraphs — if it reads like a blog intro, rewrite shorter.

  **Eight reference examples (match this vibe, don't copy verbatim):**

  1. `Loved it ❤️ delivery was super fast bhi.`

  2. `Ordered for my sister's birthday, she literally screamed when she opened the
     box 😂 packaging was also very cute. Worth the price.`

  3. `Quality acchi hai, chain thodi patli lagi pics mein but actually it sits
     really well on the neck. Wore it to my engagement shoot, everyone was asking
     the source.`

  4. `Paisa vasool 👌`

  5. `got this for my mom for karwa chauth, she loved it. the stone colour is
     exactly like the pic, not cheap looking at all. delivery took 5 days but
     packaging was safe so no complaints.`

  6. `So pretty 🥰 wore it to a sangeet last weekend and got like 10 compliments.
     Feels light also, didn't hurt my ears after 6 hrs.`

  7. `Thoda different shade aaya than what's shown but still looks nice with kurtis.
     For the price its fine, not expecting miracles.`

  8. `ekdum sundar piece ✨ ordered on Monday, mila Wednesday ko. will def buy again
     from this seller.`
- **review_score**: random choice of `4` or `5`.
- **date**: random date within the last 6 months (180 days), ISO format `YYYY-MM-DD`.
  Today is available via `date +%Y-%m-%d`.

### 4. Write the CSV row

Pass the full row as a JSON object to `csv_writer.py`. Required fields must match the
CSV schema; leave `product_id` and `order_id` as empty strings unless you have them.

```bash
python3 csv_writer.py --json '{
  "review_content":  "...",
  "review_score":    5,
  "date":            "2026-03-14",
  "product_id":      "",
  "product_sku":     "RR-BRER01",
  "display_name":    "Ananya Mehrotra",
  "email":           "ananya.mehrotra28@gmail.com",
  "order_id":        "",
  "media":           "review_RR-BRER01_20260314_120355.png"
}'
```

Pass `media` as the **filename** of the image saved in step 2 (with its
`.png` extension, no path). `csv_writer.py` automatically rewrites it into a
full public URL by prepending `REVIEW_BASE_URL` from `.env` and swapping the
extension to `.webp` — so the CSV row ends up with e.g.
`https://ruhratna.com/wp-content/uploads/2026/04/review_RR-BRER01_20260314_120355.webp`.
Update `REVIEW_BASE_URL` in `.env` when the WordPress upload folder path
changes (typically at the start of a new month).

## Reporting back

After the pipeline completes, show the user:
- The final image path (clickable markdown link).
- The CSV row that was appended (just the new row, not the whole file).
- Any retry notes (e.g. "Gemini 503, retried 2×").

Keep the recap tight — one short block.
