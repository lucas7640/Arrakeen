# Results: focus optimisation, 22 December 2026

Old: `Finish1612\Arrakis_1_6_12b_Finish.blend` with its own settings (128 samples). New: `Arrakis_1_6_13_Focus.blend` with FINAL (64 samples, 128 in frames 5650 to 6140). Blender 5.3.1, Cycles OptiX, RTX 4070 12 GB, 1920 x 1080, 24 fps, 6,672 frames. No other Blender was running, except during the first old run of the Hayt frame, which was therefore repeated.

| Test frame | Old | New | Less time |
|---|---|---|---|
| 5713 cockpit, landing | 45.5 s | 37.2 s (21.6 s with 64 samples) | 18% |
| 3205 widest city view | 80.5 s | 24.1 s | 70% |
| 3973 busiest streets, fastest motion | 55.1 s | 21.7 s | 61% |
| 4309 zoom to Alia, view cleared in both | 233.2 s | 25.1 s | 89% |
| 6640 Hayt, closest person | 1,030.9 s | 22.9 s | 98% |

Scene update before each frame: about 2.4 s old, 0.25 s new.
Memory over the five frames: graphics card peak 9,230 MiB old, 7,510 new (the desktop itself used 1,568 and 1,063 of that). Main memory 18,991 MiB old, 19,147 new, so no gain there.

## Whole flight, estimated
| | Per frame, usual | Whole flight |
|---|---|---|
| Old | 73 s; about 220 s with ceremony Alia's hair (about 300 frames); about 1,030 s with Hayt (333 frames) | about 235 hours |
| FINAL | 23 s, 28 to 37 s in 5650 to 6140 | about 44 hours |
| REVIEW | 14.6 s | about 28 hours |
| PREVIEW | 6.7 s | about 13 hours |

New figures: 14 frames spread evenly over the flight per preset. Old: 13 frames, plus the hair frames; the Hayt part rests on one frame. In the refinery part (677 to 796) FINAL took 29.4 s per frame over 120 frames in a row, so allow a few hours more.

## Checked for popping and flicker
- 677 to 796, FINAL: 120 frames in a row, none found.
- 6600 to 6623, Hayt, FINAL: 24 frames in a row, none found.
- 5800 to 5802, landing light on the floor: failed with 64 samples (dim and flickering), brightness like the old picture with 128. Hence the entry `special` in the config.
- Grain measured every 48 frames along the whole flight: only 5650 to 6140 stands out.
- Not checked in motion: the rest of the flight. The motion check compares only blocks it can follow, about a fifth of the picture.

## What the numbers did not support
- Fewer triangles for small objects: no measurable gain, some palms lost leaves. Off.
- Compositor on the graphics card, coarser dust, fewer light bounces: no gain.
- No objects were removed, and no texture or dune was changed.
- The noise threshold was not tuned separately. With 64 samples nearly every pixel uses them all.

## What limits it now
About 6 s of every frame is work that does not depend on samples. The rest is mostly samples.

## Limits
Palace materials, new palace walls and pyramid, ornithopter 3.1 and the latest cast fixes were not in this city file. Run the script again and measure again when they arrive.