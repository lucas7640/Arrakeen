from math import cos, sin, radians, hypot
from random import Random

def grow_streets(roots, civic_xy, radius_m, try_add, seed=43):
    # roots: (x, y, outward_heading_radians), each on an existing road.
    # try_add(a, b, width, tier): reject road sweeps into keep-outs,
    # unplanned intersections, or bad terrain. Return True if accepted.
    widths = (18, 10, 4)  # road reserve in meters, including edges
    rng = Random(seed)

    def split(a, heading, length, tier):
        for side in (-1, 1):
            turn = heading + side*radians(rng.uniform(18, 40))
            step = length*rng.uniform(.82, 1.14)
            b = (a[0]+step*cos(turn), a[1]+step*sin(turn))
            if hypot(b[0]-civic_xy[0], b[1]-civic_xy[1]) > radius_m:
                continue
            if try_add(a, b, widths[tier], tier) and tier+1 < len(widths):
                split(b, turn, length*.58, tier+1)

    for x, y, heading in roots:
        split((x, y), heading, radius_m*.22, 0)
