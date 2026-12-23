# Arrakeen 1.6.11c | Bazaar | Marketplace animation

**Parent** `Tides1611b/Arrakis_1_6_11b_Tides.blend` (unchanged, SHA-256 B5FF244F...96B1)
**Output** `Bazaar1611c/Arrakis_1_6_11c_Bazaar.blend`, 678,158,621 bytes, SHA-256 46645EB4FF6B4750B7FC2AA655633E82EDC4B5CB23FE58C7FA5D31C3F33C1DBF
**Status** Checked numerically and reopened. No render and no visual review. Lucas has not signed off on its appearance.

## What was added

- Cloth wind on all 99 palace market rows (351 canopies). Same meshes, with per-vertex movement limits. Posts, peaks, counters, stock and lamps have a limit of zero.
- The same wind on the awnings of the 1,141 neighbourhood market modules, in four timings so neighbours do not move together.
- 45 streamers, one on an existing finial rod of each large pavilion, in existing market fabrics.
- 160 stallholders using the existing Pilgrim 00-09 figures, only at counters with a clear line to the pilot camera in at least two of six test frames.

All of it is native Geometry Nodes driven by scene time. No keyframes, handlers, caches or new materials.

## Controls

- `Bazaar | Gust field` node group: strength, speed and direction (toward the northeast, 50 degrees).
- Collection `172c | Bazaar • market life`: streamers and stallholders on or off.
- `Bazaar | wind` modifier on each palace row: canopy movement on or off.

## Checks

- `compared.json`: 6,736 meshes, 575 materials, 229 actions, 76 lights, 44 cameras, world and render settings unchanged. The only changed objects are the 99 rows, each with one added modifier. Two node groups were edited, `Wards | Bazaar2` and `Wards | Bazaar5`. Ten image paths are written relative to the new folder and lead to the same files.
- `motion_compared.json`: 9,099 objects at 24 frames and the camera at 1,668 frames, zero difference.
- `verified.json`: evaluated motion at 16 frames.
- `cost.py`: scene update time and mesh totals. This is not render time or VRAM.

## Limits

- The sight test for stallholders used the positions of traffic at frame 1 and stopped 12 m short of the camera, so it does not account for the cockpit frame.
- Canopy movement is about one pixel at the closest view. Streamers are the most readable motion. Appearance needs a render to judge.
- Parked wagons and barrows do not move.

## Files

`build.py` and `motion.py` make the checkpoint. `state.py`, `compare.py`, `trace.py`, `compare_trace.py`, `check.py` and `cost.py` are read-only checks.

**Next in order** 1.6.11d Industrial activity, once Lucas authorizes it.
