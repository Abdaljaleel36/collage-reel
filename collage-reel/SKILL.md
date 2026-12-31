---
name: collage-reel
description: Collage Reel - from one topic (a country, city, person, or a short history or documentary subject) build a vertical 1080x1920 Arabic reel in a newspaper-and-collage editing-studio frame. The text is whichever the user asks for - a poem, documentary narration, or plain information - with every fact and quotation tied to a saved source and every picture licensed and credited; each run writes SOURCES and CREDITS files. Selectable colour palettes, same layout; it opens by asking three short questions, each with a
suggestion (palette, footer text, sound). Music only by default; the user may add their own voice. Use when the user gives a topic and wants a "collage reel", "ريل كولاج", or a reel "like the Amman reel", with or without their own images, text or recordings. Renders from code with Python and ffmpeg; no video or image model.
---

# Collage Reel

`$SKILL` is the folder holding this file, `$P` a new project folder. The user may type only a topic,
for example «عمّان». You run the steps below in order and do the judgement work (choosing, looking,
cutting, laying out). Anything the user already supplies (text, images, voice, music) replaces the
matching research step.

## Accuracy rules (hard, every run)
1. **Every fact, date, name, number and quotation in the text comes from a source you actually
   read and saved** (`add_source.py`, `find_text.py`, or a text the user gives as a source).
   Memory, search-result snippets and page summaries are not sources.
2. **The source is recorded next to the statement**: each line carries the source id and the
   source's own words, and they are written to `out/SOURCES.txt` beside `out/CREDITS.txt`.
3. **Verse is quoted exactly, with the source named.** Copy it with `use_text.py`; never retype,
   correct, shorten inside a line or complete it. A paraphrase is never shown as the verse.
4. **A quotation («…») is word for word** in the recorded source quote.
5. **A picture is the documented subject**: its source page identifies it, and author, licence
   and source are recorded for it, in CREDITS, never drawn on the reel. Never place one so that it seems to show something it does
   not (a mosque under a line naming an excavation site).
6. **Never invent or generate** a picture, a line of poetry, a fact, a name, an author or a licence.
7. **What cannot be verified is flagged, never presented as fact**: listed as `UNVERIFIED` in
   SOURCES.txt, and its scenes carry the tag «غير موثّق» on screen. Do not remove, cover or
   work around the tag. Fix the source or cut the line.
8. **You check what the code cannot**: that the quote really supports the sentence, that names
   and numbers written as words match it, and that a shortened card does not change the meaning.
   If in doubt set `"unverified": "why"` on the line.
9. **If sources disagree, say so** to the user (and on screen if the line stays). Do not pick silently.

## Other rules
- No synthetic or imitated voice. Do not call any text-to-speech. Voice is the user's, or absent.
- **No attribution on screen.** The frame carries the page name and tagline only. Every run writes a
  caption block in `out/CREDITS.txt` (each picture's author and licence, the music, ShareAlike when it
  applies); the user pastes that block into the post caption. That line is what satisfies CC BY.
- A picture enters the reel only after you have looked at it and recorded a `keep` verdict.
- A poem is shown as that poet's words, not as a statement of fact.
- Publish nothing without the user's OK.

## Workflow

### 0. Setup (once per machine)
If pip refuses to install system-wide, use a virtual environment (README.md) and run every script
with it.
```bash
python3 -m pip install -r $SKILL/requirements.txt
python3 $SKILL/scripts/fetch_fonts.py        # three OFL fonts
python3 $SKILL/scripts/doctor.py             # must show no MISSING
```

In the Claude app (not Claude Code), see README "Install in the Claude app": five source
domains must be allowed under Settings, or the user pastes the pictures and sources into the chat.
For each reel: `python3 $SKILL/scripts/new_project.py $P`.

### Ask these three first
Before the first build, ask in one short message, each with a suggestion so the user can answer with
one word. Take whatever the user already gave and ask only the rest. Never ask them again mid-run.
1. **Palette** — suggest the one that suits the subject and say in a line why: `classic` (aged cream
   and burnt orange) by default, or `teal-studio` when the user wants the look of the Amman reel. The
   others are in "Choose the palette" below.
2. **Footer text** — the page name and the tagline for the channel band (`brand.name`,
   `brand.tagline`). If the user has a page from an earlier reel, suggest that same name and tagline,
   unchanged, and use it unless they say otherwise.
3. **Sound** — «عندك تعليق جاهز ولا بدك تربط إليفن لابس؟»: their own recording, ElevenLabs
   narration, or silent. Both paths are under "Sound" at the end.

These three are asked up front. Everything else is asked when its step arrives, and only what blocks
you (for example, which meaning of an ambiguous name, or the kind of text if the user did not say).

### 1. Identify the topic
```bash
python3 $SKILL/scripts/topic.py $P "عمّان"       # lists what the name could mean
python3 $SKILL/scripts/topic.py $P --pick Q3805  # the one the user means
```
If two candidates are both plausible (عمّان / عُمان), ask. Read `research/background.txt`.

