# Vesper, Caravan and Tides

This source snapshot covers Alia's ceremonial appearance and two layers of city animation over 6,672 frames at 24 fps. The builders start from local Blender checkpoints. The model meshes, scene files, camera cache and generated arrays are separate inputs or outputs and are not distributed here.

Work in a disposable copy of `FlightPreview/Mesas` with the directory names intact. Use Blender 5.3.1 with its bundled hair nodes. The standalone Python steps use NumPy and Shapely 2. Use empty output locations because the scripts regenerate intermediate files. For Blender scripts use `blender -b --factory-startup --disable-autoexec INPUT.blend --python-exit-code 1 -P SCRIPT.py -- ARGS`. Keep the trailing `--` even when there are no arguments. The shared scene setup and save helper live in `Sirocco167c/common.py`.

## Vesper 1.6.10i

1. Run `Cast161/groom.py` on a copy of the 1.6.0 Alia stillsuit figure with arguments `Cast161/Alia_stillsuit_161_groom05.blend full hero`. Use an absolute output path. The builder generates the scalp, guides, strands, brows and lashes.
2. Run `Vesper1610i/vesper.py` on Loggia 1.6.10h with `save`. It fits the new head and groom using the eyes, keeps the ceremony outfit and adds motion at the ends of the hair. Omit `save` for an in-memory check. The next stage expects `Arrakis_1_6_10i_Vesper.blend`.

## Caravan 1.6.11a

In `Caravan1611a`, create an empty `geo` directory. Supply the matching camera transforms at `Sirocco167c/PreviewCache/cast.npy` for route scoring.

1. Run `extract.py`, `instances.py` and `guard.py` separately in Blender on Vesper.
2. Run `pavement.py`, `block.py`, `select_routes.py`, `drive.py` and `verify.py` in sequence with Python.
3. Run `bake.py` on Vesper in Blender. Reopen the resulting Caravan file for `bake.py` with `check` and for `guard.py` separately. Run `verify.py --reopen` with Python. Keep the generated data for Tides.

Dray 01 stays parked. The saved animation passed checks for 39 moving vehicles and 741 moving pairs, with zero road misses or static intersections in the sampled geometry.

## Tides 1.6.11b

1. In `Tides1611b`, run `inspect_city.py` and `floors.py` on Caravan in Blender. Run `routes.py` and then `dispatch.py` with Python.
2. Run `stage.py` on Caravan with `save`. Run it again on the new Tides file with `reopen`, then run `verify.py` with Python.

The shot contains 1,698 walkers in 426 groups on 42 routes. Seven saved Blender frames showed a maximum path error of 4.1 mm rounded up. Estimated pedestrian clearance to traffic was 2.87 m at 2 Hz. These samples do not establish continuous clearance or final rendered visibility.
