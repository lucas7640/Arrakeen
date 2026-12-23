# 1.6.12, cinematic finishing

File: `Arrakis_1_6_12b_Finish.blend`, rebuilt from 1.6.11f2 with the 1.6.11g steps plus `finish.py`. Earlier checkpoints are unchanged.

- Glare: `Panel amber return` and `Instrument spill` no longer mirror in the canopy glass (they still light the panel).
- Blue cast: roof, header, starboard and instrument wash lights are neutral or warm and mostly dimmer.
- Landing: a landing light under each nose, frames 5564 to 5850. Cabin: one soft light under the ceiling strips, 5850 to 6080.
- Clasp: Hayt's fingers wrap over Paul's sleeve, which gives way under the grip (shape key `Hayt grips`). The fill lamp no longer mirrors on skin.
- Close-up precision: `1.6.12 | World slide` is the parent of everything and moves in 37 steps, always between frames, so the camera stays within about 900 m of the scene centre. Rounding errors far from the centre caused the white specks and rough cloth. Mute its animation to undo. New root objects must be parented to it (not ones with a Child Of constraint). Materials patterned by world position read the group `1.6.12 | World position before the slide`.

Lights back to 1.6.11g: run the text `1.6.12 | How to switch back`, then `finish(False)`. That text does not undo the slide or the new grip.

Checks: camera minus slide equals 1.6.11f2 at 1,668 frames (largest difference 1.5 mm, the rounding of the old position); 266,995 drawn items keep their relative places at 8 frames, including both sides of two steps; frame 2701 59.3 s (1.6.11g 58.4 s, 1.6.11f2 55.9 s). The landing light's beam was reshaped after these checks.

Rebuild: Models1611g build1.py on f2, build2.py with environment THUMB=along, build3.py, then finish.py (each `-- OUT.blend`).