### 2. Get the text: poem, narration or information
Take the kind the user asked for. If they did not say, ask once: «قصيدة، تعليق وثائقي، أم معلومات؟».
All three go through the same steps afterwards.

| Kind | What it is | How it gets in |
| --- | --- | --- |
| Poem | a real poet's lines, copied | `find_text.py`, then `use_text.py $P PAGEID LINES` |
| Documentary narration | your sentences, telling a story, each backed by a source | `add_source.py`, then `use_text.py $P --script script.json` |
| Plain information | short factual lines, no storytelling colour | the same as narration, with `"mode": "info"` |

**Poem**
```bash
python3 $SKILL/scripts/find_text.py $P                               # default queries
python3 $SKILL/scripts/find_text.py $P --query "قصيدة في دمشق"        # your own
python3 $SKILL/scripts/find_text.py $P --page "exact Wikisource title"
python3 $SKILL/scripts/use_text.py  $P <pageid> 94-95,100-101
```
Read `research/texts.md`, then the whole poem in `research/texts/<pageid>.json`. Choose 2-8 lines
that are about this subject (not a namesake) and read well alone: a line cut from a satire or a
lament can mislead. Tell the user the poet, title, address and why. Transcriptions can contain
errors: say so, and compare with a printed edition if the user has one. Only public-domain
authors pass without `--rights`; use it only with permission the user states. If you skip lines,
say so (SOURCES.txt records the line numbers).

**Narration or information**
```bash
python3 $SKILL/scripts/add_source.py $P --wikipedia "عمان (مدينة)"
python3 $SKILL/scripts/add_source.py $P "https://an-official-or-reference-page"
python3 $SKILL/scripts/add_source.py $P --file page.txt --name "Author, Book, p. 12"
python3 $SKILL/scripts/use_text.py  $P --script script.json
```
Prefer official, museum, academic and reference pages; check important figures in a second source.
Read `research/sources/<id>.txt`, write 3-8 short lines, and give each its quote:
```json
{"mode": "narration", "lines": [
  {"text": "أُنشئت المدينة على تلالٍ سبعة.",
   "cards": ["المدينة", "على تلالٍ سبعة"],
   "sources": [{"id": "s01", "quote": "وقد أُنشئت المدينة على تلال سبعة"}]}
]}
```
Write digits as digits, so the code can match them. A line with no factual claim (an opening or
closing phrase) takes `"no_claim": true`; use it only when that is really so. Verse quoted inside
narration goes in «…», copied from a saved source. Show the user the text before building.

**The user's own text** (any kind): `use_text.py $P --own file.txt --by "Name" --mode narration`.
It is tagged unverified. To lift the tag from factual lines, save their sources and use `--script`.

### 3. Find the pictures
```bash
python3 $SKILL/scripts/find_images.py $P                      # Wikimedia Commons
python3 $SKILL/scripts/find_images.py $P --openverse          # also Openverse
python3 $SKILL/scripts/find_images.py $P --query "Amman Jordan citadel" --query "Ain Ghazal statue"
python3 $SKILL/scripts/find_images.py $P --category "Amman Citadel"
```
Queries, filters and the licence list are in `references/research.md`. Add queries for the things
the chosen lines name. For a historic subject lower `--min-side` to 800.
Open `research/candidates.jpg`, then every file you might use, at full size. Look for people,
namesakes (a different place with the same name), collages, watermarks and haze.
```bash
python3 $SKILL/scripts/review.py $P --keep c010 c013 --reject c029="four visitors below the columns"
```
Reject a picture where the style cannot use its people. Very small, distant figures may instead be
removed with `images.<id>.erase` boxes; zoom in afterwards. The metadata filter cannot see pixels,
so this look is the only real check. Aim for 5-8 cut-out subjects; search again if short.

### Choose the palette
Set `"palette"` in `reel.json` **before** step 4 (the grade is baked into the cut-outs; after a
change rerun `prep.py`).

| Palette | Colours | What it says |
| --- | --- | --- |
| `classic` | aged cream and burnt-to-luminous orange | archive warmth, memory, heritage |
| `ink-amber` | deep ink-blue with amber highlights | night, depth, thought; science, biography, elegy |
| `copper-olive` | aged copper and olive | land, craft, patina; places, trades, antiquity |
| `sepia` | neutral sepia | the document speaking for itself; testimony, plain information |

