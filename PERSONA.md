# PERSONA — Turn persona dimensions into one prompt sentence

**You (Claude) must follow this file right after SCENE_PICKER.md and before
calling the nanobanana generator.** Read it only when the rolled scene has
a visible person (scenes 1, 2, 6, 7, and partially 8). For fully object-only
flat-lays (scenes 3, 4, 5) skip this file — the persona still gets logged
but doesn't enter the prompt.

## Input

The five persona sub-dimensions you already rolled in SCENE_PICKER.md
Step C:

- **age** — one of: 18–20, 21–24, 25–28, 29–33, 34–40
- **skin tone** — very fair / fair / wheatish / dusky / dark / deep dark
- **hair** — long straight open / long wavy / short bob / curly open /
  braided / half up half down / messy bun / tight bun / high ponytail /
  low ponytail
- **body type** — petite / slim / average / curvy / plus size
- **life stage** — college student / working woman / homemaker / newlywed /
  new mom

## Output — one natural sentence

Compose a single sentence that embeds all five dimensions as if you were
describing a real person to a friend. Drop it **verbatim** into the
nanobanana prompt, near the start, right after the opening UGC framing.

### Canonical shape

```
a <age>-year-old <skin tone>-skinned Indian <life stage> with <hair> and a <body type> build
```

- Pick one specific age inside the rolled age range (e.g. for `21–24`
  write `22-year-old` or `23-year-old` — not the range).
- Drop the word "Indian" if the sentence already has it elsewhere in the
  prompt; don't say it twice.
- Use natural hair phrasings — "natural curly hair", "a messy bun",
  "a single long braid", "hair tied in a low ponytail", "a short
  bob cut" — not the raw label.
- Body type goes in as an adjective before "build" or "frame":
  "slim build", "curvy frame", "plus-size frame", "petite build",
  "average build".
- Life stage can be the raw label or a small rephrase:
  `college student` → "college student"
  `working woman` → "working woman" or "working professional"
  `homemaker` → "homemaker"
  `newlywed` → "newlywed" or "newly married woman"
  `new mom` → "new mom" or "young mother"

### Eight reference examples (match this shape, vary the wording)

1. `a 24-year-old dusky-skinned college student with natural curly hair and a slim build`

2. `a 30-year-old wheatish-skinned working woman with a messy bun and a curvy frame`

3. `a 19-year-old fair-skinned college student with a single long braid and a petite build`

4. `a 27-year-old dark-skinned newlywed with long wavy open hair and an average build`

5. `a 36-year-old deep-dark-skinned homemaker with a tight bun and a plus-size frame`

6. `a 22-year-old very-fair-skinned college student with a high ponytail and a slim build`

7. `a 32-year-old wheatish-skinned new mom with a low ponytail and an average build`

8. `a 26-year-old dusky-skinned working professional with a short bob cut and a petite build`

## Rules

1. **One sentence, one line** — no bullet list, no comma-stacked adjective
   salad. If it reads like a datasheet ("Female, 25, wheatish, slim,
   ponytail") you've failed — rewrite as a human would say it.
2. **Every dimension must appear** — all five. Don't drop skin tone
   because it "feels awkward". Don't merge body type into life stage.
3. **No celebrity or model comparisons** — never "looks like Alia
   Bhatt", "model-like features". The point is a real, ordinary Indian
   woman.
4. **No beauty adjectives** — drop "beautiful", "pretty", "gorgeous",
   "stunning". Let the photo speak. Add only neutral descriptors.
5. **No retouched-skin language** — no "flawless skin", "glowing
   complexion", "radiant". The ANTI-STUDIO rule from CLAUDE.md still
   applies: real pores, real texture.
6. **Consistency with the session** — once you write the persona
   sentence, use the exact same age number and exact same descriptors
   anywhere else they appear in the prompt (e.g. if you also describe
   the outfit, don't switch from "24-year-old" to "young girl").

## How it plugs into the image prompt

Drop the sentence in as the **second clause** of your prompt, right after
the casual-phone-snap framing. Example skeleton:

```
Casual iPhone selfie, shot on smartphone with slight lens distortion and
natural digital noise — <persona sentence> — standing in front of
<location> during <time of day>, <lighting description>, wearing
<outfit>, showing off <product description preserving exact colours /
pattern / metal tone / stone placement from input image>. <Prop>
visible in the background / on the counter. Imperfect composition,
slightly off-centre, lived-in home visible, phone-camera light — not
a professional photograph, not studio, not colour-graded.
```

Fill the `<persona sentence>` slot with what you composed from this file,
and fill the other slots from the corresponding SCENE_PICKER.md rolls.
