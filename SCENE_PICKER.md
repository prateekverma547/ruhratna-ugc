# SCENE_PICKER — Mandatory pre-generation checklist

**You (Claude) must follow every step in this file before crafting the image
prompt in step 2 of the pipeline.** No skipping, no guessing, no shortcuts.

The goal of this picker is **maximum variety**. Every generation is a *different
girl in a different room at a different time of day with different props*.
Repeating the same persona, location, or vibe back-to-back is the single
biggest failure mode of this pipeline — rows of CSV reviews that all look like
the same person took them. Pick each dimension below **independently** and at
**random**, then enforce the anti-repeat rules at the end.

---

## Step A — Look at the product

Use your vision tool to open `input/product.png` and observe it directly. Do
not infer from the product name alone — the image is the ground truth.

Identify and write down (in your working notes, not the CSV):

1. **Jewellery type** — earrings / necklace / pendant / bangle / bracelet /
   ring / full set (necklace + earrings + sometimes maang tikka).
2. **Weight class** — one of:
   - `lightweight-everyday` — small, minimal stones, thin chain, dainty,
     office/college appropriate.
   - `medium-festive` — moderate stones, some ornamentation, suitable for
     festivals, parties, wedding-guest wear.
   - `heavy-bridal` — large stones, dense kundan/polki/meenakari work,
     elaborate design, bridal or heavy-occasion only.
3. **Style category** — pick the closest label:
   - `delicate-modern` (thin chains, small stones, minimal)
   - `traditional-ethnic` (kundan, polki, meenakari, jadau, temple)
   - `contemporary-statement` (bold shapes, AD/CZ, fashion-forward)
   - `bridal-heavy` (full festive bridal set)

---

## Step B — Pick the SCENE (composition / framing)

Cross-reference what you observed against the table below. **Pick only from
the "suitable scenes" column** — never pick a scene outside that list.

| Jewellery category | Weight | Suitable scenes | Notes |
|---|---|---|---|
| Earrings (studs, small hoops) | lightweight-everyday | 2, 3, 5, 6, 7, 8 | Skip 4 (box too formal). Scene 1 OK only if not recently used. |
| Earrings (jhumkas, chandbalis) | medium-festive | 1, 2, 3, 4, 6 | Ear shot (6) and hand shot (2) are strongest. |
| Earrings (heavy bridal) | heavy-bridal | 1, 3, 4, 6 | Avoid casual marble/wooden. |
| Necklace (chain with pendant) | lightweight-everyday | 1, 3, 5, 7, 8 | Mirror (1) shows it worn, marble (5) shows the pendant detail. |
| Necklace (choker, short) | medium-festive | 1, 3, 4 | Worn on neck reads best. |
| Mangalsutra / long chain | lightweight-everyday | 1, 3, 5, 8 | Flat lay (3) flatters long chains. |
| Pendant (standalone) | any | 1, 3, 5, 7, 8 | Palm (7) and marble (5) isolate the pendant well. |
| Bangle / bracelet / kada | lightweight-everyday | 1, 3, 5, 7, 8 | Palm (7) reads as wrist shot. |
| Bangle / bracelet / kada | medium-festive / heavy-bridal | 1, 3, 4 | Festive dupatta backdrop fits. |
| Ring | any | 4, 5, 7, 8 | Skip 1/2/6 — doesn't read on mirror/ear. |
| Full set (necklace + earrings) | medium-festive | 1, 3, 4 | Scene 3 (dupatta) is the default unless 1/4 are preferred. |
| Full set (bridal) | heavy-bridal | 1, 3, 4 | Mirror (1) only if outfit fits; usually 3 or 4. |

**Scene descriptions** (canonical numbers — do not renumber):

1. **Mirror selfie** — young Indian woman in bedroom/washroom mirror, phone
   partially visible, wearing the product.
2. **Hand holding earring** — single earring pinched between thumb and
   forefinger, soft-focus domestic background.
3. **Flat lay on dupatta** — product on a crumpled silk/chiffon dupatta
   (dusty pink, maroon, mustard), overhead shot, diffuse light.
