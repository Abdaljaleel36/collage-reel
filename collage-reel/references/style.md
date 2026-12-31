# Style

Read this before planning scenes. Numbers marked "reference" were measured from the reel that
inspired the frame; the layout numbers are the ones in `scripts/chrome.py`.

## Layout (1080x1920, 30 fps)
| Zone | Box | Content |
| --- | --- | --- |
| Heading | y 152 | «لوحة المشاهد» |
| Scenes board | x 110-970, y 206-600 | 4 x 3 tiles; the current one is lit |
| Label | y 664 | «بعد التحريك» |
| Preview window | x 20-1060, y 690-1360 | everything that changes |
| Timeline | x 120-960, y 1396-1600 | writing, scenes, voice, music, playhead |
| Channel band | from y 1698 | page name and tagline only — never attribution; that goes in `out/CREDITS.txt` |

The frame never moves and is never cut.

## Safe area in a scene
A scene is drawn on a 1206x777 canvas; positions in the plan are fractions of it. The view is
slightly zoomed and drifts, so keep words and faces between 0.08 and 0.92. The tag «غير موثّق»
sits top right: leave that corner free of words.

## Fonts
| Role | Font | Use |
| --- | --- | --- |
| display | Lalezar | headlines, cards, page name |
| accent | Aref Ruqaa | tagline |
| ui | Alexandria Bold | board labels, timeline |

## Colours and grade
Palettes are in `templates/palettes.json`. Each gives paper, card, deep ground, sun, one accent and
the two ends of the photo grade. One deep ground, one sun, cream cards, one accent. Change the
palette, never the layout.

## Scene recipe, bottom layer first
1. `backdrop`: grain, a faded photo, glow, dune, palms.
2. `confetti` (always drawn under the subjects).
3. `sun`, `cloud`.
4. `photo` cards and `cut` subjects. The main subject fills most of the window.
5. `card` or `headline`.
6. `band` as the ground the scene stands on.

A scene carries 8 to 12 things. Three is not a collage.

## Motion
A layer enters at its `at` time: fade, settle from 106 % to 100 %, small rise, 0.18 s. Layers at 0
are already there when the scene starts. The whole scene drifts slowly. Something new arrives every
0.3-0.5 s.

## Pacing
Scenes of about 1.6-3 s (reference average 1.84 s). Five-second scenes read flat.

## Audio
Voice (the user's) over a bed, ducked, mixed to -16 LUFS. Without a voice the bed plays alone.
