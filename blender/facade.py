"""Walls, windows and balconies. An edge runs from a to b with the outside on its right."""
import math, random
from mathutils import Vector

WHITE, OFF, GREY = (1, 1, 1), (.93, .92, .89), (.62, .64, .66)
BLUE, GREEN, ORANGE, SALMON, RED = (.03, .22, .62), (.01, .34, .19), (.86, .38, .12), (.80, .52, .46), (.62, .05, .05)


class Edge:
    def __init__(s, a, b):
        s.a, s.b = a, b; s.L = math.dist(a, b); s.u = ((b[0] - a[0]) / s.L, (b[1] - a[1]) / s.L); s.n = (s.u[1], -s.u[0])

    def pt(s, d, w, z): return (s.a[0] + s.u[0] * d + s.n[0] * w, s.a[1] + s.u[1] * d + s.n[1] * w, z)

    def quad(s, kit, mat, s0, s1, z0, z1, w=0, col=WHITE, uv=None):
        kit.face(mat, [s.pt(s0, w, z0), s.pt(s1, w, z0), s.pt(s1, w, z1), s.pt(s0, w, z1)], uv, col)

    def flat(s, kit, mat, s0, s1, w0, w1, z, up=True, col=WHITE):
        p = [s.pt(s0, w1, z), s.pt(s1, w1, z), s.pt(s1, w0, z), s.pt(s0, w0, z)]; kit.face(mat, p if up else p[::-1], col=col)

    def box(s, kit, mat, s0, s1, z0, z1, w0, w1, col=WHITE, skip='n'):
        kit.obox(mat, s.pt(s0, w1, z0), (s.u[0] * (s1 - s0), s.u[1] * (s1 - s0), 0), (-s.n[0] * (w1 - w0), -s.n[1] * (w1 - w0), 0), (0, 0, z1 - z0), col, skip)

    def bar(s, kit, mat, p, q, t, h=None, col=WHITE): kit.beam(mat, s.pt(*p), s.pt(*q), t, h or t, col)

    def glass(s, kit, s0, s1, z0, z1, w, room, k, tint=WHITE):
        """Glass whose texture position tells the page which room to draw behind it."""
        s.quad(kit, 'glass', s0, s1, z0, z1, w, tint, [(room, k), (room + .999, k), (room + .999, k + .999), (room, k + .999)])

    def grid(s, kit, s0, s1, z0, z1, w, nx, zs=(), mat='frame', t=.07, col=WHITE):
        """Flat window bars just in front of the glass."""
        for i in range(nx + 1):
            c = s0 + (s1 - s0) * i / nx; s.quad(kit, mat, c - t / 2, c + t / 2, z0, z1, w, col)
        for z in (z0, z1, *zs): s.quad(kit, mat, s0, s1, z - t / 2, z + t / 2, w + .01, col)

    def rail(s, kit, s0, s1, z, w, mat='bluerail', posts=1.6, ends=()):
        s.quad(kit, 'railglass', s0, s1, z + .14, z + .96, w)
        s.bar(kit, mat, (s0, w, z + 1.05), (s1, w, z + 1.05), .08); s.bar(kit, mat, (s0, w, z + .12), (s1, w, z + .12), .05)
        m = max(1, round((s1 - s0) / posts))
        for i in range(m + 1): c = s0 + (s1 - s0) * i / m; s.bar(kit, mat, (c, w, z), (c, w, z + 1.05), .06)
        for c, w0 in ends:
            s.bar(kit, mat, (c, w0, z + 1.05), (c, w, z + 1.05), .08)


def seed(E, i, k): return int(abs(E.a[0] * 7.3 + E.a[1] * 3.1) + i * 17 + k * 5) % 97


def balcony_bay(kit, E, s0, s1, z, h, k, i, D=1.5, brick=True, rail=True):
    """An open gallery bay of the Knowledge Tower: white floor edge, blue rail, brick wall with a wide window."""
    r = random.Random(i * 31 + k * 7 + int(E.L * 10)); L = s1 - s0; t = z + h - .5
    E.quad(kit, 'plaster', s0, s1, z - .5, z + .06, 0); E.flat(kit, 'concrete', s0, s1, -D, 0, z + .06, True, (.8, .8, .78))
    E.flat(kit, 'plaster', s0, s1, -D, 0, t, False, (.86, .86, .85))
    a, b = s0 + L * r.choice([.16, .22, .28]), s1 - L * r.choice([.10, .16, .24])
    bm = 'brick' if brick else 'plaster'
    E.quad(kit, bm, s0, a, z, t, -D); E.quad(kit, bm, b, s1, z, t, -D)
    E.glass(kit, a, b, z + .06, t, -D, seed(E, i, k), k); E.grid(kit, a, b, z + .1, t, -D + .05, max(2, round((b - a) / 1.1)), (z + 2.15,), 'whiteframe', .08)
    if rail: E.rail(kit, s0, s1, z + .06, -.1)


