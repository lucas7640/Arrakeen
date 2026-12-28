# Spice factory v01, clay stage (2026-12-27)

Lucas's rating of the clay, 2026-12-27: Really good. Nothing was changed in the city file. The .blend files stay on Lucas's PC.

Newest file: `Spice_factory_v01_clay.blend`. Made from a copy of the factory site in `Clasp1616\Arrakis_1_6_16b_Clasp.blend` (frame 735). It holds the kept old factory, the ground and ridge, the real flight camera for frames 640 to 800, and the new parts in the collection `Spice factory v01 | new parts`.

## New in v01
- Control tower on the same spot (city metres 4552, -14354), with an open loading bay on the west side
- 8 large and 5 small silos (one shared mesh per size)
- 35 transfer houses on the conveyor bridges
- 4 service halls, the cooling deck with three fans
- Lane pylons and kerbs, 18 edge fins, the west corner of the retaining wall
- Light masts and freight cases on the open apron

Not reworked yet: twin separator towers, receiving hall next to the silos, unloading sheds at the lanes, filter hall, buildings to the west, apron paving. Materials are assigned by name from the old factory but have not been looked at. Next step after the rating.

## Scripts
1. `extract.py`: site copy out of the city, gives `Factory_site_base.blend`
2. `movers.py`: where trucks, crane, harvesters and carrier drive, gives `movers.npz`
3. `build.py` with `kit.py`: takes out the plain parts (`removed_v01.json`) and builds the new ones
4. `checks.py`: loose parts, contact with kept parts, vehicles, distance to the ship
5. `view.py`: stills, `clay` or `color`

## Checked (`checks_v01.log`)
- No loose parts in any new module
- No contact with the sampled positions of trucks, crane, harvesters or carrier (every 20 frames from 560 to 1080, every 120 frames otherwise)
- Closest new part to the ship camera: 118.9 m, frame 776
- 482,012 triangles shown, 322,292 stored

Not checked: clearance of the escort ships, flicker in motion, render time inside the full city.

`draft_a` to `draft_c` and their pictures are earlier tries, kept for the evolution video. In them the tower stood 38 m too far west.
