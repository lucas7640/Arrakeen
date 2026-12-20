from math import atan2, cos, sin, exp, sqrt, hypot, tau, radians
from random import Random

MILE = 1609.344
CITY_R, MAP_R = 5*MILE, 15*MILE
POPULATION = 1_000_000
# Azimuth from +X toward +Y. Rotate all three together to suit the shot.
SKY = {"Sun": (0, 3), "MoonA": (153, 60), "MoonB": (201, 60)}

def sky_direction(az, el):
    a, e = radians(az), radians(el)
    return cos(e)*cos(a), cos(e)*sin(a), sin(e)

def district_graph(hubs, edge_ok):
    """hubs: named palace, port gate and district XY points in meters.
    edge_ok(a,b): validate the whole proposed route or reject it.
    """
    parent = list(range(len(hubs)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    edges = []
    for i, a in enumerate(hubs):
        for j in range(i):
            b = hubs[j]
            d = hypot(a[0]-b[0], a[1]-b[1])
            if 0 < d <= 2400 and edge_ok(a,b):
                edges.append((d,j,i))
    trunks, loops = [], []
    for d, i, j in sorted(edges):
        a, b = root(i), root(j)
        if a != b:
            parent[b] = a
            trunks.append((i,j))
        elif d <= 1200:
            loops.append((i,j))
    if len({root(i) for i in range(len(hubs))}) != 1:
        raise ValueError("Disconnected districts. Add surveyed corridor hubs.")
    # Priority: the shortest approved alternate connections, not every edge.
    return trunks, loops[:max(1, len(hubs)//4)]

def dune_field(wall_r, blocked, target=850, seed=43):
    """wall_r(theta): measured exterior toe radius from the agreed datum.
    blocked(x,y,footprint_r): conservative keep-out test for the whole disk.
    Output rows: x, y, height, footprint_radius in meters.
    """
    rng = Random(seed)
    out = []
    for _ in range(65_000):
        if len(out) == target:
            return out
        t = rng.uniform(-tau/2, tau/2)
        r = MAP_R*sqrt(rng.random())   # Uniform area proposals, not uniform r.
        foot = rng.uniform(70, 275)
        d = r-wall_r(t)
        if d < foot or r+foot > MAP_R:
            continue
        peak = exp(-0.5*((d-2300)/2900)**2)
        pockets = .70+.20*cos(3*t+.8)+.10*cos(7*t-1.4)
        if rng.random() > (.035+.78*peak)*pockets:
            continue
        x, y = r*cos(t), r*sin(t)
        if blocked(x,y,foot):
            continue
        if any(hypot(x-a,y-b) < foot+f for a,b,_,f in out):
            continue
        relief = (0.62+0.38*peak)*rng.uniform(.09,.24)*foot
        out.append((x,y,relief,foot))
    raise ValueError(f"Only {len(out)} dunes fit. Review masks or target count.")
