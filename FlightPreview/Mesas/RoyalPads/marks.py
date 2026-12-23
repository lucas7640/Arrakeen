# Paints the wear map of a deck: red = soot, green = scuffs, blue = sand, alpha = damp stains. Real positions of feet, engines, drains and walls.
import bpy
import numpy as np
from math import pi, radians, sin, cos
sst = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def field(rg, X, Y, sx, sy, ang=0., q=None):
    """smooth random field with features of sx by sy metres, about 0 to 1. Coarse ones are worked out on fewer points and enlarged"""
    q = (4 if min(sx, sy) >= .5 else 2) if q is None else q
    if q > 1:
        a = field(rg, X[::q, ::q], Y[::q, ::q], sx, sy, ang, 1); ny, nx = X.shape; i = np.arange(ny) / q; j = np.arange(nx) / q; i0 = np.minimum(i.astype(int), a.shape[0] - 1); j0 = np.minimum(j.astype(int), a.shape[1] - 1); i1 = np.minimum(i0 + 1, a.shape[0] - 1); j1 = np.minimum(j0 + 1, a.shape[1] - 1); fi = (i - i0).astype("f")[:, None]; fj = (j - j0).astype("f")[None]; r0 = a[i0]; r1 = a[i1]; b = r0 + (r1 - r0) * fi; return b[:, j0] + (b[:, j1] - b[:, j0]) * fj
    c, s = cos(ang), sin(ang); u = (X * c + Y * s) / sx; v = (-X * s + Y * c) / sy; out = np.zeros_like(X); am = 0
    for k in range(4):
        a = u * 2 ** k; b = v * 2 ** k; i, j = np.floor(a).astype(int), np.floor(b).astype(int); fa, fb = a - i, b - j; fa = fa * fa * (3 - 2 * fa); fb = fb * fb * (3 - 2 * fb); T = rg.random((257, 257)).astype("f"); g = lambda p, q: T[(p % 257), (q % 257)]
        out += ((g(i, j) * (1 - fa) + g(i + 1, j) * fa) * (1 - fb) + (g(i, j + 1) * (1 - fa) + g(i + 1, j + 1) * fa) * fb) * .55 ** k; am += .55 ** k
    return (out / am).astype("f")
def paint(which):
    """painted once, then kept as two pictures beside the scripts (delete them to paint anew): soot, scuffs, sand in one, damp in the other"""
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wear"); F = [os.path.join(here, f"{k}_{which}.png") for k in ("wear", "damp")]
    if not all(os.path.exists(f) for f in F):
        img = _paint(which); nx, ny = img.size; px = np.empty(nx * ny * 4, "f"); img.pixels.foreach_get(px); split(px.reshape(ny, nx, 4), F); bpy.data.images.remove(img)
    out = []
    for f, n in zip(F, ("wear", "damp")): i = bpy.data.images.load(f); i.name = f"Pads | {n} map {which}"; i.colorspace_settings.name = "Non-Color"; i.pack(); out.append(i)
    return tuple(out)
def split(px, F):
    import os
    os.makedirs(os.path.dirname(F[0]), exist_ok=True)
    for f, a in zip(F, (px[..., :3], np.repeat(px[::2, ::2, 3:], 3, 2))):
        a = np.concatenate([a, np.ones_like(a[..., :1])], -1).astype("f"); i = bpy.data.images.new("t", a.shape[1], a.shape[0], alpha=False); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(a.ravel()); i.update(); i.filepath_raw = f; i.file_format = "PNG"; i.save(); bpy.data.images.remove(i)
