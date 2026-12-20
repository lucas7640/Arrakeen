# High Watch 1.4.1

Open [High Watch](../../CheckpointReview/HighWatch.html) from a local checkout to view the seven latest renders. The review pages load relative image paths and keep ratings in browser storage.

| Version | Review | Changes |
| --- | --- | --- |
| 1.2.1 | [Spice Gate](../../CheckpointReview/SpiceGate.html) | North gate, collector road, spice district and expanded citadel. The [short clip](../../FlightPreview/Mesas/Spice121/Collector6x.mp4) shows the inbound collector at six times normal speed. |
| 1.3 | [Arcade](../../CheckpointReview/Arcade13.html) | Shaded apartments along the south approach, rooftop ventilation, wall outposts and palace guards. |
| 1.4.1 | [High Watch](../../CheckpointReview/HighWatch.html) | Curtain bastions, revised palace guard, west lookout, north watch and orbital observatory. |

## Blender checkpoints

The four scenes listed in [Checkpoints.csv](Checkpoints.csv) are separate local files. The source and previews here do not include the Royal Port starting scene or the three new checkpoints. Use the SHA-256 values to verify any separately supplied copies.

Use a disposable copy of `FlightPreview/Mesas` with Blender 5.3.1 and Geometry Nodes Essentials. Run each builder with the preceding scene loaded and its destination absent. Keep the repository's relative paths intact. Preview scripts use Cycles OptiX.

| Input | Builder | Output | Checks on the output |
| --- | --- | --- | --- |
| Royal Port 1.1.1 | `spice121.py` | Spice Gate 1.2.1 | `sp121check.py`, `sp121fly.py` |
| Spice Gate 1.2.1 | `arc13.py` | Arcade 1.3 | `arccheck.py`, `arcflight.py` |
| Arcade 1.3 | `watch141.py` | High Watch 1.4.1 | `watchtest.py` |

The first two builders check the input file hash prefix. Use the original verified checkpoint if a newly saved copy has a different hash. The High Watch builder checks the Arcade filename. The embedded scene note uses the shorter 1.4 label. Collections 250–254 contain the High Watch additions.

The High Watch test compares five camera and formation samples with the Arcade track and reports bounding-box distances. It does not simulate every possible collision. Flight checks can rewrite formation CSV files, so use a working copy.

[Payload.csv](Payload.csv) records the files added outside this release directory. Render metadata was removed while preserving the PNG image data.
