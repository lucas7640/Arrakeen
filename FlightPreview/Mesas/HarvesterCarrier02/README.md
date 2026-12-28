# Spice harvester v07 and grav lifter carrier v08

Approved by Lucas on 2026-12-28. Not in the city file yet. The .blend files stay on Lucas's PC.

- **Harvester:** armoured shell over six track units, twelve plain rectangular sifters (3 by 4) under the chassis, nothing on the front, gold windows.
- **Carrier:** two long grav lifters, two deep beams and a cabin on the front beam, empty where the load goes. Gold reflective windows with the cockpit and crew behind them. No turbines.

## Build
1. `blender -b --factory-startup --python-exit-code 1 --python build_v11.py -- PAIR.blend` builds and checks the pair from `hkit.py`, `harvester_v07.py`, `sifter_v05.py` and `carrier_v08.py`.
2. `blender -b --factory-startup PAIR.blend --python-exit-code 1 --python materials.py -- COLOR.blend` adds the materials.

`look.py` with `studio.py` takes stills, `phasing.py` looks for parts that cut through each other, and `in_factory.py` tests the pair in the spice factory (needs `movers.npz` from `SpiceFactory01/movers.py`). `build_v07.py` to `build_v10.py` are earlier steps.

## Checks recorded locally
No loose parts. No contact docked or lowered. All 8 cables reach. No contact in the factory at frames 640, 660, 680, 700, 740 and 780. Closest to the ship camera: 146.8 m at frame 782. Triangles: carrier 26,732, harvester 60,224.

Not checked: render time in the full city, flicker of thin parts in motion, moving parts, escort ship clearance.