def _paint(which):
    rg = np.random.default_rng(5 if which == "lower" else 8)
    if which == "lower": x0, y0, w, h = -92., -7., 184., 104.; pads = ((-24., 56., 51.), (24., 56., 51.)); R = 20.9
    else: x0, y0, w, h = -94., -223., 188., 84.; pads = tuple((x, -166., -169.) for x in (-55., 0., 55.)); R = 18.7
    nx = 4096; ny = int(nx * h / w); X, Y = np.meshgrid(np.linspace(x0, x0 + w, nx, dtype="f"), np.linspace(y0, y0 + h, ny, dtype="f"))
    n1 = field(rg, X, Y, 9., 9.); n2 = field(rg, X, Y, 1.6, 1.6); n3 = field(rg, X, Y, .35, .35); wind = field(rg, X, Y, 14., 1.6, radians(24)); wind2 = field(rg, X, Y, 4.5, .55, radians(24))
    soot = np.zeros_like(X); scuff = np.zeros_like(X); near = np.full_like(X, 99.)
    for cx, cy, oy in pads:
        r = np.hypot(X - cx, Y - cy); near = np.minimum(near, r)
        for k in range(6):
            dx, dy = rg.normal(0, .75, 2); yaw = rg.normal(0, .09); s = .9 if k == 0 else rg.uniform(.25, .7)
            if k == 0: dx = dy = yaw = 0.
            c, q = cos(yaw), sin(yaw); U = (X - cx - dx) * c + (Y - oy - dy) * q; V = -(X - cx - dx) * q + (Y - oy - dy) * c
            for sg in (-1, 1):
                # engines blow down and back
                e = np.exp(-((U - sg * 1.25) / (.55 + .10 * np.clip(V - 6, 0, 20))) ** 2) * sst(V, 4.2, 7.2) * (1 - sst(V, 9., 17.)); soot = np.maximum(soot, e * s * (.45 + .75 * n2) * .85)
                for fy, fx in ((-1.75, 1.60), (5.15, 1.45)):
                    d = np.hypot((U - sg * fx) / .30, (V - fy) / .42); scuff = np.maximum(scuff, np.exp(-d ** 4 * .6) * s * (.35 + .9 * n3)); ln = rg.uniform(.5, 2.4); st = np.exp(-((U - sg * fx - .05 * np.sin(V * 2)) / .10) ** 4) * sst(V, fy - .1, fy + .1) * (1 - sst(V, fy + ln * .5, fy + ln)); scuff = np.maximum(scuff, st * s * (.2 + .8 * n3)); soot = np.maximum(soot, st * s * .35 * n2)
        a = np.arctan2(Y - cy, X - cx); ray = field(rg, a * 6.5, r * .12, .22, .5, 0., 1); soot = np.maximum(soot, sst(ray, .52, .82) * sst(r, 2.5, 5.) * (1 - sst(r, 7.5, 13.5)) * .42); soot = np.maximum(soot, np.exp(-(r / 7.5) ** 2) * .22 * (.5 + n1))
    # sand: swept off the pads by the wings, caught along walls, steps and in long wind streaks
    if which == "lower":
        hx = np.where(Y > 82, 91 - (Y - 82), 91.); edge = np.minimum(np.minimum(hx - abs(X), 96 - Y) - 1.9, 99); wall = np.where(abs(X) < 52, Y - 10.4, Y - 18.2); step = np.abs(near - R) + 60 * (near < R - .1); drains = np.minimum(abs(Y - 31.2), abs(Y - 87.4)); ring = np.abs(near - 17.55); walk = np.minimum(np.abs(Y - 67.8) + 9 * (abs(X) > 28), np.abs(X) + 9 * ((Y > 66) | (Y < 10)))
    else: edge = np.minimum(92.1 - abs(X), -141.3 - Y); wall = Y + 199.; step = np.full_like(X, 99.); drains = abs(Y + 143.2); ring = np.abs(near - 16.9); walk = np.abs(Y + 188.) + 9 * (abs(X) > 58)
    lee = lambda d, k: np.exp(-np.clip(d, 0, None) / k) * (d > -1.5)
    sand = np.maximum.reduce([lee(edge, 1.7) * (.35 + 1.1 * n1), lee(wall, 1.9) * (.30 + 1.1 * n1), lee(step, .8) * (.2 + .9 * n1), sst(wind, .55, .80) * .60 * sst(n1, .35, .60), sst(wind2, .60, .82) * .42 * sst(n1, .40, .62)]); sand = sand * (1 - .90 * (1 - sst(near, 7., R + 1.5))) * (1 - .45 * np.exp(-(walk / 1.1) ** 4)) + .05
    scuff = np.maximum(scuff, np.exp(-(walk / .75) ** 4) * .34 * (.4 + .8 * n2)); damp = np.maximum.reduce([np.exp(-(drains / (.35 + 1.3 * n2)) ** 2) * sst(n1, .38, .62) * .9, np.exp(-(ring / (.25 + .5 * n2)) ** 2) * .55 * sst(n1, .3, .6), sst(field(rg, X, Y, 5., 5.), .66, .80) * .35])
    if which == "lower":
        for sg in (-1, 1): d = np.hypot((X - sg * 47.4) / 1.8, (Y - 45.4) / 2.6) + .5 * (n2 - .5); damp = np.maximum(damp, (1 - sst(d, .55, 1.05)) * .85)
    px = np.stack([soot, scuff, sand, damp], -1).clip(0, 1).astype("f"); img = bpy.data.images.new(f"Pads | wear map {which}", nx, ny, alpha=True, float_buffer=False); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"; img.pixels.foreach_set(px.ravel()); img.update(); print("MARKS", which, [round(float(v), 3) for v in px.reshape(-1, 4).mean(0)]); return img
