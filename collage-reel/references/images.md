# Images

## Choosing
- The documented subject only: the source page says what it shows.
- Sharp, at least 1000 px on the short side (800 for historic subjects).
- One clear subject for a cut; wide views for `full`.
- Refuse namesakes, collages, watermarks, heavy haze, and people the style cannot use.

## Assets in reel.json
```json
"assets": {
  "statue": {"image": "c010", "method": "rect", "rect": [0.05, 0.08, 0.95, 0.99]},
  "city":   {"image": "c013", "method": "full", "crop": [0, 0.5, 1, 1]}
}
```
All coordinates are fractions of the picture (`crop` first, then `rect`/`points` inside the crop).
`look.py PROJECT c010` draws the grid on the whole picture.

## Cut methods
| method | For | Settings |
| --- | --- | --- |
| `full` | a photo card | `crop` |
| `rect` | a subject that differs from its surroundings (GrabCut) | `rect` |
| `poly` | when the automatic cut fails: trace it | `points` |
| `sky` | columns or towers against blue or white sky | `cloud_sat`, `cloud_val` |
| `dark` | a lit object on a dark museum background | `level` |
| `clip` | a video used as a scene's `base` | `start`, `seconds` |

Cut-outs are classical OpenCV, not a neural remover. Open `work/assets.jpg` every time.

## Removing figures
`"images": {"c013": {"erase": [[x0, y0, x1, y1]]}}` paints small, distant figures out from their
surroundings. Only for small ones; zoom in afterwards. If the figure is large, reject the picture.

## Clouds
Clouds are drawn (`cloud` layer); no cloud pictures are needed.