(`teal-studio` is the first Amman reel's look, kept to reproduce it.)

**The point is a fresh, distinctive look per reel while the layout and identity stay constant:
never an abrupt switch, never a different layout.** A palette changes colour only. Frame, zones,
fonts, cards, motion and page name stay as they are. Ask which palette the page's last reel used
(or read its `reel.json`), and move from it by a step, not a jump:
```json
"palette": {"from": "classic", "to": "ink-amber", "mix": 0.33}
```
then 0.67 on a later reel, then `"ink-amber"`. Choose the direction that suits the subject, say in
one line what it says, and show stills before the full build. The answer to the opening palette
question wins over all of this: apply it and do not ask again.

### 4. Cut out the subjects
Add `assets` entries to `reel.json` (`references/images.md`), then:
```bash
python3 $SKILL/scripts/look.py $P c010       # pixel grid for coordinates
python3 $SKILL/scripts/prep.py $P
```
**Open `work/assets.jpg`.** A "successful" cut can still be a grey slab, a missing capital or sky
left between columns. Fix settings and rerun. You need cut-outs and some `full` pictures.

### 5. Plan the scenes
```bash
python3 $SKILL/scripts/plan.py $P --write
```
This is a first draft: it rotates assets without knowing what they show. Edit `scenes` so the
picture matches the words, the subject fills most of the window, something new arrives every
0.3-0.5 s, scenes last about 1.6-3 s and no card covers the detail the line is about.
Read `references/style.md` first.

### 6. Look, fix, repeat
```bash
python3 $SKILL/scripts/check.py  $P
python3 $SKILL/scripts/audio.py  $P voice && python3 $SKILL/scripts/score.py $P
python3 $SKILL/scripts/render.py $P sheet            # work/sheet.jpg
python3 $SKILL/scripts/render.py $P stills 2.0 9.5   # work/stills/
```

### 7. Build
```bash
python3 $SKILL/scripts/build.py $P
```
Writes `out/reel.mp4`, `out/CREDITS.txt`, `out/SOURCES.txt` (dated copies in `out/credits/` and
`out/sources/`), and the narration twice: `out/NARRATION.txt`, the lines as plain text with no
header so the user can copy and reuse them, and `out/NARRATION.srt`, one subtitle per line with its
real timings. The build stops on a quote missing from its source, changed verse, a card with
words the text does not have, or a picture without author, licence and source. Read SOURCES.txt
from top to bottom, then extract frames from the video and look at them.

### 8. Report
Path and duration; kind of text and its sources; the palette; how many pictures, under which
licences; what you erased; **every unverified line, first and plainly**. You cannot hear audio: say it was checked by level only.
Hand over the caption block from `out/CREDITS.txt`, plus `out/NARRATION.txt` and `out/NARRATION.srt`. It is the
only place the photographers and licences are named, since nothing on screen names them. Mention
ShareAlike if it appears. Name the voice that speaks the reel, or say plainly that the file carries
no voiceover and why.

## Sound: ask once, then take one of two paths
The skill never invents a voice out of nothing, and never imitates a real person. The words are on
screen; the sound is either the user's own recording, or narration the skill generates through
ElevenLabs with a stock voice.

This is the third of the three questions asked at the start. If the user already answered it, use that
answer and do not ask again. If they left it open, ask once at the audio step: «عندك تعليق جاهز ولا بدك تربط إليفن لابس؟»

**Path 1, they have a recording.** Put the files in `$P/voice`, set `lines[].voice`, delete every
`lines[].at`, `duration` and `scenes`, then repeat steps 5-7. Their own track goes in `music.file`
with `music.author` and `music.license`.

**Path 2, ElevenLabs is connected to the chat.** Then you make the narration yourself:
1. List the voices the connector offers and choose the free stock voice that fits this reel's mood:
   a calm documentary narrator for a historical or elegiac subject, a warmer and slower voice for
   poetry, a brighter and faster one for a lively city reel. Pick by the mood of the lines, not by
   name alone, and say in one line why that voice fits.
2. Generate one clip per line, the line's own words, nothing added. Save each clip into `$P/voice/`
   and set `lines[].voice` to it.
3. Write the choice into `reel.json` so the build records it:
   `"voice": {"name": "<voice name>", "id": "<voice_id>", "provider": "ElevenLabs"}`.
4. Delete every `lines[].at`, `duration` and `scenes`, then repeat steps 5-7: the timings now come
   from the real audio, so the picture follows the voice.
5. In the report, name the voice you chose and why. `out/CREDITS.txt` carries it too.
Generation spends the user's ElevenLabs credits. Price it first when the tool offers an estimate,
and never generate a second time to retry a clip the user did not ask to redo.

**Neither path:** the reel goes out silent, carrying only the synthesised bed. Say that plainly in
the report, and hand over the file with the lines and their timings so a voice can be added later.
Lines are timed by length when there is no voice (`lines.seconds` overrides).

## Repeating a run
Everything fetched is kept in `$P/research` (answers, files, hashes, verdicts, text source), so
rerunning gives the same result offline. `--refresh` asks the servers again.
`find_images.py $P --refetch` restores missing files and warns if a source file changed.

## Changing one thing on an approved reel
Edit only that field in `reel.json` (for example `brand`), rebuild into a copy of the project,
and compare frames. Do not re-plan scenes or re-time the voice.
