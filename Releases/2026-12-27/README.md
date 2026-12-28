# Arrakeen source snapshot, 27 December 2026

These are independent scene builders, character studies and edit tools. They have separate starting points. No single city scene combines them. In particular, the ten-second cut predates the new site models and the later greeting and gait studies.

## Working copies

Use Blender 5.3.1 in a fresh background session for each Blender step. Start with disposable copies of the named inputs. Keep the directory structure, leave output paths empty and keep Python assertions enabled. Site extraction removes unrelated objects in memory. The model builder starts from an empty scene. Generated measurements and reports can be replaced on a repeat run. Source scenes, rigs, third-party references, generated data and media are local dependencies.

For a Blender step with a scene, the command pattern is `blender -b --factory-startup --disable-autoexec INPUT.blend --python-exit-code 1 --python SCRIPT.py -- ARGS`. Omit the scene argument for an empty session. Use NumPy for standalone data steps. The MP4 check also uses Pillow.

## Industrial models

In `FlightPreview/Mesas/HarvesterCarrier02`, the v07 builder pairs harvester v05 and the v04 carrier base. This procedural model can be built without a city file. Run from that directory in an empty workspace.

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build_v07.py -- pair.blend
blender -b --factory-startup --disable-autoexec pair.blend --python-exit-code 1 --python materials.py -- color.blend
```

The saved checks found no loose pieces and no frame intersection with the carrier in the docked and lowered positions. The geometric checks cover these poses only. The pair remains separate from city traffic.

## Factory and spaceport

Both `FlightPreview/Mesas/SpiceFactory01` and `FlightPreview/Mesas/Spaceport01` start with local copies of `Arrakis_1_6_16b_Clasp.blend`. Each uses its own shape kit. These are the v01 clay models.

1. Run each folder's `extract.py` on the city. It writes `Factory_site_base.blend` or `Port_site_base.blend`.
2. Run `movers.py` on the city once for the factory. For the port run it twice with arguments `0 2` and `1 2`.
3. Run `build.py` on each site base with a new output filename such as `Spice_factory_v01_clay.blend` or `Spaceport_v01_clay.blend`.
4. Reopen the output for `checks.py`. The factory needs no arguments. Run the port checks separately with `parts` and `traffic`.

The factory report lists zero loose parts and no sampled mover overlaps. The port report lists zero loose modules. Across 56 traffic frames the container stacks overlapped the broad bounds of the stack cranes. The test cannot distinguish crane clearance from contact inside those bounds. Neither report establishes continuous clearance.

## Selected surface and atmosphere passes

Run `LookUpgrade_2026-12-27/selected.py` on a fresh Clasp 1.6.16b copy. This in-memory entry point extracts only the 1.7 mineral wash, 1.9b gentle wear and 1.917 airborne dust branches. The material list records the 32 stone, sand and metal targets shared by the two surface passes. Dust uses the existing volume material. The cistern keeps its original water shader. The script does not save or render.

## Cockpit appearance study

Work under `FlightPreview/Mesas/Fleet116/Ornithopter32`. The cockpit changes are cosmetic. The source files check specific scene hashes. A newly saved copy can differ byte-for-byte, so use the original matching checkpoint for each stage.

1. On the sibling `Ornithopter31/Ornithopter_v31.blend`, run `work/surface32.py` with `--save-candidate` to build the panel and leather surface study. The public copy refuses to overwrite v32.
2. On v32, run `work/audit.py`, then `projection.py`, `clearance.py` and `hide_four_pairs.py` under `FloatingBoltReview/work`. Run that folder's `verify_scene.py` on v32 and then v32a to compare visibility.
3. On v32a, run `ControlDetail_02/work/finish.py` with `--save`. Run that folder's `check.py` first on v32a and then v32c. The stored contact and transform arrays matched across 250 frames representing one distinct pose. This is a static fit check.

## Character studies

The two studies under `Trailer` have different source rigs. Each requires existing local measurements.

- **Hayt 08c** uses `Hayt_Gait_08c` and the local `Hayt_08_Gait_02.blend`. Supply `../Hayt_Gait_192a/baseline.npz`, `audit.npz`, `Review_08/verifiedb.npz`, `Review_08c/retimed.npy` and the local garment measurements `donor.npy`. Run `anchors08c.py` on the source, then `strideC.py` with Blender's mathutils and `drapeC.py` with NumPy. Run `bakeC.py` on the source and `checkC.py` on the result, then `measuresC.py` with Python. The 95 samples from frames 6480 through 6574 show no boot or hand crossings with the skirt. Other contacts remain, including hands against the coat. The study covers the approach to the greeting.
- **Clasp 1.92f** is a separate framing and finger contact candidate in `Forearm_Clasp_192f`. Use the E02 straight-on scene and `E02.npz` in `../Forearm_Clasp_192e`, the earlier `parts.json`, `clasp_in.npz` and `contact_shells.npz` in `../Forearm_Clasp_192c`, and local `seat.npz`. Run `patches.py` on E02, `fitPads4.py` with NumPy and `build.py` on E02. Reopen F01 for `verify.py`. The saved checks covered 82 proximity samples. They measure surface distances. Grip forces were not simulated.

## Ten-second edit

`Trailer/Fresh192_10s_2026-12-27/cut.json` joins the factory at frames 677 to 796 to the greeting at 6510 to 6629. The original water shader was restored for this edit. Supply the two numbered PNG sequences with matching per-frame JSON sidecars. In separate empty Blender sessions run `encode.py` and then `decode.py`. Run `verify_mp4.py` with Python. Full verification needs the local `source.json`, its referenced study and trailer files, and the original Clasp scene. The archived comparisons cover all 240 frames at 24 fps with the cut at frame 121.

The source transfer checked syntax, configuration and existing measurement records. It did not rebuild the scenes or render the footage.
