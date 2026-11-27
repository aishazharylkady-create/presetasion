---
name: kz-collage-slides
description: Build designer-grade PowerPoint decks (often in Kazakh or Russian) in a collage style copied from a user's reference image or video — torn paper, crumpled or aged paper textures, halftone photos, paper-cut ornaments, huge display titles — with PowerPoint Morph ("Трансформация") transitions that fly shared objects between slides. Use when the user asks for a presentation "как на референсе", "дәл осы стильде", a university homework deck, or Morph/Трансформация animation. Pairs with the pptx skill for validation and rendering.
---

# Collage slides with Morph

Recipe behind the decks in this package's `examples/`. Every slide = one full-bleed **background picture**
rendered with Pillow (texture + collage + decoration) + separate **named pictures** that Morph moves +
**editable native text** on top. Use the `pptx` skill for `validate.py` and LibreOffice rendering.

## Setup

```bash
pip install python-pptx pillow numpy lxml opencv-python-headless   # opencv only for cut-outs
bash scripts/fetch_fonts.sh <project>/assets/fonts
cp scripts/collage.py <project>/
```

`collage.py` expects `<project>/assets/fonts`, `<project>/assets/...` for images and writes renders to
`<project>/build/`. A deck script does `from collage import *`, defines backgrounds and slides, then calls
`finish("Deck.pptx")`.

## Workflow

1. **Read the reference first.** For a video, extract frames (`ffmpeg -i ref.mp4 -vf fps=1 f%02d.jpg`) and
   look at them as contact sheets. Write down: palette (3–4 colours max), paper texture, title font shape
   (condensed / extended / script), decoration motifs, how slides change (zoom, sweep, rise).
2. **Content before decoration.** Use the user's textbook pages or brief; keep bullets short ("без воды").
   Speaker notes: 2–3 sentences per slide, same language as the slides.
3. **Fonts that have Kazakh letters** (ә ғ қ ң ө ұ ү һ і): Oswald (condensed titles), Montserrat 700/800
   (stretch ×1.25 horizontally for an "extended" look), Playfair Display Italic and Lobster (script accents),
   Caveat (handwriting). Unbounded, Syne, Russo One, Dela Gothic **lack** Kazakh glyphs — check with
   fontTools before using any new font. Display titles are rendered as images (the recipient's PowerPoint
   won't have these fonts); body text stays native Arial.
4. **Build backgrounds** with the helpers: `paper()`, `torn_band()`, `torn_patch()`, `halftone_circle()`,
   `framed_circle()`, `framed_rect()`, `arch()`, `cutout()` (sticker outline), `stagger_word()` (bouncy 3D
   letters), `text_img()`. Examples add their own: crumpled paper + AM halftone (`build_lead.py`),
   procedural clouds, Chinese gate, pagodas, paper-cut waves, ribbons (`build_china.py`).
5. **Images:** public-domain only. The Met Open Access API works well
   (`/public/collection/v1.1/search?hasImages=true&isPublicDomain=true&q=...`, then `/v1/objects/<id>`);
   it is flaky — fetch in parallel with timeouts. Cut out museum objects on plain backgrounds with
   OpenCV GrabCut, then smooth the alpha (blur + threshold) before adding a sticker outline.
6. **Morph objects:** anything that should travel between slides is a separate picture whose shape name
   starts with `!!` (e.g. `!!title`, `!!tearA`, `!!star`, `!!scribble`). Same name on consecutive slides →
   PowerPoint Morph animates position/size/rotation. Park an object **off-slide** (e.g. x = 11 in) to make
   it fly in or out; give the same object very different sizes for zooms. Zoom-through-a-door: draw the gate
   with a transparent arch, then on the next slide scale it so the arch covers the whole slide.
7. **`finish()`** adds Morph (with fade fallback for old PowerPoint) to every slide after the first and a
   staggered fade-up entrance for native text (objects named `!!…` are not animated).
8. **QA:** `python <pptx-skill>/scripts/office/validate.py Deck.pptx`, render with
   `scripts/office/soffice.py --headless --convert-to pdf`, `pdftoppm -jpeg -r 80`, and look at every slide:
   text over busy art, titles colliding with torn paper, overflow. Morph itself cannot be previewed in
   LibreOffice — tell the user to check with F5 in PowerPoint 2019/365.

## Style recipes from the examples

| Reference | Palette | Signature elements |
|---|---|---|
| Vintage collage (`build_deck.py`) | cream paper, terracotta, mustard, espresso | torn bands, sculpture cut-outs, arches, search-bar title, script accents |
| Chinese red (`build_china.py`) | red `DE201C`, cream clouds, gold | gate zoom intro, pagodas, scalloped paper-cut waves, sweeping ribbon |
| Blue torn-paper poster (`build_lead.py`) | cobalt `264AE2`, black, crumpled off-white | halftone photos, blue scribbles, starbursts, numbered tables, hand-drawn oval |

## Gotchas

- Big title images can't be edited in PowerPoint — say so to the user; keep all body text native.
- Keep body text ≥ 11 pt; leave ≥ 0.3 in between text and decoration.
- python-pptx accepts negative / off-slide positions — use them for Morph entry/exit points.
- Quantize big transparent PNG layers (`quantize(200)`) or the file grows past 10 MB.
