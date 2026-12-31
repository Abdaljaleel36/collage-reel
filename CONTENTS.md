# Contents

**Total size: 5.5 MB** (60 files: `README.md`, `LICENSE`, `CONTENTS.md`, `docs/` and `collage-reel/`). Install by copying `collage-reel/`; the installable folder alone is 2.0 MB in 52 files, which is what the ZIP holds. Most of the rest is `docs/preview.mp4` (3.0 MB).

No voice, music, photo file or font is included in the skill itself. `docs/` carries only the page preview: three frames of the Amman example and a compressed clip of it. The PNG templates are drawn by the code.

| File | What it does |
| --- | --- |
| `docs/guide.md` | the user guide: install, allowed sites, the sound question and both paths, outputs, troubleshooting |
| `README.md` | Arabic then English: install (Claude Code and the Claude app, with the allowed sites), the silent-video and voiceover note, accuracy rules, palettes, what is fetched, credits and sources, refusals, what was tested |
| `LICENSE` | MIT licence for the package |
| `CONTENTS.md` | this list |
| `collage-reel/LICENSE` | same licence, so it travels with the installed skill folder |
| `collage-reel/SKILL.md` | the skill manifest, the numbered accuracy rules and the workflow |
| `collage-reel/requirements.txt` | Python packages |
| `collage-reel/scripts/engine.py` | drawing and animation: paper, torn edges, cut-outs, cards, layer motion (from the Amman renderer) |
| `collage-reel/scripts/chrome.py` | the frame: scenes board, preview window, timeline, channel band (from the Amman renderer) |
| `collage-reel/scripts/layers.py` | turns the JSON scene plan into engine layers |
| `collage-reel/scripts/common.py` | loads reel.json, fills timings, resolves fonts and paths |
| `collage-reel/scripts/render.py` | renders stills, a scene sheet, or the silent video |
| `collage-reel/scripts/prep.py` | erases marked areas, cuts subjects out, applies the palette's grade and torn rim |
| `collage-reel/scripts/look.py` | draws a pixel grid on a photo for reading coordinates |
| `collage-reel/scripts/plan.py` | drafts a scene plan from lines, pauses and assets (new in this package) |
| `collage-reel/scripts/check.py` | checks the plan, credits fields, accuracy errors, palette freshness, voice overlap |
| `collage-reel/scripts/audio.py` | places voice lines, takes your music, mixes and ducks to -16 LUFS |
| `collage-reel/scripts/score.py` | synthesises a music bed timed to the reel |
| `collage-reel/scripts/credits.py` | writes the per-run CREDITS file for what is actually shown |
| `collage-reel/scripts/export_text.py` | writes out/NARRATION.txt (plain text) and out/NARRATION.srt (per-line timings) |
| `collage-reel/scripts/build.py` | runs cut, check, credits, sources, audio and render to out/reel.mp4 |
| `collage-reel/scripts/new_project.py` | creates an empty project folder |
| `collage-reel/scripts/doctor.py` | checks that dependencies and fonts are present |
| `collage-reel/scripts/fetch_fonts.py` | downloads the three OFL fonts and their licences |
| `collage-reel/scripts/make_templates.py` | regenerates the PNG templates |
| `collage-reel/templates/reel.json` | starter project file |
| `collage-reel/templates/theme.json` | fonts, frame labels |
| `collage-reel/templates/frame-blank.png` | the empty collage frame, 1080x1920 |
| `collage-reel/templates/brand-band.png` | the band with a sample page name |
| `collage-reel/templates/strip-sadu_red.png` | woven strip, red |
| `collage-reel/templates/strip-sadu_teal.png` | woven strip, teal |
| `collage-reel/templates/strip-teal.png` | torn paper strip, teal |
| `collage-reel/templates/strip-red.png` | torn paper strip, red |
| `collage-reel/templates/strip-dark.png` | torn paper strip, dark teal |
| `collage-reel/references/style.md` | layout, safe areas, fonts, colours, cards, grade, motion, pacing, audio |
| `collage-reel/references/images.md` | choosing images, cut methods, removing figures, clouds |
| `collage-reel/references/reel-json.md` | every field of the project file and every layer type |
| `collage-reel/examples/amman/reel.json` | the Amman scene plan: 27 scenes, 15 assets |
| `collage-reel/examples/amman/README.md` | image and clip authors and licences, and how to use the example |
| `collage-reel/examples/amman/research/sources/index.json` | the three articles the example's lines are sourced from, with link, read date and licence |
| `collage-reel/examples/amman/research/sources/s01.txt` | the sentences quoted from Wikipedia «Amman» |
| `collage-reel/examples/amman/research/sources/s02.txt` | the sentence quoted from Wikipedia «Roman Theatre (Amman)» |
| `collage-reel/examples/amman/research/sources/s03.txt` | the sentence quoted from Wikipedia «Amman Citadel» |
| `collage-reel/scripts/net.py` | polite requests with retries; caches every answer so a run repeats |
| `collage-reel/scripts/topic.py` | step 1: resolves which subject the typed name means (Wikidata) |
| `collage-reel/scripts/find_text.py` | step 2, poem: finds poetry on Arabic Wikisource with author and rights status |
| `collage-reel/scripts/use_text.py` | puts the text into reel.json (copied verse, or a sourced script) with its record |
| `collage-reel/scripts/add_source.py` | saves a copy of a source that narration and information are checked against |
| `collage-reel/scripts/verify.py` | checks quotes, verse, digits and card words; decides what is unverified |
| `collage-reel/scripts/sources.py` | writes the per-run SOURCES file |
| `collage-reel/templates/palettes.json` | the four palette directions and the teal-studio original |
| `collage-reel/scripts/find_images.py` | step 3: finds licensed pictures, filters them, saves files, sources and a sheet |
| `collage-reel/scripts/review.py` | records keep / reject verdicts; only kept pictures enter the reel |
| `collage-reel/references/research.md` | search queries, licence and quality filters, what still needs eyes |
