# Palace stone set v02 (2026-12-22, waits for Lucas's rating)

Use `Palace_stone_set_v02.blend`: three materials, their anchor `Palace stone | anchor` and the text `share_out.py`. v01 is the first, plainer version. Nothing in the city file was changed.

| Material | Used for |
|---|---|
| `Palace stone 2 | brick` | wall pillars, towers, lower storeys. Same color family as the decks' `Pads | pale sandstone`, for walls without modeled blocks |
| `Palace stone 2 | plasteel` | pyramid slopes, upper walls, Alia's tower shafts and balcony, trim on the decks |
| `Palace stone 2 | plascrete` | footings, flat roofs and terraces, legs and brackets of the royal deck |

## Scale and placing
- No UVs needed. The materials read the anchor empty: metres, turned 10 degrees with the palace, scale 1/1.5. In the city it must sit exactly where the root `Palace landing decks | frame` sits, and be a child of `1.6.12 | World slide`. Then nothing swims when the city slides.
- The 10 degree turn is also stored inside each material (node Vector Rotate, -10 degrees). It fits the palace and Alia's tower. A building with another turn needs a copy with its own anchor and angle.
- Sizes: brick blocks about 2.35 x 1.08 m; plasteel plates 9.6 x 4.8 m with a faint 2.4 x 1.2 m brick pattern and corner pins; plascrete panels 6 x 3 m with tie holes every 1.5 m.
- Fine detail fades out with distance (brick 200 to 900 m, plasteel 300 to 1300 m, plascrete 220 to 900 m; the finest grain from 25 to 130 m).
- `share_out.share({"brick": ..., "plasteel": ..., "plascrete": ...})` gives every face its material by object name, old material and slope. Shapes are not touched. Object names follow `RoyalPads\Palace_rear_base.blend`; check that they match in the city file.

## Scripts
- `stone4.py` builds the materials of v02 (`stone3.py` those of v01, stone4 imports it). `save_set.py` saves the drop-in file. Set the environment variable STONE=stone4 for `lab.py` and `save_set.py`.
- `swatch.py`: fast test wall (about 2 s a picture). `lab.py`: palace, decks and Alia's tower in the film's evening light. It needs a file with palace and decks: `blender -b RoyalPads\Palace_rear_base.blend --python RoyalPads\build.py -- OUT.blend lower,upper`.

## Checked
- Looked at near (about 6 m), middle, from the air and from about 1.8 km. Stills only, no motion test, so flicker in flight is not ruled out.
- Render time run alone, 1280x720, 32 samples: view from the air 2.5 s (v01 2.3 s), palace wall 2.6 s (v01 2.4 s).
- Tried and dropped: thin cast layers in the plascrete (looked like wood grain), broken patches with pebbles (looked like lichen), strongly scoured patches in the plasteel (white blotches in low sun).
- Not included: the green wall panels (they now look plain next to the stone), green and bronze trim, streets and other buildings.
