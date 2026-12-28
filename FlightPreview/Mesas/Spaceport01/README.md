# Spaceport v02, shapes and materials (2026-12-27, evening)

Waits for Lucas's rating. Newest file: `Spaceport_v02.blend` = v01 plus the parts below. The city file was only read. The .blend files stay on Lucas's PC. Pictures: `review_v02\`.

- 6 customs depots, same plots: three gates under one canopy, inspection islands with booths, offices in the corners, roof hoods. The islands and paved strip reach 23 m further out than the old awnings
- 3 barracks, same plots, still carmine, now rendered plaster with a stone base, porch and vaulted roof. Flags and the blue Fedaykin court are unchanged and still plain
- Paving: stone slabs in the shader on seven ground surfaces, one convoy yard on each side with the lane the west convoys already follow, low edge kerb with openings at the entry road. The east yard mirrors the west one; traffic there was not looked up
- Materials are copies named `Port | ...`; the originals are unchanged. They read the city position group, so they should stay put when the city slides (not tested in motion)
- `Port | worn ...`: container and crate colors with sun and sand wear. `Port | lit window`: some lit windows
- 206 new objects in `Spaceport | new parts` (collection renamed from v01), 655,600 triangles shown, 113,736 stored

Scripts: `build_v02.py` (runs on the v01 file), `try.ps1 NAME CLAYVIEWS COLORVIEWS` (build, stills and both checks at once), `mats.py`.
Checked (`checks_v02_parts.log`, `checks_v02_traffic.log`): no loose parts, everything stands on something, no contact in 56 sampled traffic frames (the listed stack cranes are the same whole-crane box as in v01), closest new part to the ship camera 455 m.
Not checked: flicker of the slab joints in motion, traffic between sampled frames, render time in the full city.
`v02_a` to `v02_c` are tries, kept for the evolution video.

---
# Spaceport v01, clay stage (2026-12-27)

Lucas wrote "amazing" on 2026-12-28 after the v01 pictures. The city file was only read, never saved. The .blend files stay on Lucas's PC.

v01 file: `Spaceport_v01_clay.blend`. Made from a copy of the port in `Clasp1616\Arrakis_1_6_16b_Clasp.blend` (frame 1650). It holds the kept old port, the ridge, the crossroads houses, the big carrier, the real flight camera for frames 1500 to 1900, and the new parts in the collection `Spaceport v01 | new parts`. City 1.92 in `Trailer\` was not compared.

## New in v01
- 5 freight halls on the city road. Hall 1 moved 30 m south to city metres (3975, -4020): the old one stood 29 m deep on the entry road
- 3 control towers, same spots and height. The old blue beacons are kept
- 4 reception halls beside the entry road. The old arcade with doors and awnings is kept
- 6 passenger pads: raised edge, blast screens, two waiting shelters, two power and water posts each
- 2 raised Guild docks: raised edge, blast screens, four freight lift heads each
- 2 freight canopies, 160 container stacks in the old positions, 12 light masts

Not changed: ships, signal house and ring, gate buildings, pad and dock undersides, dock head buildings, customs depots, guest houses, barracks, lower Guild berth, painted markings, all traffic.
Next after the rating: customs depots, barracks and paving, then materials, then the city (needs Lucas's go). Materials are assigned by name but have not been looked at. The painted ring on the pads runs under the shelters.

## Scripts
1. `extract.py`: site copy out of the city, gives `Port_site_base.blend`
2. `movers.py -- PART PARTS`: where everything moving is, gives `movers_0.npz` and `movers_1.npz`. One city copy needs about 6 GB of memory
3. `build.py` with `kit.py`: takes out the plain parts (`Spaceport_v01_clay_removed.json`) and builds the new ones
4. `checks.py -- parts` and `checks.py -- traffic`
5. `view.py`: stills, `clay` or `color`

## Checked (`checks_v01_parts.log`, `checks_v01_traffic.log`)
- No loose parts, every new object stands on something
- 56 sampled frames of traffic, stack cranes, loading arms, freighter landing and escorts: no contact. The log lists the stack cranes because their box spans the whole crane. No new container stack is bigger than the old block it replaces
- Closest new part to the ship camera: 455 m, frame 1760
- 540,720 triangles shown, 88,536 stored

Not checked: traffic between the sampled frames, flicker in motion, render time inside the full city.

`draft_a` to `draft_d` are earlier tries, kept for the evolution video. `build_draft_c.py` and `build_draft_d.py` are the scripts of the last two.
