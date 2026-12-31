# reel.json

## Top level
| Field | Meaning |
| --- | --- |
| `topic` | set by `topic.py` |
| `mode` | `poem`, `narration` or `info` |
| `palette` | a name, or `{"from", "to", "mix"}` |
| `brand` | `name`, `tagline` (both optional) |
| `duration` | seconds; optional, otherwise from the lines and scenes |
| `music` | `file`, `author`, `license` (empty: synthesised) |
| `board` | up to 12 tile labels |
| `lines` | the text |
| `images` | per picture: `author`, `license`, `source`, `erase`, `commons` (file title for `--from-plan`) |
| `assets` | prepared pictures (see images.md) |
| `scenes` | the plan |
| `text_record` | written by `use_text.py` for a poem or the user's own text |

## Lines
| Field | Meaning |
| --- | --- |
| `text` | the line |
| `cards` | the words of it that may appear on cards |
| `sources` | `[{"id": "s01", "quote": "..."}]` |
| `verse` | `{"pageid", "n"}`, written by `use_text.py` |
| `no_claim` | true when the line states no fact |
| `unverified` | why; its scenes carry «غير موثّق» |
| `voice` | the user's recording, relative to the project |
| `at`, `duration`, `seconds` | timing overrides |

An empty `text` is allowed only with `unverified`; it marks words whose line is still missing.

## Scenes
| Field | Meaning |
| --- | --- |
| `t0` | start, seconds; the first is 0 |
| `key` | a name for messages |
| `slot` | board tile 0-11 |
| `base` | a `clip` asset filling the window |
| `layers` | what is drawn |
| `at` | entrance time of each layer, same count and order as `layers` |

## Layer types
Positions `x`, `y` (centre) and sizes `w`, `h` are fractions of the scene canvas; `rot` is degrees.

| type | Fields |
| --- | --- |
| `backdrop` | `asset` |
| `confetti` | none |
| `sun` | `x`, `y`, `s` (size, fraction of height) |
| `cloud` | `x`, `y`, `w`, `h`, `seed` |
| `photo` | `asset`, `x`, `y`, `w`, `h`, `rot`, `seed` |
| `cut` | `asset`, `x`, `y`, `h`, `w` (maximum), `rot` |
| `strip` | `asset`, `x`, `y` (bottom edge), `w`, `h`, `seed` |
| `card` | `text`, `x`, `y`, `size`, `font`, `seed` |
| `headline` | `text`, `x`, `y`, `size`, `color`, `font` |
| `band` | `y`, `w`, `h`, `color` |
| `paper` | `x`, `y`, `w`, `h`, `rot`, `seed` |
| `rosette` | `x`, `y`, `s`, `color` |
| `palm` | `x`, `y` (foot), `s` |