4. **Jewellery box** — product nestled inside velvet-lined or wooden box,
   lid partly open, warm lamplight.
5. **Marble surface** — product on white/grey marble countertop, overhead or
   three-quarter, minimal props, bright natural light.
6. **Close-up ear shot** — tight crop of ear and jawline with earring worn,
   hair tucked, shallow depth of field.
7. **Palm holding** — product resting in an open palm, henna-free skin, soft
   directional light.
8. **Wooden table** — product on rustic teak/mango-wood table, chai cup or
   marigold petal for scale, golden-hour tone.

### Scene-specific constraints

**Scene 1 (Mirror selfie) may appear at most once every 4 generations.**
Read `output/scene_log.txt`. Look at the last 4 entries. If any of them are
scene 1, you must pick a different scene — even if scene 1 is in the
suitable list for this product. No exceptions.

**Avoid the last 3 scene numbers.** Take the last 3 scene numbers from
`output/scene_log.txt` and **remove them from your candidate list**. If
removal leaves zero candidates (e.g. ring-only products), relax the
avoid-last-3 rule but still honour the scene-1 cap.

If `output/scene_log.txt` does not exist yet, there is nothing to avoid —
pick freely from the suitable list.

---

## Step C — Pick PERSONA (5 sub-dimensions, each INDEPENDENT)

Applies to any scene with a visible person (1, 2, 6, 7, and partially 8). For
no-person scenes (3, 4, 5) you still pick persona so it can shape outfit /
props / log — a `dupatta` prop colour may be chosen to match the persona's
styling, a `bangles alongside` prop implies her wrist is in frame.

**Pick one from each of the five sub-dimensions using a fair random
roll — do not pick what "feels right" or what matches the jewellery. The
whole point is that a delicate pendant can be worn by a 38-year-old
homemaker in a messy bun just as easily as a 19-year-old college student
with a high ponytail.**

### C.1 — Age group (roll 1d5)

| Roll | Age group |
|---|---|
| 1 | 18–20 |
| 2 | 21–24 |
| 3 | 25–28 |
| 4 | 29–33 |
| 5 | 34–40 |

### C.2 — Skin tone (roll 1d6)

| Roll | Skin tone |
|---|---|
| 1 | very fair |
| 2 | fair |
| 3 | wheatish |
| 4 | dusky |
| 5 | dark |
| 6 | deep dark |

All six tones are real Indian skin tones. Do NOT default to fair — over-
representing fair skin is the #1 bias in AI-generated South Asian
imagery. Actively rotate across all six.

### C.3 — Hair (roll 1d10)

| Roll | Hair |
|---|---|
| 1 | long straight open |
| 2 | long wavy |
| 3 | short bob |
| 4 | curly open |
| 5 | braided (single plait) |
| 6 | half up half down |
| 7 | messy bun |
| 8 | tight bun |
| 9 | high ponytail |
| 10 | low ponytail |

### C.4 — Body type (roll 1d5)

| Roll | Body type |
|---|---|
| 1 | petite |
| 2 | slim |
| 3 | average |
| 4 | curvy |
| 5 | plus size |

### C.5 — Life stage (roll 1d5)

| Roll | Life stage | What it implies for the prompt |
|---|---|---|
| 1 | college student | younger vibe, hostel/PG backdrops fit, casual kurti or tee |
| 2 | working woman | office washroom / bedroom weeknight, simple kurta or western |
| 3 | homemaker | home interiors, saree or kaftan / nightie-at-home, kitchen/living room |
| 4 | newlywed | sindoor / maang tikka occasionally visible, wedding-card prop fits, bridal room |
| 5 | new mom | messy bun more likely, slight tiredness in eyes, bedroom backdrop with baby-things subtly hinted (not baby itself) |

**Life stage must be compatible with age** — don't pair `34–40` with
`college student`, and don't pair `18–20` with `new mom`. If the roll
clashes, re-roll that sub-dimension once. Otherwise keep the roll.

---

## Step D — Pick LOCATION (roll 1d13)

