# 1.6.11f | Continuity and render savings

Final file: `Arrakis_1_6_11f2_Continuity.blend`, built on 1.6.11e2. The file without a number is an earlier draft of the same fix.

Two changes, nothing else:
1. More space between the carriers in the North Fort columns (60 and 64 m instead of 56 m). In corners two of them closed up to touching, far out of view.
2. The hair of ceremony Alia (`Vesper | hair`) is switched off by keyframes while it is under one pixel wide or outside the frame. It is on at frames 4063 to 4102, 4207 to 4420, 5787 to 5812 and 5843 to 5868. To undo, delete the action `Continuity 1.6.11f | hair off while out of sight`.

Why: that hair was regroomed for every frame of the film. Full-quality frame 2701 took 237 s before and 56 s after. Scene update per frame fell from about 1.0 s to under 0.1 s.

Checks
- `state.py`, `trace.py`: only the items above differ from 1.6.11e2. Camera and all other motion identical.
- `flow.py`, `flow_report.py`: position of 2,136 moving parts at all 6,672 frames. No jumps, smallest gap between vehicles 2.4 m, nobody overlaps.
- `subpixel.py`, `rtime.py`: picture with the hair off against on. The difference is below normal render noise.
- No light is keyed anywhere in the film, so nothing added can cause a sudden light change.

Not done: the handoff also asks for a look at shadows, repeated materials, blue cast, canopy reflections, the lower-left cockpit glare, hand contact, the tower ledge, the landing and the final clasp. Those need a visual review.

Stills: `still_756.png`, `still_2700_full_quality.png`, and `still_1660.png` in `Port1611e`.