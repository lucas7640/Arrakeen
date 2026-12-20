# Arrakeen 1.1.1 | Royal Port

This source and preview release excludes all new Blender checkpoints. Checkpoints.csv is an inventory of the original project. The build and verification steps below require separately supplied scenes. Open FlightPreview/Mesas/Arrakis_1_1_1_Royal_Port.blend with Blender 5.3.1. Open CheckpointReview/Royal111.html locally for the 13-slide review. Keep its relative folder structure. Ratings stay local. Future revisions should increment the patch for fixes or minor version for new layouts. Do not overwrite old checkpoints.

## What is here

- Checkpoints.csv maps the original relative paths, byte counts, file versions, timeline, scale, observed library names, status and SHA-256 aliases. Duplicate scene backups are represented once. The first location tested for an older duplicate can have broken relative paths. Rejected files are recorded only.
- Scripts.csv indexes Python files with imports, literal references, syntax status and duplicates. References include outputs and some optional files. Dynamic dependencies may not appear. Payload.csv identifies files added by the proposal apart from the release indexes and this note. It includes exact sizes and SHA-256 hashes.
- The matched DunePass content is already on main. The separate Dot review package contains upstream drafts. These project scripts implement adaptations. FlightPreview/integration.py, airframe.py and r2.py cover the desert, cockpit and airframe. In FlightPreview/Mesas, terrain.py and sky.py cover world scale and lighting, sacred.py and procession.py cover the precinct, population.py and congregation_v2.py cover figures, bz_map.py and bz_build.py cover the market district, split.py and meridian.py cover the port, wind_build.py covers barjeels and wdfix.py and ridge.py cover the western range.
- Historical files are retained for provenance. Names with numeric suffixes, repeated checks and altered scene guards often reflect different inputs. Some historical scripts write files or expect specific filenames. Do not run them as a batch. Only the home path in the staged integration.py was parameterized. Earlier DunePass files remain unchanged on main.

## Current build and verification

Use a clean disposable working copy of FlightPreview/Mesas. Blender supplies bpy, bmesh, mathutils and NumPy. The project uses Blender's Geometry Nodes Essentials library. Relink it from the installed Blender distribution if the path differs. Older scenes may reference Essentials grease pencil brushes. No bundled third-party art is required for the current scene. Blender 5.3.1 was used, while 5.3.31 in the index denotes Blender's internal file version tuple.

The production input for royal_v111.py is a byte-identical copy of Arrakis_West_Ridge.blend. Its SHA-256 starts with e76c5e10. Supply base.py, bz_map.py and Inland/layout.json beside it in the staged structure. Start Blender in background with auto-execution disabled and use --python-exit-code 1 -P royal_v111.py. The builder refuses an existing output. Leave the output out of the disposable build directory before starting. Use the saved checkpoint directly to avoid rebuilding. Archive-only workflows may require restoring checkpoint aliases listed in Checkpoints.csv. This is a checkpoint-based project, not a single rebuild from factory defaults.

In fresh background sessions run check111.py, flight111.py and berth111.py on the new file. Keep formation.csv, six.json, Meridian/layout.json, Ridge/formation.csv and the Royal111 directory available. views111.py also reads Sunward/plan2.json and requests Cycles OptiX. Adapt the device settings for non-NVIDIA systems. It produces stills and changes only the temporary camera in memory. thumb111.py produces local thumbnails. The optional offline controls test needs Node, Playwright and Chrome on Windows.

## Review status

North is +Y. One unit equals 1.5 m. Collections 200–205 contain the perimeter and routes, 210–212 the palace court, 181 the regular terminal, 51 the freight pads, 95 the moving transport and 99 the contact lights. The central castle, north and west mountains, eastern ridge and southern gate follow the sketch. In 1.1.1 the terminal, two large berths, ships and lights share the southeast site. The 1.1 intermediate left four lights behind. Compass retains the earlier cockpit touchdown shot. The palace deck has one static personal aircraft and four static Fedaykin aircraft with fixed landing supports. No launch animation or interior access test. The assumed squadron size is editable. The 100 m outlook remains provisional.

All 7200 frames at 24 fps were checked. Recorded formation matches Compass. Swept static allowance 35.38 m, separate apartment height allowance 19.82 m, transport allowance 4919.83 m. Frame 6792 verified on all four feet. The original camera no longer sees that touchdown close up. Royal111/Landing.png uses an inspection camera. Street checks sampled route centerlines and headroom. Perimeter checks sampled 36000 rays at each of 3, 40 and 90 m and found only the southern opening. These are geometric checks, not an exhaustive simulation. City fringe, the former port neighborhood and pedestrian transitions are still basic. No five-minute movie is included.

## Transfer scope

Payload.csv lists the included files apart from the release indexes and this note. Preview PNGs retain the original image data with Blender metadata removed. The historical city.py script checks for an external artwork file that is excluded from this release. Review controls start empty and store feedback locally.
