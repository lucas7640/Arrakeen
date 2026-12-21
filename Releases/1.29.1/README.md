# Crossroads 1.29.1

[View the road plan](../../FlightPreview/Mesas/Roads129/AfterMap.png) · [Basin](../../FlightPreview/Mesas/Roads129/BuiltBasin.png) · [West ramp](../../FlightPreview/Mesas/Roads129/BuiltRamp.png) · [Market](../../FlightPreview/Mesas/Roads129/BuiltStalls.png)

![Crossroads basin](../../FlightPreview/Mesas/Roads129/BuiltBasin.png)

Crossroads connects 405 destinations across the city. West Market adds 709 barrows and 693 stall wagons. The industrial drive reaches the west-facing carrier ramp. North Gate remains closed by design.

## Edit and rebuild roads

Work in a disposable copy of [FlightPreview/Mesas](../../FlightPreview/Mesas). All paths below are relative to that directory. The graph check works without a scene. Blender builds need separately supplied checkpoints.

1. Use Blender 5.3.1 with NumPy and Shapely 2.1.2 available to its Python interpreter. The scripts also search `Roads129/deps`. The PowerShell wrapper assumes the default Windows installation path. Dependencies are not bundled.
2. Edit `Roads129/network.json` for paths and `Roads129/profiles.json` for width, edge and materials. Main roads are 28 m wide, industrial roads 25 m and trails 8.5 m. Split paths at crossings using identical endpoint coordinates. Register terminals in `sites.json` and the network destinations. The numeric plot boundaries in `plots.npy` clip roads around buildings.
3. Run `./Rebuild-Roads129.ps1 -CheckOnly` to validate connectivity. Run `test129.py` with Blender's Python to exercise rejection of isolated, dangling and duplicate segments.
4. For the full build, supply `Arrakis_1_28_1_West_Market.blend` for installation and `Arrakis_1_28_0_Solstice.blend` for comparison. Verify the [checkpoint hashes](Checkpoints.csv). Run `./Rebuild-Roads129.ps1` to generate the surface cache, save a new timestamped scene and check it. Review its checks JSON and clearance output. Never run historical builders in bulk.

## Validation

The [saved checkpoint report](../../FlightPreview/Mesas/Roads129/checkpoint.json) records 9,642 segments, 6,550 nodes, one connected component and 594,379 surface triangles. The road classes have zero measured overlap area. The saved scene and a fresh rebuild both passed 188,998 surface samples, excluding terminal points. Clearance sampling found the closed North Gate. These checks do not simulate vehicle turns or every possible collision.

The camera and action signature match Solstice. This shot has 38 timeline markers and 5,760 frames at 24 fps, or four minutes. The release includes stills only.

## Earlier milestones

The selected source history covers Homecoming, Crown and Harbour, the palace and observatory, East Quarter, Five Districts, Bastion, Cinder, Transit, High Harbour and Solstice. Scripts retain their checkpoint-specific names and input checks. Some require local scenes, including the original Atlas scene, or separate Blender libraries such as the market and transport models. The checkpoint inventory lists local scene hashes for identification. No Blender scenes, third-party libraries, private review files or build caches are included.
