# Last Light to Triangle

Triangle 1.6.6b follows six aircraft in a continuous pilot view, then extends the shot from the seat to the landing deck. The first 5,760 frames cover the flight. Another 624 frames cover the exit. At 24 fps the sequence runs **4 minutes 26 seconds**.

The scripts build Blender scenes and verify the motion. Video encoding and final rendering are separate steps.

## Working directory

Run from a disposable copy of `FlightPreview/Mesas`. Use Blender 5.3.1 with NumPy. Keep the subfolder names intact and start with empty output paths. The builders guard their scene destinations. Repeated runs may replace generated charts, reports and motion arrays.

The repository contains the original `Homecoming17/tracks.npz` data. The scenes and project-specific input reports described below are separate local dependencies. If you have Last Light, you can start directly with the flight.

## Build the flight

Place `Arrakis_1_6_4c_Last_Light.blend` in `Twilight164`. The archived input has SHA-256 `88c8e52a55eeb3227f407734965bdee043ee953db09dcdc83addef3f8fa92c42`.

Use Python with NumPy for the two track generators. Each Blender command starts a separate background process.

```sh
python Passage165/choreo.py
python Triangle166/route.py
blender -b --factory-startup --disable-autoexec Twilight164/Arrakis_1_6_4c_Last_Light.blend --python-exit-code 1 -P Passage165/stage.py -- save
blender -b --factory-startup --disable-autoexec Passage165/Arrakis_1_6_5b_Rear_Chevron.blend --python-exit-code 1 -P Triangle166/stage.py -- save
blender -b --factory-startup --disable-autoexec Triangle166/Arrakis_1_6_6_Triangle.blend --python-exit-code 1 -P Triangle166/align.py -- build
blender -b --factory-startup --disable-autoexec Triangle166/Arrakis_1_6_6b_Triangle.blend --python-exit-code 1 -P Triangle166/verify.py
```

Rear Chevron replaces the shot bindings with chapter markers in a new copy. Triangle rebuilds the formation, remaps the instrument animation, packs a new Atlas chart and adds the seat swivel, ramp and departure. The final alignment pass eases Duncan's bank near touchdown.

The verifier reads transforms directly from the reopened scene. It checks the pilot camera, aircraft positions, formation rows, turn direction, landing endpoints and travel toward the rear of the cabin. It writes `Triangle166/flight-check.json`. This is a motion check. It does not test every possible mesh collision, render flicker or exposure change.

## Rebuild Last Light

The lighting pass adds the sunset sky, cockpit fittings, grip sleeves and instanced city lighting. Use the same Blender command pattern as above, running each script in its own process.

| Script in Twilight164 | Input |
| --- | --- |
| `lastlight.py` | Opens `Light163/Arrakis_1_6_3_Basin_Light.blend` itself and saves Sunset |
| `reopen.py` | Load `Twilight164/Arrakis_1_6_4_Sunset.blend` to check fixtures, cameras, materials and linked files |
| `hex_sleeves.py` | Load Sunset again to build the grip revision |
| `finish.py` | Load `Twilight164/Arrakis_1_6_4b_Hex_Grips.blend` to save and reopen Last Light |

The lighting workflow also needs these files from the same source layout.

- `Arrakis_1_5_8_Harkonnen_Blocks.blend`, `Sightline160/Arrakis_1_6_0_Sightline_Test.blend` and `Sightline160/survey.json` for comparison
- `Flight162/target/meta.json` and the `Light163` files `material-map.json`, `mats.json` and `obs.json`
- `Wards123/library.json`, `Underworks133/choices.json` and `Surfaces19/Foundry154/districts.json` for the matching building layout

The scene stores Cycles GPU and OptiX denoising settings. Check device availability before rendering. The lighting scripts do not start a render or change system GPU settings.