| Roll | Location |
|---|---|
| 1 | bedroom simple (bed, plain wall, maybe one poster) |
| 2 | bedroom cluttered (unmade sheets, charger, clothes on chair, water bottle) |
| 3 | hostel room (single bed, study desk, shared vibe, fairy lights maybe) |
| 4 | PG room (small, utilitarian, metal almirah, steel glass on table) |
| 5 | bathroom tiled (beige or white tiles, small mirror, toothbrush holder) |
| 6 | living room sofa (TV off-frame, cushions, maybe a bedsheet-covered sofa) |
| 7 | kitchen counter (steel utensils, masala dabba, granite top) |
| 8 | balcony with plants (tulsi, money plant, grilled railing, city in background) |
| 9 | office washroom (corporate tiles, sensor tap faintly visible) |
| 10 | terrace / rooftop (overhead wires, water tank silhouette, sky) |
| 11 | auto window (seat backdrop, hair slightly wind-blown, street blur outside) |
| 12 | temple steps (stone floor, marigold petals, diya off-frame) |
| 13 | wedding getting-ready room (clothes on bed, makeup brushes, half-open suitcase) |

**Location must be compatible with the scene.** Guidance:

- Scene 1 (mirror selfie) — locations 1, 2, 3, 4, 5, 9, 13 work best.
- Scene 2 (hand holding) — any indoor location; 11 / 12 work too.
- Scene 3 (flat lay) — any flat-surface location; 1, 2, 6, 7, 13 best.
- Scene 4 (jewellery box) — 1, 2, 6, 13 best.
- Scene 5 (marble) — 5, 7, 9 (marble counters) best.
- Scene 6 (ear shot) — any; 1, 2, 8, 10, 11, 13 add depth.
- Scene 7 (palm) — any; outdoor 8, 10, 11, 12 add variety.
- Scene 8 (wooden table) — 1, 2, 3, 4, 6 (wooden tables exist there).

If the rolled location clashes hard with the rolled scene (e.g. scene 5
marble + location 11 auto), re-roll location once. Otherwise keep the roll
and let the prompt reconcile them.

---

## Step E — Pick LIGHTING (roll 1d7)

| Roll | Lighting |
|---|---|
| 1 | harsh tube light (cool white ceiling tube, slight flatness) |
| 2 | warm yellow bulb (single bulb, cozy amber cast) |
| 3 | natural window daylight (soft, balanced, slightly diffuse) |
| 4 | overcast diffused (cloudy-day light, even, muted) |
| 5 | golden hour (warm orange-gold, long shadows) |
| 6 | night indoor (dim ambient, bedside lamp glow, mixed colour) |
| 7 | flash slightly blown (phone flash, overexposed skin spot, hard shadow) |

Lighting must not contradict time of day (step G). If clash — re-roll
lighting once.

---

## Step F — Pick PROPS (roll 1d10)

| Roll | Prop |
|---|---|
| 1 | nothing (clean frame) |
| 2 | chai cup (steel tumbler or ceramic mug) |
| 3 | notebook (college book, pen alongside) |
| 4 | dupatta (crumpled silk/chiffon, any ethnic colour) |
| 5 | flower (single marigold / rose / jasmine strand) |
| 6 | jewellery box (open, velvet-lined) |
| 7 | bangles alongside (stack of glass/metal bangles in frame) |
| 8 | books (stack of novels or textbooks) |
| 9 | wedding card (half-visible invite, gold embossing) |
| 10 | sindoor box (small plastic or silver container) |

Prop should feel like it's organically in the frame, not placed for a shoot.
For scenes with a person (1, 2, 6, 7) the prop may be in the background or
on the counter. For flat-lay / surface scenes (3, 4, 5, 8) the prop sits
next to the product.

---

## Step G — Pick TIME OF DAY (roll 1d4)

| Roll | Time of day |
|---|---|
| 1 | morning getting ready |
| 2 | afternoon |
| 3 | evening going out |
| 4 | night |

Time of day should inform lighting + life-stage vibe:

- **morning getting ready** — natural window light (3), golden hour (5),
  messy hair OK, college/working-woman life stages fit.
