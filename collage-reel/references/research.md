# Research

## Queries
`find_images.py` searches the topic's English and Arabic names. Add a query for each thing the lines
name (a building, an object, a museum piece) and use `--category` for a Commons category, which is
usually better than a search.

## Licences accepted
CC0, public domain, CC BY, CC BY-SA (any version). NC and ND are refused. A picture without author,
licence and source page is refused. Openverse entries (`--openverse`) come from third parties: open
the source page and confirm the licence.

## Quality filters
Short side of at least `--min-side` (1000). Titles naming maps, logos, flags, coats of arms,
diagrams, charts and collages are dropped. Video is not found by search: name a clip in
`images.<id>.commons` and use `--from-plan`.

## What still needs eyes
The filters read metadata, not pixels. Look at every picture for: the wrong place with the same
name, people, watermarks, haze, a collage, a modern reconstruction shown as the original, and a
caption that claims more than the picture shows.

## Text
- Poems: Arabic Wikisource. The death year comes from Wikidata; "unknown" means not cleared, so
  check it yourself before using `--rights`. Transcriptions contain errors.
- Sources: official, museum, academic and reference pages. Wikipedia is CC BY-SA: name it, and
  check important figures elsewhere.
- Openverse allows very few anonymous searches a day; when refused, the Commons results are kept.
- Requests are spaced and retried. Answers are cached in `research/cache`; `--refresh` asks again.
