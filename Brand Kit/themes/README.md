# Theme catalog

Pick a theme (and a layout from `Brand Kit/layouts/`) BEFORE the storyboard: "Theme B fits this one". Each folder has 2 sample frames (top half of our split
layout): `a_hook.png` (hook headline + keyboard) and `b_step.png` (step label + diagram + focus card). All of them use
the same content, so they're easy to compare. `catalog.jpg` = all of them on one sheet.
Regenerate: `python3 "Brand Kit/themes/make_samples.py"`. All are doable with our agents (Manim / Remotion / Three.js).

| ID | Name | Look | Best for | Reference |
|---|---|---|---|---|
| **A** | **Midnight Grid** | Black dotted grid, one purple glow, white outline icons, white "chapter pill" on top | Calm step-by-step stories, a character/object followed through (our AirDrop video was this) | telotree |
| **B** | **Blueprint** | Navy grid paper, neon cyan outlines, yellow tags, mono labels, fixed header "HOW IT WORKS · TOPIC" | System design, "how an app works inside", diagrams with many boxes | devmonk.preetam |
| **C** | **Paper Studio** | Cream paper, soft shadows, white cards, red marker underline, blurred floating cards; premium matte 3D phones | Phone/product features, privacy/security, "Apple-like" premium topics | zoomedinside_ |
| **D** | **Zine** | Off-white grain paper, black bold type, ONE orange-red, hard offset shadows, tilted stickers, "// 01 — … · STEP 1/3" meta labels | Myths/opinions, lists, punchy topics; very brandable | itsfiskzy |
| **E** | **Dashboard** | Pure dark, data cards, green = good / red = bad, blue "selection box" on the key word | Numbers, comparisons, stats, speed tests | cookin.code |
| **F** | **Gold Console** | Navy-black, gold glow panels, terminal/timeline UI, gold selection box | Phone/keyboard/touchscreen tech, "inside your device" | speedy_devv |
| **G** | **Notebook** | Lined notebook paper, red margin, handwritten marker text, yellow highlighter, sticky notes | Interview prep / CS concepts (trie, hashing, Big-O), "class notes" feel | creator's own idea |
| **G2** | **Night Notebook** | Dark mode of G: slate lined page, chalk-white handwriting, glowing yellow highlighter, dashed sticky note | Same as G, but matches the dark look of most tech reels | creator's request |
| **H** | **Blue Ink** | Clean white page with faint ruled lines, navy ink, ONE royal blue; key words in blue rounded boxes + one *italic serif* word; numbered pill "1/3 TOPIC"; giant outlined "01/02" numbers behind; soft SaaS cards and real app UI (WhatsApp, websites) | Hinglish explainers about apps/websites, "how a product flow works", step lists | websyin |

Rules that hold in every theme: one accent colour per video, one idea on screen at a time, a step label for each
beat, real-looking UI where possible, numbers that animate.

**This list is a reference, not a limit.** Themes grow as we see new ideas: add a new letter (or a variant like G2)
to `make_samples.py`, re-run it, and add a row here. Mixing is encouraged; ideas not built yet:
- **D2 Night Zine**: Zine on near-black with the orange accent and white hard shadows.
- **C + F**: Paper Studio's matte 3D phones, lit with Gold Console's warm glow on a dark set.
- **G2 + E**: Night Notebook handwriting for explanations, Dashboard cards for the numbers.
- **H dark**: Blue Ink on deep navy with the blue boxes glowing.

Our own page theme: to be decided from the views data after a few videos (mix and match is fine, e.g. "D with G's
handwriting").
