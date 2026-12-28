# Twelve plain rectangular sifters under the chassis, three wide and four long, and nothing else down there.
# One shared mesh, its own middle at x 0, y 0. Loaded by harvester_v05.py.
SX, SY, STEP_X, STEP_Y, LOW, TOP = 14.1, 5.1, 14.75, 5.6, 2.5, 5.7       # size, spacing, lower edge, upper edge (inside the belly plate)
sv = B("Sifter", "steel", "dark")
for s in (-1, 1):                                                 # box frame
    box(sv, (0, s * (SY / 2 - .16), (LOW + TOP) / 2), SX / 2, .16, (TOP - LOW) / 2)
    box(sv, (s * (SX / 2 - .16), 0, (LOW + TOP) / 2), .16, SY / 2 - .3, (TOP - LOW) / 2)
NX, NY = 30, 11                                                   # the mesh, a little above the lower edge
for k in range(1, NX): box(sv, (-SX / 2 + SX * k / NX, 0, LOW + .30), .055, SY / 2 - .2, .06)
for k in range(1, NY): box(sv, (0, -SY / 2 + SY * k / NY, LOW + .36), SX / 2 - .2, .055, .06)
SIEVE_AT = [(-1.0 + (i - 1.5) * STEP_X, (j - 1) * STEP_Y, 0) for i in range(4) for j in range(3)]
