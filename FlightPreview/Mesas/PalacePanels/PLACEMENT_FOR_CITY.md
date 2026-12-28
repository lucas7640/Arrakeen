# Wind blade walls v02: how to put them into the city (2026-12-22)

Lucas picked design B on 2026-12-22. The city file was not changed.

- Drop-in file: `Palace_walls_wind_blades_v02.blend` (0.3 MB). Append the collection `Palace walls | wind blades` and the empty `Palace walls | frame`. 190 objects, 6,980 points stored once, 107,400 faces on screen, all repeats are linked copies.
- Script for the old parts: `full.py`, function `strip_old(scene, frame matrix)`.

## Steps
1. Put the approved stone set in first (`PalaceStone\README.md`). The walls use its three materials and its anchor `Palace stone | anchor`. If Blender makes copies ending in .001, point the walls to the set already in the file and drop the copies.
2. Set the world matrix of `Palace walls | frame` equal to `Palace landing decks | frame`, then parent it to `1.6.12 | World slide` keeping its place.
3. Run `strip_old(scene, D.objects["Palace landing decks | frame"].matrix_world.copy())`. It returns (old objects, trimmed copies). It does not hide anything. Hide the old ones that were visible (render and viewport).
4. The old `Royal ... flight balcony` objects (green and gold inlay, not the `1.6.11g trimmed` ones) are already hidden in the city. Delete the trimmed copies made from them, or they show up twice.
5. The trimmed copies keep the parent, modifiers and place of their originals. Check for on/off keys set later on the originals.

## Dry run on `Arrakis_1_6_12b_Finish.blend` (`check_city.py`, nothing saved)
Finds the same parts as the test stage: 74 green pieces and 72 gold strips on the rear wall, 46 green side buttresses, 6 wall sheets. 4 flat green roof faces become plascrete.

## Kept on purpose
The window gallery on the side walls (z 44 to 56 m). Side blades and buttresses end under it at 43.95 m.

## Not done
- Still plain House Green, also after the part below: the four low roofs around the pyramid, the big roof behind it, the domes, the building on the pyramid's top, green door leaves, gate approach. Lucas has not decided on them.
- The front of the palace has its own colonnade and was not changed.
- Not checked: flicker in motion, render time in the full city. Nothing stands in the way within 9.8 m behind the bays (rays, test stage only).

Pictures: `python` not needed, use `shoot_full.py` on the stage from `stage.py`. Views: all, corner, left, close, side, joint, front, mid, wide.

# Optional second part: pyramid windows, towers and red falcons v10 (2026-12-23)

Replaces the green strips on the pyramid and roof towers. Approved by Lucas on 2026-12-23. Use only v10, not v01 to v09. The walls work without it.

- Drop-in file: `Palace_top_ribs_v10.blend` (0.7 MB). Append the collection `Palace top | ribs and tower blades` and the empty `Palace top | frame`. 49 objects, about 22,700 points stored once, 118,500 faces on screen. The outline is `crest()` in `falcon.py`.
- Script for the old parts: `top.py`, function `strip_top(scene, frame matrix, M)`, with M = the materials from `panels.materials(...)`.

Steps, after the walls and after hiding their old parts:
1. Place `Palace top | frame` the same way as the walls' frame.
2. Run `strip_top`. It skips hidden objects and hides nothing itself. Hide every object in its first list (render and viewport). The second list holds the trimmed copies.
3. It takes away the three `Imperial silk | 03/04/05` objects and 96 tower strips. Thin green trim on the pyramid, towers and roof houses becomes plascrete, tower caps become worn green granite.

Dry run on the city file: same counts as on the test stage (72 + 24 tower strips, 3 silk objects). Not checked: flicker in motion, render time in the full city.

Pictures: key `T` in `shoot_full.py`, views pyr, pyrclose, pyrside, tower.
Rear face, measured with `measure_face.py`: the flat stone ends at about x 129 at z 170, 123 at z 183 and 94 at z 254. Keep parts at x 95 to 122 below z 183.
