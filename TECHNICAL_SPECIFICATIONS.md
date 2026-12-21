# Technical specifications

Values come from Codex's handoff notes and check logs in the local project folder. They are recorded measurements and design choices, not independently re-verified here.

## Software

- Blender 5.3.1. Geometry Nodes Essentials must be available.
- Builders are Python scripts run in a fresh background process, for example:
  `blender --background --factory-startup --disable-autoexec <input>.blend --python-exit-code 1 -P <builder>.py`
- Most recent builders load the shared `base.py` beside them and refuse to overwrite an existing output file.

## Scene

| Item | Value |
|---|---|
| Scale | 1.5 m per Blender unit |
| Orientation | North is +Y |
| Frame rate | 24 fps |
| Flight length | Frames 1 to 7,200 (5 minutes, about 31.85 km) |
| World dome radius | 24,140.16 m (15 miles), transparent, not a travel boundary |
| City survey radius | 8,046.72 m (5 miles) |
| Ornithopter hull | 10.274 m (33.7 ft) |
| Aircraft clearance envelope used in checks | 6.5 BU plus a per-frame step allowance |
| Closest Shield Wall pass | 44.81 m center distance at frame 3939, 29.62 m after allowances |
| Alia's tower | 600 m above city datum, including cap |
| Paul's palace (1.9.0) | 982.62 m wide, 1,238.59 m deep to rear wall, 1,335.09 m with balcony; keep 265.43 m, rooftop towers 290.58 m |
| Palace doors | 23.97 m wide together, 47.93 m tall |
| Royal lower landing disks | 23.35 m elevation |
| Irulan's upper deck | 197 m above city datum |
| Large transport (Port Touchdown) | 500 m long, provisional |

## Useful frames

2054 companions, 4210 the Keep, 6028 market district, 6777 port. Reception hall doors: closed through 4070, open by 4310, closing after 5370, shut by 5700.

## Collection numbering

Scene collections are numbered (for example `80 | Living city`, `81` to `86` city layers, `90` starter kit, `220` onward for the Spice Gate expansion, `330` onward for the palace quarter). Each version's README in its still folder lists the collections it added.

## Storage

Each checkpoint is about 100 to 120 MB. The local folder is about 13 GB. Binaries, footage and third-party reference art stay off GitHub; the repository records names and SHA-256 hashes in checkpoint inventories (see `Releases/*/Checkpoints.csv`).
