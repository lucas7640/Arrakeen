# Arrakeen 1.5 · Ornithopter and Atlas

This repository release follows the pilot aircraft from the four-seat Swift prototype through Nightjar to Spearpoint. The final cockpit has original stroke lettering, animated instrument faces and a moving chart of the fictional city. The gold line follows the saved Blender shot. The chart scrolls and rotates beneath a fixed marker as the shot plays.

## Build from High Watch

Use Blender 5.3.1 and a disposable checkout. The starting scene is [High Watch 1.4.1](../1.4.1/Checkpoints.csv), supplied separately. Check its SHA-256 against that inventory. The repository does not contain the required scene. Keep the local Blender checkpoint names below, including their original 1.6.x design numbers.

Place the starting file in `FlightPreview/Mesas`. Run each row in that directory in a fresh background process with the indicated input. For example, the first command is

```sh
blender --background --factory-startup --disable-autoexec Arrakis_1_4_1_High_Watch.blend --python-exit-code 1 -P swift151.py
```

| Script | Input | Result |
| --- | --- | --- |
| `swift151.py` | `Arrakis_1_4_1_High_Watch.blend` | Swift cabin and eight blades |
| `nightjar161.py` | `Arrakis_1_5_1_Swift_Prototype.blend` | Four crew seats, six passenger seats and animated wings |
| `twintail.py` | `Arrakis_1_6_1_Nightjar.blend` | Paired tail outlets |
| `spearpoint.py` | `Arrakis_1_6_2_Twin_Tail.blend` | Spearpoint canopy and extended wings |
| `c1fins.py` | `Arrakis_1_6_3_Spearpoint_C1.blend` | Twin vertical fins |
| `flight_deck.py` | `Arrakis_1_6_4_Spearpoint_Twin_Fins.blend` | Cockpit instruments and lighting |
| `atlas166.py` | `Arrakis_1_6_5_Flight_Deck.blend` | Generates `Deck166/Arrakeen.png` from the city and saved animation |
| `atlas_deck166.py` | Same Flight Deck file | Packs the chart and adds lettering in `Atlas_Display_Only.blend` |

Start with empty output paths. The Swift and Spearpoint builders tag their saved copies so the next stage can recognize a fresh build as well as the original archived checkpoint. The tag identifies the build stage and does not verify file integrity.

## Check the result

Use the same command pattern with `njcheck.py` on Nightjar and `c1check.py` on Spearpoint C1. Inspect the reported overlap counts for 80 and 40 sampled poses respectively. These samples cover only part of the animation.

Run `verify_atlas.py` on `Atlas_Display_Only.blend` to check the packed chart, numeric labels, glyph mesh and display position and rotation across all 7,200 frames. The display reads the existing animation and does not steer the aircraft.