- **afternoon** — overcast (4), window (3), natural daylight, chill vibe.
- **evening going out** — warm bulb (2), getting-dressed energy, any
  life stage, wedding card / sindoor / dupatta props fit.
- **night** — tube light (1), night indoor (6), flash (7); winding-down
  vibe, bedroom locations best.

If the rolled time of day clashes hard with the rolled lighting, re-roll
lighting once (not time).

---

## Step H — Pick OUTFIT (match weight class)

Match outfit styling to the jewellery weight class **and** the life stage:

| Weight class | Outfit context |
|---|---|
| `lightweight-everyday` | casual cotton kurta, plain tee, simple kurti, college tee, nightie (for homemaker at night), office kurta — nothing festive |
| `medium-festive` | silk kurta, embroidered kurti, simple saree, anarkali, wedding-guest styling |
| `heavy-bridal` | lehenga, silk saree, bridal blouse, full festive ethnic — never casual |

For scenes without a visible person (3, 4, 5, 7, 8) the outfit doesn't
appear — but still let the weight class shape props and background.

For ring close-ups, outfit is mostly irrelevant — a clean sleeve is enough.

---

## Step I — Enforce the "last 5 combinations" rule

Read the last 5 lines of `output/scene_log.txt`. Parse each line's full
dimension tuple (see Step J for format). **The combination you just rolled
must not exactly match any of the last 5 tuples.** Given how many
dimensions there are (scene × age × skin × hair × body × life_stage ×
location × lighting × props × time = millions of combos), exact collisions
are vanishingly rare — but if you do collide, re-roll the single
sub-dimension with the most variety (location or hair) and re-check.

Additionally, even if the full tuple differs, **avoid back-to-back repeats
of these three high-signal dimensions in consecutive rows**:

- Same **skin tone** as last generation → re-roll skin tone.
- Same **life stage** as last generation → re-roll life stage.
- Same **location** as last generation → re-roll location.

These three drive the visible identity of the photo more than the others,
so keeping them fresh gives the biggest variety win.

---

## Step J — Log EVERYTHING to scene_log.txt

**After you have locked in every dimension (and before calling
`generate.py`)**, append one line to `output/scene_log.txt` in this exact
pipe-delimited format:

```
<scene>|<age>|<skin>|<hair>|<body>|<life_stage>|<location>|<lighting>|<props>|<time_of_day>|<SKU>|<YYYYMMDD_HHMMSS>
```

Field values should be the short label strings from the tables above, with
spaces preserved and no quotes. Example:

```
3|25-28|wheatish|messy bun|average|working woman|bedroom cluttered|warm yellow bulb|chai cup|evening going out|RR-ADN235BLUE|20260421_223344
```

Rules:
- Use the same timestamp you will put in the output image filename so the
  two line up.
- Create the file if it doesn't exist. Do not rewrite prior entries.
- **Older entries** (before this picker was expanded) use the shorter
  `scene|SKU|timestamp` format — that's fine. Treat any line with fewer
  than 12 pipe-separated fields as "legacy" and only read its scene
  number for the Step B anti-repeat rules; skip it for Step I tuple
  comparison.

---

## Quick reference — in-order checklist

1. Open `input/product.png` with vision. Identify type + weight + style.
2. **Scene**: find the matching row in the jewellery table. Exclude last
   3 scenes. Enforce scene-1 once-per-4 cap. Pick one.
3. **Persona**: roll age, skin, hair, body, life stage — independently.
   Re-roll life stage if it clashes with age.
4. **Location**: roll 1d13. Re-roll once if it clashes with scene.
5. **Lighting**: roll 1d7.
6. **Props**: roll 1d10.
7. **Time of day**: roll 1d4. Re-roll lighting once if it clashes.
8. **Outfit**: derive from weight class + life stage.
9. Compare the full 10-dimension tuple against last 5 log lines. Re-roll
   skin / life stage / location if any match the previous line.
10. Append the full dimension tuple to `output/scene_log.txt`.
11. Now proceed to craft the prompt in step 2 of CLAUDE.md — weave every
    dimension into natural prompt language.