def column(kit, E, s, z0, z1, w0=-1.5, w1=.28, t=.72, dv=3.45):
    E.box(kit, 'plaster', s - t / 2, s + t / 2, z0, z1, w0, w1, WHITE, 'bn') if not dv else [
        E.box(kit, 'plaster', s - t / 2, s + t / 2, z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n, w0, w1, WHITE, 'bnt' if j < n - 1 else 'bn')
        for n in [max(1, round((z1 - z0) / dv))] for j in range(n)]


def windows(kit, E, z0, nf, h, bay=3.6, mat='plaster', col=WHITE, win=(.56, .50), sill=True, band=None, frame='frame', skip=lambda i, k: False, start=0, shade=False, balcony=0, lite=False):
    """Plain wall with one window for each bay."""
    n = max(1, round(E.L / bay)); q = E.L / n
    for k in range(nf):
        z = z0 + k * h
        for i in range(n):
            s = i * q; E.quad(kit, mat, s, s + q, z, z + h, 0, col)
            if k < start or skip(i, k): continue
            a, b = s + q * (1 - win[0]) / 2, s + q * (1 + win[0]) / 2; y0, y1 = z + h * .30, z + h * (.30 + win[1])
            bal = balcony and (i + k * 0) % balcony == 0
            if bal: y0 = z + .1
            if lite: E.quad(kit, 'whiteframe', a - .08, b + .08, y0 - .08, y1 + .08, .04); E.glass(kit, a, b, y0, y1, .08, seed(E, i, k), k); E.quad(kit, 'whiteframe', (a + b) / 2 - .05, (a + b) / 2 + .05, y0, y1, .12)
            else: E.glass(kit, a, b, y0, y1, .05, seed(E, i, k), k); E.grid(kit, a, b, y0, y1, .1, 2 if b - a < 2.2 else 3, (y0 + (y1 - y0) * .7,), frame, .08)
            if sill and not bal and not lite: E.box(kit, 'plaster', a - .15, b + .15, y0 - .12, y0, 0, .3, OFF)
            if shade: E.box(kit, 'plaster', a - .2, b + .2, y1 + .1, y1 + .22, 0, .55, OFF, 'nwe' if lite else 'n')
            if bal:
                E.box(kit, 'plaster', a - .3, b + .3, z - .12, z + .08, 0, 1.2, OFF); E.box(kit, 'plaster', a - .3, b + .3, z + .08, z + .95, 0, 1.2, col if band is None else band, 'nb')
        if band and not balcony: E.box(kit, 'plaster', 0, E.L, z - .14, z + .1, 0, .12, band)


def curtain(kit, E, z0, z1, nf, k0=0, step=1.4, w=0, frame='frame', tint=WHITE):
    """Full-height glazing."""
    m = max(1, round(E.L / step)); rooms = max(1, round(E.L / 6)); h = (z1 - z0) / nf
    for f in range(nf):
        for i in range(rooms): E.glass(kit, E.L * i / rooms, E.L * (i + 1) / rooms, z0 + f * h, z0 + (f + 1) * h, w, seed(E, i, f + k0), f + k0, tint)
        E.grid(kit, 0, E.L, z0 + f * h, z0 + (f + 1) * h, w + .06, m, (z0 + f * h + h * .72,), frame, .08)


def ring(P):
    """Edges of a polygon with the outside on the right."""
    c = list(P.exterior.coords)
    if not P.exterior.is_ccw: c = c[::-1]
    return [Edge(p, q) for p, q in zip(c, c[1:]) if math.dist(p, q) > .05]


def parapet(kit, P, z, h=1.0, t=.3, col=WHITE, over=0, mat='plaster'):
    out = P.buffer(over, join_style='mitre'); kit.prism(mat, out.difference(P.buffer(-t, join_style='mitre')), z, z + h, col, bottom=over > 0)


def solar(kit, E, s0, s1, w0, w1, z, pw=2.0, pd=1.7, gap=1.3):
    """Rows of solar panels, tilted south, in the axes of an edge."""
    w = w0
    while w < w1 - pd:
        n = max(1, round((s1 - s0) / pw)); q = (s1 - s0) / n
        for i in range(n):
            a, b = s0 + i * q, s0 + i * q + q - .08
            p = [E.pt(a, w + pd, z + .45), E.pt(b, w + pd, z + .45), E.pt(b, w, z + 1.05), E.pt(a, w, z + 1.05)]; kit.face('solar', p, [(0, 0), (1, 0), (1, 1), (0, 1)])
        kit.face('concrete', [E.pt(s1, w, z), E.pt(s0, w, z), E.pt(s0, w, z + 1.05), E.pt(s1, w, z + 1.05)], col=(.5, .5, .5)); w += pd + gap
