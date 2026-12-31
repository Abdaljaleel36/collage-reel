# Amman example

The plan of the real Amman reel: 27 scenes and their entrance times as they were, the six narration
lines as the page owner wrote them, and the on-screen words that survive in the original renderer.
The lines are his own writing and ship under the same MIT licence as the rest of the package.

Every line carries its sources. `research/sources/` holds the sentences quoted for each line, word for
word, from three Wikipedia articles; `research/sources/index.json` gives the article, the link, the
read date and the licence (CC BY-SA 4.0). `scripts/check.py` prints 0 errors and 0 warnings on this
example.

To use it as a template: put your own text in `lines[].text`, save the sources you actually read with
`add_source.py`, and give each line its `sources` quote.

## Use it
```bash
python3 $SKILL/scripts/new_project.py $P
cp $SKILL/examples/amman/reel.json $P/
python3 $SKILL/scripts/find_images.py $P --from-plan     # downloads the files below
# look at research/candidates.jpg, each file and the clip, then:
python3 $SKILL/scripts/review.py $P --keep t1 t2 t3 t4 c1 c2 g1 g2 w3 w5 clip
python3 $SKILL/scripts/prep.py $P                        # then open work/assets.jpg
python3 $SKILL/scripts/check.py $P
python3 $SKILL/scripts/render.py $P sheet
python3 $SKILL/scripts/render.py $P video                # silent: work/silent.mp4
python3 $SKILL/scripts/build.py $P                       # with the synthesised bed: out/reel.mp4
```

## Pictures and clip (all Wikimedia Commons; none is in this package)
| id | Author | Licence | File | How sure it is the original's file |
| --- | --- | --- | --- | --- |
| t1 | Dosseman | CC BY-SA 4.0 | Roman Theatre in Amman 0188.jpg | best match by author and licence |
| t2 | Bernard Gagnon | CC BY-SA 4.0 | Roman theater of Amman 01.jpg | the only match found |
| t3 | Medullaoblongata Projekt | CC BY-SA 4.0 | Left side of the Roman Theatre in Amman.jpg | best match |
| t4 | Zairon | CC BY-SA 3.0 | Amman Amphitheater 04.JPG | best match |
| c1 | Mohammad hajeer | CC BY-SA 4.0 | Temple of Hercules, Amman Citadel 43.jpg | substitute: the original had a person at a column base |
| c2 | AliAbuRas | CC BY-SA 4.0 | Temple of Hercules and Umayyad Palace - Amman citadel.jpg | matches the description |
| g1 | ALFGRN | CC BY-SA 2.0 | Ain Ghazal statue frontal.jpg | best match; Commons files it under the Louvre statue (DAO 96) |
| g2 | Osama Shukir Muhammed Amin FRCP(Glasg) | CC BY-SA 4.0 | Micah, Ain Ghazal Statue, the British Museum.jpg | best match |
| w3 | Berthold Werner | CC BY 3.0 | Amman BW 0.JPG | matches the description |
| w5 | Gary Bembridge | CC BY 2.0 | 2015-09-11 Roman Amphitheatre Amman Jordan.jpg | matches the description |
| clip | Deror_avi | CC BY-SA 3.0 | Amman Citadel View P1090414.ogv | matches the description |

`images.t1.erase` and `images.t3.erase` paint out small distant figures. Check them after `prep.py`.
ShareAlike applies to pictures adapted from CC BY-SA files.
