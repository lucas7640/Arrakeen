# Focus: camera-based render optimisation (Arrakeen flight)

Started from `Finish1612\Arrakis_1_6_12b_Finish.blend`, which is unchanged. Everything here is new. Results: `RESULTS.md`.

## Run it again when the city file changes
```
powershell -ExecutionPolicy Bypass -File run_focus.ps1 -City <full path of the city .blend> -Out <full path of a NEW .blend>
```
It surveys the flight, scores every object by its size on screen, optimises, and saves a new file. It refuses to overwrite a file. Close other heavy Blender work first (needs about 20 GB of memory). The report prints at the end and is also stored in the new file as the text `Focus | report`.

Always run it on the normal city file, never on a Focus file. Edit the normal city file, then run it again. In a Focus file, the text `Focus | undo` puts everything back.

## Render
```
blender -b --factory-startup <Focus file> --python-exit-code 1 -P render.py -- PREVIEW <folder> 677 796
```
PREVIEW, REVIEW or FINAL, then folder, first frame, last frame, and optionally every Nth frame. Existing frames are skipped, so a stopped render can go on. **The full FINAL render needs Lucas's go-ahead.**

## What it does (all switches and numbers in `focus_config.json`)
| Step | What | Why |
|---|---|---|
| clear_view | Paul's cloak, hood, coat, neck cloth and left shoulder belt are not seen by the camera in frames 4226 to 4416 | they covered the whole zoom to Alia; shadows and reflections stay |
| wing_blur | extra blur steps of the wings from 5 to 3 | each extra step made the whole scene, hair included, be worked out again |
| store_hair | Hayt's and ceremony Alia's hair is grown once and stored, full strand count | Hayt's took 13 s, many times per frame. The strands also got reshuffled by rounding from frame to frame; stored hair does not. Strands that move with head and clothes glide between moments stored every 20 frames |
| one_object | cockpit and hull parts that never move against each other become one object | motion blur follows a few objects instead of 409 |
| hidden_waste | hidden hair is not recalculated | |
| detail | reduced shapes for small objects, one level for the whole flight | **off**: it saved no measurable time, because equal models already share one shape, and it damaged some palms |

Presets are in the same file. `special` lists stretches that get more samples: the landing and the walk, 5650 to 6140, twice as many. `render.py` applies it; pressing Render in Blender does not.

## Adding or changing assets
1. Repeated props: use linked copies (Alt+D or collection instances), not full copies.
2. New hair: add its name to `hair_store.objects` and its frame range to `hair_store.frames`. Hair must hang on the same bone or parent as its scalp. Hair not on the list still works, it is only slow.
3. New ornithopter: `one_object.anchors` names one hull part (`Ornithopter 2.3 | Canopy glass`). If that name changes, put the new one there, or the log says `anchor missing` and the cockpit stays slow.
4. Parts lit by lights that are limited to certain objects are kept apart automatically, so their light stays the same.
5. Do not raise `motion steps` on an object above 1 unless it swings like a wing. One such object slows the whole scene.
6. New clothes on Paul: check the zoom at 4226 to 4416, and add covering parts to `clear_view.objects` and `one_object.leave`.
7. Names or collections containing Alia, Vesper, Paul, Hayt, ceremony, cockpit are never reduced.

## Checking
`bench.ps1` times single frames at full quality and waits for the graphics card. `compare.py diff before.png after.png out.jpg` shows before, after and the difference times 8. `follow.py` looks for light jumps between frames in a row. `compare.py noise` measures grain: if new lights or shiny floors raise it well above 8, add the stretch to `special`.

## Not in this file yet
Palace materials, new palace walls and pyramid, ornithopter 3.1 and the latest cast fixes were not in city file 1.6.12b. Times change when they arrive: run the script and measure again.
