"""The other university buildings: gate, mosque, academic buildings, halls of residence and lake side.
Positions are metres east and north of 23.8772 N, 90.3212 E, read from the satellite view."""
import math, random
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from facade import *


ROOFBLUE = (.10, .30, .62)


def turned(x0, y0, x1, y1, deg):
    from shapely import affinity
    return affinity.rotate(sbox(x0, y0, x1, y1), deg)


GATE_C, GATE_A = (-42.4, -165.5), math.radians(-17.8)
def G(s, w): return (GATE_C[0] + math.cos(GATE_A) * s - math.sin(GATE_A) * w, GATE_C[1] + math.sin(GATE_A) * s + math.cos(GATE_A) * w)
def oval(a, b, n=48, s0=0): return [G(s0 + a * math.cos(i * 2 * math.pi / n), b * math.sin(i * 2 * math.pi / n)) for i in range(n)]


SHAPES = dict(
    gate=Polygon(oval(13.4, 8.6)), gatew=Point(G(-24.5, 0)).buffer(4.8), gatee=Point(G(24.5, 0)).buffer(4.8),
    lab=Polygon([(25, 8), (50.5, 6), (49.3, -7.5), (24.2, -5.2)]), ab1n=Polygon([(17, -15.3), (50.5, -17.4), (50, -31), (15.2, -29.6)]), ab1s=Polygon([(37, -30), (50, -31), (48.5, -72), (38, -71.5)]),
    ab1x=Polygon([(18, -29.8), (27.5, -30.2), (27, -38), (18.6, -37.7)]), mosque=Polygon([(12.6, -76), (23.6, -76.8), (22, -97), (11.6, -96.4)]), ab2=Polygon([(35.5, -79), (50, -80.6), (48.7, -97.6), (35.2, -96.6)]),
    ab3=Polygon([(43.6, -100), (51.2, -100), (51.6, -228), (43.6, -228)]), dor=Polygon([(51.8, -166), (68, -167), (64, -192), (51.8, -192)]), garden=Polygon([(11, -165), (20, -164), (24.5, -171), (24.5, -186), (17, -189), (10.5, -186)]),
    studio=sbox(82, -48, 116, -23), studio2=Polygon([(121, -34), (143, -37), (142, -60), (121, -57)]), hall=Polygon([(-82, 216), (-42, 214), (-46, 135), (-86, 137)]), auditorium=Polygon([(-119, 40), (-103, 40), (-102, 98), (-118, 98)]),
    rasg1a=turned(125, 144, 191, 162, -16.5), rasg1b=turned(133, 171, 199, 189, -16.5), rasg2n=sbox(-121, 186, -89, 209), rasg2s=sbox(-122, 152, -90, 173), rasg2m=sbox(-103, 173, -89, 186),
    medical=Polygon([(6, 107), (15, 107), (19, 152), (9, 153)]), food=Polygon([(-4, 104), (24, 101), (22, 81), (-6, 84)]), frame=Polygon([(9, 168), (30, 167), (35, 214), (15, 216)]),
    yk1a=sbox(219, -159, 341, -147), yk1a2=sbox(268, -166, 335, -159), yk1b=sbox(253, -190, 294, -170), yk2=turned(38, 368, 130, 392, 7.5), l1=sbox(233, -61, 291, -42), l2=sbox(274, -74, 291, -61))


def build(kit):
    kit.group = 'campus'
    gate(kit); innovation(kit); ab1(kit); mosque(kit); ab2(kit); ab3(kit); garden(kit); halls(kit); events(kit); small(kit); monuments(kit)


def gate(kit):
    """Main entrance: an oval block with the DIU letters, two round towers and the wing-shaped beams."""
    base, h = .9, 3.7
    def bands(E, z, k):
        for a, b, m, c in ((0, .95, 'metalroof', BLUE), (.95, 2.1, 'plaster', OFF), (2.1, 2.95, 'metalroof', GREEN), (2.95, h - .3, 'plaster', OFF)): E.quad(kit, m, 0, E.L, z + a, z + b, 0, c)
    def tier(pts, z, k, glazed, over=.7):
        for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
            E = Edge(p, q)
            if glazed(i): curtain(kit, E, z, z + h - .3, 1, k, step=.9, tint=(.95, 1, 1))
            else: bands(E, z, k)
        P = Polygon(pts); kit.prism('plaster', P.buffer(over, join_style='round', quad_segs=4), z + h - .32, z + h + .1, WHITE)
    main = oval(13.4, 8.6); gl = lambda i: 7 <= i <= 17 or 28 <= i <= 43   # glass on the field side and on the road side
    kit.prism('concrete', Polygon(oval(14, 9.2)), 0, base, (.9, .9, .88))
    for k in (0, 1): tier(main, base + k * h, k, gl)
    top = base + 2 * h
    for i in (7, 10, 14, 17, 31, 36, 40):                                  # coloured pillars
        x, y = main[i]
        for a, b, c in ((0, 1.6, BLUE), (1.6, h - 1.2, GREY), (h - 1.2, h - .3, GREEN)):
            for k in (0, 1): kit.cyl('metalroof', x, y, base + k * h + a, base + k * h + b, .42, n=8, col=c, cap=False)
    tier(oval(8.6, 4.9), top, 2, lambda i: False)
    crown = Edge(G(4.6, 2.6), G(-4.6, 2.6)); rear = Edge(G(-4.6, -2.6), G(4.6, -2.6)); z = top + h
    kit.prism('metalroof', Polygon([crown.a, crown.b, rear.a, rear.b]), z, z + 1.2, BLUE); kit.prism('metalroof', Polygon([crown.a, crown.b, rear.a, rear.b]).buffer(-.15), z + 1.2, z + 2.5, GREEN)
    for E in (crown, rear): kit.text('sign', 'Daffodil International University', E.pt(E.L / 2, -.05, z + 1.55), (*E.u, 0), (0, 0, 1), .62, .1)
    F = Edge(G(5.4, 6.3), G(-5.4, 6.3)); kit.text('sign', 'DIU', F.pt(F.L / 2, 0, top + .25), (*F.u, 0), (0, 0, 1), 4.1, .7, col=(1, 1, 1), bold=.05)
    for side in (-1, 1):
        c = 24.5 * side; pts = oval(4.8, 4.8, 24, c)
        for k in (0, 1): tier(pts, base + k * h, k + 3, lambda i: 4 <= i <= 14 if side < 0 else -1 <= i <= 9)
        kit.prism('concrete', Polygon(oval(5.3, 5.3, 24, c)), 0, base, (.9, .9, .88))
        # the wing: rounded and thick near the middle, thin at the far end
        prof = [(9.0, 0), (9.0, .9), (9.6, 2.1), (11, 2.9), (13, 3.15), (31.5, 1.2), (31.5, 0)]; zz = top + 1.3; w = 1.9
        for (s0, z0), (s1, z1) in zip(prof, prof[1:]): kit.face('metalroof', [(*G(s0 * side, -w), zz + z0), (*G(s0 * side, w), zz + z0), (*G(s1 * side, w), zz + z1), (*G(s1 * side, -w), zz + z1)][::side], col=GREEN if s1 > 9.3 else OFF)
        kit.face('metalroof', [(*G(9 * side, -w), zz), (*G(9 * side, w), zz), (*G(31.5 * side, w), zz), (*G(31.5 * side, -w), zz)][::-side], col=BLUE)
        for y, f in ((w, -1), (-w, 1)):
            layers = [(0, .6, BLUE), (.6, 1.5, OFF), (1.5, 9, GREEN)]
            hat = lambda s: next(z0 + (z1 - z0) * (s - s0) / (s1 - s0) for (s0, z0), (s1, z1) in zip(prof[1:], prof[2:]) if s0 <= s <= s1 and s1 > s0)
            ss = [9.0, 9.6, 11, 13, 17, 22, 27, 31.5]
            for a, b in zip(ss, ss[1:]):
                for lo, hi, col in layers:
                    ha, hb = hat(a), hat(b); q = [(a, min(lo, ha)), (b, min(lo, hb)), (b, min(hi, hb)), (a, min(hi, ha))]
                    if max(q[3][1] - q[0][1], q[2][1] - q[1][1]) < .02: continue
                    kit.face('metalroof', [(*G(s * side, y + (.01 if y > 0 else -.01)), zz + v) for s, v in q][::f * side], col=col)
        for s in (21.5, 27.5):
            for y in (-1.3, 1.3): p = G(s * side, y); kit.prism('plaster', Point(p).buffer(.42, 3), top, zz, OFF, top=False, bottom=False)
        p = G(10.6 * side, 0); kit.prism('plaster', Point(p).buffer(.8, 4), top, zz, OFF, top=False, bottom=False)
    # steps to the glass front, facing the playground
    E = Edge(G(4.2, 8.2), G(-4.2, 8.2))
    for i in range(8): E.box(kit, 'marble', -.3 * i, E.L + .3 * i, 0, base * (8 - i) / 8, 0, 1.4 + i * .5, (1, .93, .80), 'nb')
    E.quad(kit, 'warmlit', E.L * .3, E.L * .7, base, base + 2.6, .6, (.35, .35, .33))
    # painted terrace steps beside the playground
    a, b = (-83, -147.5), (-2, -151.5); T = Edge(b, a); q = 2.9; m = round(T.L / q)
    for i in range(m):
        c = RED if i % 2 else WHITE
        for j in range(3): T.box(kit, 'paint', i * q + .04, (i + 1) * q - .04, 0, .34 * (3 - j), 0, .55 * (j + 1), c, 'nb')


def innovation(kit):
    P = SHAPES['lab']; h = 7.4
    for i, E in enumerate(ring(P)):
        n = max(2, round(E.L / 3.2)); q = E.L / n
        for j in range(n):
            s = j * q; brickw = j % 2 == 0
            if brickw: E.quad(kit, 'brick', s, s + q, 0, 2.9, 0, (1.1, .75, .75)); E.box(kit, 'plaster', s, s + q, 2.9, 3.1, 0, .12)
            E.glass(kit, s, s + q, 3.0 if brickw else 0, 6.0, -.05, seed(E, j, 0), 0)
            E.grid(kit, s, s + q, 3.0 if brickw else 0, 6.0, 0, 2, (4.5,), 'whiteframe', .09)
            c = [(.02, .42, .30), (.86, .72, .10), (.10, .32, .66), (.78, .16, .12), (.95, .95, .92)][(j * 2 + i) % 5]
            if j % 2 == 1: E.quad(kit, 'paint', s + q * .2, s + q * .8, 3.0, 5.7, .06, c)
            for v in (0, 1): E.quad(kit, 'metalroof', s + v * q / 2 + .03, s + (v + 1) * q / 2 - .03, 6.0, h + .3, .25, (.03, .36, .20) if (j + v) % 5 == 0 else (.66, .69, .71))
        E.flat(kit, 'plaster', 0, E.L, 0, .25, 6.0, False)
    kit.poly('metalroof', P.buffer(.25, join_style='mitre'), h, col=(.55, .57, .60)); E = [e for e in ring(P) if e.L > 20 and e.n[1] < 0][0]
    kit.text('signred', 'Innovation Lab', E.pt(E.L * .26, .3, 6.35), (*E.u, 0), (0, 0, 1), 1.3, .15, bold=.02)


def gallery(kit, E, z0, nf, h, D=1.9, bay=3.9, wall='brick', drop=None, solidrail=True, s0=0, s1=None, tint=WHITE, k0=0):
    """Open corridor with a solid white parapet in front of a brick wall, the pattern of Academic Building 1."""
    s1 = E.L if s1 is None else s1; n = max(1, round((s1 - s0) / bay)); q = (s1 - s0) / n
    for k in range(nf):
        z = z0 + k * h
        E.quad(kit, 'plaster', s0, s1, z - .4, z + (1.0 if solidrail else .06), .0, tint); E.quad(kit, 'plaster', s1, s0, z, z + 1.0, -.16); E.flat(kit, 'plaster', s0, s1, -.16, 0, z + 1.0)
        E.flat(kit, 'concrete', s0, s1, -D, 0, z + .04, True, (.8, .8, .78)); E.flat(kit, 'plaster', s0, s1, -D, 0, z + h - .4, False, (.85, .85, .84))
        E.bar(kit, 'whiteframe', (s0, -.08, z + 1.22), (s1, -.08, z + 1.22), .06)
        for i in range(n):
            a = s0 + i * q; E.quad(kit, wall, a, a + q * .45, z, z + h - .4, -D); E.quad(kit, 'plaster', a + q * .45, a + q, z, z + h - .4, -D, (.95, .95, .95))
            g0, g1 = a + q * .5, a + q * .92; E.glass(kit, g0, g1, z + .9, z + h - .75, -D + .04, seed(E, i, k + k0), k); E.grid(kit, g0, g1, z + .9, z + h - .75, -D + .09, 3, (), 'whiteframe', .08)
            E.quad(kit, 'dark', a + q * .12, a + q * .34, z, z + 2.2, -D + .04, (.28, .12, .08))
        for i in range(n + 1): E.box(kit, 'plaster', max(s0, s0 + i * q - .2), min(s1, s0 + i * q + .2), z, z + h - .4, -.5, -.12)


def ab1(kit):
    """Academic Building 1: a white block with louvres, and a wing that steps down towards the south."""
    h, z0 = 3.35, .6; P = SHAPES['ab1n']; nf = 7; top = z0 + nf * h
    kit.prism('concrete', unary_union([P, SHAPES['ab1s'], SHAPES['ab1x']]).buffer(.4, join_style='mitre'), 0, z0, (.75, .75, .73), bottom=False)
    for E in ring(P):
        if E.n[0] < -.8:                                                    # end wall seen from the Knowledge Tower
            E.quad(kit, 'plaster', 0, E.L, z0, top, 0)
            for k in range(nf):
                z = z0 + k * h; a = E.L * .60
                for j in range(9): E.bar(kit, 'steel', (a, .06, z + .5 + j * .28), (a + 2.4, .06, z + .5 + j * .28), .07)
                E.quad(kit, 'dark', a, a + 2.4, z + .4, z + 2.9, .02, (.13, .14, .15)); E.quad(kit, 'brick', .1, 3.4, z + .3, z + h - .5, .03, (1.55, 1.6, 1.5))
            for s in (E.L * .57, E.L * .82): E.box(kit, 'plaster', s, s + .35, 0, top + .8, 0, .5)
        elif E.n[1] < -.8: gallery(kit, E, z0, nf, h, s0=12.5, s1=E.L - 13); [E.quad(kit, 'plaster', 0, 12.5, z0 + k * h, z0 + k * h + h, 0) or E.quad(kit, 'brick', 1.5, 6.5, z0 + k * h + .4, z0 + k * h + h - .6, .03, (1.55, 1.6, 1.5)) for k in range(nf)]
        else: windows(kit, E, z0, nf, h, 3.8, win=(.6, .45), shade=True)
    kit.poly('concrete', P, top, col=(.86, .85, .82), cell=5); parapet(kit, P, top, .9, over=.6)
    X = SHAPES['ab1x']                                                     # stair tower with an open lattice on top
    for E in ring(X):
        E.quad(kit, 'plaster', 0, E.L, z0, top - 2 * h, 0)
        for k in range(nf - 2):
            z = z0 + k * h; E.quad(kit, 'brick', E.L * .15, E.L * .55, z + .5, z + 2.6, .03, (1.55, 1.6, 1.5)); E.glass(kit, E.L * .6, E.L * .9, z + .8, z + 2.5, .04, seed(E, 0, k), k); E.grid(kit, E.L * .6, E.L * .9, z + .8, z + 2.5, .08, 2, (), 'whiteframe')
        E.bar(kit, 'whiteframe', (0, -.2, top - .4), (E.L, -.2, top - .4), .5, .5); E.bar(kit, 'whiteframe', (0, -.2, top - h), (E.L, -.2, top - .5), .4, .4); E.bar(kit, 'whiteframe', (.2, -.2, top - 2 * h), (.2, -.2, top), .5, .5)
    kit.poly('concrete', X, top - 2 * h)
    W = [e for e in ring(X) if e.n[0] < -.8][0]; kit.text('signgreen', 'Daffodil', W.pt(W.L * .5, .1, top - 2 * h - 2.0), (*W.u, 0), (0, 0, 1), 1.5, .1, bold=.02)
    # south wing: each step is one storey lower than the last
    west = Edge((37, -30), (38, -71.5)); west = Edge((38, -71.5), (37, -30)); west = Edge((37, -30), (38, -71.5))
    west = Edge(west.a, west.b) if west.n[0] < 0 else Edge(west.b, west.a)
    east = Edge((48.5, -72), (50, -31)); steps = [(0, 14, 7), (14, 21, 6), (21, 27.5, 5), (27.5, 34.5, 4), (34.5, 41, 3)]
    L = 41.0
    pt = lambda x, y: (x, y)
    for a, b, n in steps:
        ya, yb = -30.5 - a, -30.5 - b; xw = lambda y: 37 + (y + 30) / -41.5; xe = lambda y: 50 - 1.5 * (y + 31) / -41
        w = Edge(pt(xw(ya), ya), pt(xw(yb), yb)); gallery(kit, w, z0, n, h); windows(kit, Edge(pt(xe(yb), yb), pt(xe(ya), ya)), z0, n, h, 3.6, mat='brick', win=(.6, .5), shade=True)
        s = Edge(pt(xw(yb), yb), pt(xe(yb), yb)); m = steps[steps.index((a, b, n)) + 1][2] if n > 3 else 0
        s.quad(kit, 'plaster', 0, s.L, z0 + m * h, z0 + n * h, 0); s.quad(kit, 'brick', 1.5, s.L * .5, z0 + m * h + .3, z0 + n * h - .6, .03)
        t = z0 + n * h; Q = Polygon([w.a, w.b, s.b, pt(xe(ya), ya)]); kit.poly('concrete', Q, t, col=(.92, .88, .80), cell=4); parapet(kit, Q, t, 1.0); w.rail(kit, 0, w.L, t + .5, .0, 'whiteframe')
    kit.prism('plaster', sbox(38.5, -36, 46, -29), top, top + 3.2, topmat='concrete', dv=1.6); kit.prism('plaster', sbox(38, -36.6, 46.6, -28.4), top + 3.2, top + 3.6)
    # radio mast and aerials on the roof
    x, y = 30, -24
    for k in range(12): kit.beam('steel', (x, y, top + k * 2.4), (x, y, top + k * 2.4 + 2.4), .22 - k * .012, .22 - k * .012, (1.4, .5, .45) if k % 2 else (1.7, 1.7, 1.7))
    for dx, dy in ((-9, -4), (9, -5), (0, 6)): kit.beam('steel', (x, y, top + 25), (x + dx, y + dy, top), .025, .025)
    for px in (20, 23, 26): kit.beam('steel', (px, -28.5, top), (px, -28.5, top + 5), .12, .12); kit.box('whiteframe', px - .15, -28.9, top + 3.2, px + .15, -28.6, top + 5)


def mosque(kit):
    """Central mosque: walls that lean outwards, a timber screen towards the playground and a terrace on top."""
    lo = list(SHAPES['mosque'].exterior.coords)[:-1]; cx, cy = SHAPES['mosque'].centroid.coords[0]
    up = [(9.0, -73), (26.4, -74.3), (24.2, -99.8), (8.4, -99)]; lo, up = lo[::-1], up[::-1]; z0, z1 = .5, 8.6
    kit.prism('concrete', Polygon([(8.5, -72.6), (27, -74), (24.6, -100.4), (8, -99.6)]), 0, z0, (.85, .84, .8), bottom=False)
    L = lambda p, q, t: tuple(a + (b - a) * t for a, b in zip(p, q))
    for i in range(4):
        a, b, c, d = lo[i], lo[(i + 1) % 4], up[(i + 1) % 4], up[i]; west = (a[0] + b[0]) / 2 < cx - 4
        P = lambda s, t, o=0: (lambda x, y: (x + (x - cx) * o * .01, y + (y - cy) * o * .01, z0 + (z1 - z0) * t))(*L(L(a, b, s), L(d, c, s), t)); n, m = (10 if i % 2 else 6), 4
        for j in range(n):
            for k in range(m): v = random.Random(i * 97 + j * 13 + k).uniform(.90, 1.02); kit.face('metalroof', [P(j / n, k / m), P((j + 1) / n, k / m), P((j + 1) / n, (k + 1) / m), P(j / n, (k + 1) / m)], col=(.66 * v, .69 * v, .70 * v))
        for j in range(1, n): kit.face('dark', [P(j / n - .002, 0, .4), P(j / n + .002, 0, .4), P(j / n + .002, 1, .4), P(j / n - .002, 1, .4)], col=(.35, .37, .38))
        for k in range(1, m): kit.face('dark', [P(0, k / m - .004, .4), P(1, k / m - .004, .4), P(1, k / m + .004, .4), P(0, k / m + .004, .4)], col=(.35, .37, .38))
        for t0, t1 in (((.70, .80),) if west else ((.26, .40), (.70, .82))): kit.face('dark', [P(.08, t0, .8), P(.92, t0, .8), P(.92, t1, .8), P(.08, t1, .8)], col=(.07, .10, .09))
        if west:
            kit.face('slats', [P(.22, 0, .9), P(.78, 0, .9), P(.78, .60, .9), P(.22, .60, .9)], [(0, 0), (5.8, 0), (5.8, 3.2), (0, 3.2)][::1])
            kit.face('metalroof', [P(.45, 0, 1.6), P(.54, 0, 1.6), P(.54, .36, 1.6), P(.45, .36, 1.6)], col=(.05, .20, .50)); kit.face('paint', [P(.44, .36, 1.7), P(.55, .36, 1.7), P(.55, .46, 1.7), P(.44, .46, 1.7)], col=(.1, .5, .3))
    R = Polygon(up).buffer(.5, join_style='mitre'); kit.prism('metalroof', R, z1, z1 + .7, (.72, .74, .75)); kit.poly('concrete', R.buffer(-.4), z1 + .72, col=(1, .98, .92))
    z = z1 + .7; Q = Polygon([(13.0, -79), (21.5, -79.6), (20.4, -94), (12.6, -93.6)]); kit.poly('check', Q, z + .05)
    for e in ring(Q): e.rail(kit, 0, e.L, z, 0, 'whiteframe')
    kit.prism('brick', sbox(20.5, -91, 25, -82), z, z + 3.0, topmat='concrete', dv=1.5); kit.prism('tileroof', sbox(17.5, -92, 26, -81), z + 3.0, z + 3.35, (1.1, .9, .8))
    # crescent on the roof
    kit.cyl('whiteframe', 16.5, -86.5, z, z + 3.2, .07, n=6); kit.ring('steel', 16.5, -86.5, z + 3.2, z + 3.6, .05, .35, 10)


def ab2(kit):
    P = SHAPES['ab2']; h = 3.5
    for E in ring(P):
        n = max(3, round(E.L / 3.6)); q = E.L / n
        for k in range(3):
            for i in range(n):
                s = i * q; E.quad(kit, 'brick', s, s + q, k * h, k * h + h, 0, (1.15, .85, .8)); E.glass(kit, s + .7, s + q - .7, k * h + 1.0, k * h + 2.6, .05, seed(E, i, k), k); E.grid(kit, s + .7, s + q - .7, k * h + 1, k * h + 2.6, .1, 2, (), 'whiteframe')
            E.box(kit, 'metalroof', 0, E.L, k * h + h - .45, k * h + h - .1, 0, .15, ROOFBLUE)
        for i in range(n + 1): E.box(kit, 'metalroof', max(0, i * q - .15), min(E.L, i * q + .15), 0, 3 * h, 0, .2, ROOFBLUE)
    pitched(kit, P, 3 * h, 1.7, ROOFBLUE)


def pitched(kit, P, z, rise, col, over=.7, axis=None):
    """Two-sided metal roof along the longer axis of a four-cornered plan."""
    c = list(P.buffer(over, join_style='mitre').minimum_rotated_rectangle.exterior.coords)[:-1]
    if not Polygon(c).exterior.is_ccw: c = c[::-1]
    if math.dist(c[0], c[1]) < math.dist(c[1], c[2]): c = c[1:] + c[:1]
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); r0, r1 = mid(c[3], c[0]), mid(c[1], c[2]); zz = z - .1
    n = max(2, int(math.dist(c[0], c[1]) / 6)); L = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for i in range(n):
        a, b = i / n, (i + 1) / n; v = random.Random(i + int(z)).uniform(.93, 1.05); k = tuple(x * v for x in col)
        kit.face('metalroof', [(*L(c[0], c[1], a), zz), (*L(c[0], c[1], b), zz), (*L(r0, r1, b), z + rise), (*L(r0, r1, a), z + rise)], col=k)
        kit.face('metalroof', [(*L(r0, r1, a), z + rise), (*L(r0, r1, b), z + rise), (*L(c[3], c[2], b), zz), (*L(c[3], c[2], a), zz)], col=k)
    kit.face('metalroof', [(*c[1], zz), (*c[2], zz), (*r1, z + rise)], col=(.8, .8, .8)); kit.face('metalroof', [(*c[3], zz), (*c[0], zz), (*r0, z + rise)], col=(.8, .8, .8)); kit.poly('plaster', Polygon(c), zz, False)


def ab3(kit):
    """The long two-storey teaching block with its coloured stair bays."""
    P = SHAPES['ab3']; h = 3.7; W_ = [e for e in ring(P) if e.n[0] < -.9][0]; E_ = [e for e in ring(P) if e.n[0] > .9][0]
    cols = [GREEN, SALMON, BLUE, GREEN, ORANGE, BLUE, GREEN, SALMON]; n = 8; q = W_.L / n
    for i in range(n):
        a = i * q; gallery(kit, W_, .4, 2, h, D=1.8, bay=3.4, wall='plaster', s0=a + 2.6, s1=a + q - .2)
        W_.box(kit, 'metalroof', a - .2, a + 2.6, 0, 2 * h + 1.6, -2.5, .5, cols[i], 'b'); W_.quad(kit, 'dark', a + .5, a + 1.9, 1.2, 6.6, .55, (.15, .2, .25))
        for z in (2.5, 4.4): W_.box(kit, 'metalroof', a + .4, a + 2, z, z + .2, .5, .62, OFF)
        for j in range(3): W_.quad(kit, 'metalroof', a + 5 + j * 3.4, a + 6.7 + j * 3.4, .4 + h, .4 + h + 1.0, .04, [cols[(i + 3) % 8], OFF, cols[(i + 5) % 8]][j])
    windows(kit, E_, .4, 2, h, 3.6, win=(.6, .45), shade=True)
    for e in ring(P):
        if abs(e.n[1]) > .9: e.quad(kit, 'plaster', 0, e.L, 0, 2 * h + .4, 0); e.quad(kit, 'metalroof', 1, e.L - 1, 1, 2 * h - .5, .04, GREEN)
    kit.prism('plaster', P.buffer(.5, join_style='mitre'), 2 * h + .4, 2 * h + .75); kit.poly('metalroof', P.buffer(.3), 2 * h + .78, col=(.42, .37, .38))
    for i in range(1, 8): kit.prism('plaster', sbox(43.4, -100 - i * 16 - .15, 51.7, -100 - i * 16 + .15), 2 * h + .7, 2 * h + 1.1)
    for i in range(14):
        y = -106 - i * 9; kit.box('solar', 45, y - 5, 2 * h + .9, 49.5, y, 2 * h + 1.0)
    blockhouse(kit, SHAPES['dor'], 3, 3.3, 'brick')


def blockhouse(kit, P, nf, h, mat='plaster', col=WHITE, bay=3.6, win=(.55, .46), roof=(.86, .84, .80), **k):
    k.setdefault('lite', True)
    for e in ring(P):
        if e.L > 1: windows(kit, e, 0, nf, h, bay, mat, col, win, **k)
    kit.poly('concrete', P, nf * h, col=roof, cell=8); parapet(kit, P, nf * h, .8, over=.25)


def garden(kit):
    """Green Garden: the restaurant with slanted dark blue glass and a roof terrace, next to the sports court."""
    P = SHAPES['garden']; top = P.buffer(2.2, join_style='mitre', mitre_limit=2); a = list(P.exterior.coords)[:-1]; a = a if P.exterior.is_ccw else a[::-1]; cx, cy = P.centroid.coords[0]; h = 6.2
    f = lambda p, z: (cx + (p[0] - cx) * (1 + .27 * z / h), cy + (p[1] - cy) * (1 + .27 * z / h), z)
    for i, (p, q) in enumerate(zip(a, a[1:] + a[:1])):
        kit.face('glass', [f(p, 0), f(q, 0), f(q, h), f(p, h)], [(60 + i, 1), (60.999 + i, 1), (60.999 + i, 1.999), (60 + i, 1.999)], (.45, .62, 1.0)); m = max(2, round(math.dist(p, q) / 1.8)); L = lambda t: tuple(u + (v - u) * t for u, v in zip(p, q))
        for j in range(m + 1): kit.beam('frame', f(L(j / m), 0), f(L(j / m), h), .1, .1)
        for z in (2.1, 4.2): kit.beam('frame', f(p, z), f(q, z), .09, .09)
        o, r = f(p, h), f(q, h); s = max(3, round(math.dist(o, r) / 1.2))
        for j in range(s): u, v = [tuple(x + (y - x) * t for x, y in zip(o, r)) for t in (j / s, (j + 1) / s)]; kit.face('metalroof', [u, v, (v[0], v[1], h + .8), (u[0], u[1], h + .8)], col=GREEN if j % 2 else (.75, .85, .88))
    R = Polygon([f(p, h)[:2] for p in a]); kit.poly('check', R, h + .1); kit.poly('plaster', R, h, False)
    for e in ring(R): e.rail(kit, 0, e.L, h + .3, -.3, 'whiteframe')
    kit.prism('slats', sbox(13, -186, 23.5, -178), h + 3.0, h + 3.25, (1.5, 1.4, 1.2)); kit.prism('metalroof', sbox(14.4, -177, 20.5, -169), h, h + 2.9, (.35, .60, .75)); kit.prism('metalroof', sbox(13.8, -177.6, 21.1, -168.4), h + 2.9, h + 3.3, GREEN)
    for x in (13.3, 18.2, 23.2):
        for y in (-185.6, -178.4): kit.beam('steel', (x, y, h), (x, y, h + 3), .14, .14)
    for i in range(16):
        x, y = random.Random(i).uniform(12, 24), random.Random(i + 40).uniform(-185, -179); kit.cyl('slats', x, y, h + .8, h + .86, .5, n=8); kit.beam('frame', (x, y, h), (x, y, h + .8), .07, .07)


def halls(kit):
    """Halls of residence and the studio apartments."""
    # studio apartments: a white tower and an older low block
    P = SHAPES['studio']; blockhouse(kit, P, 12, 3.2, bay=4.2, win=(.42, .42), sill=True, shade=True, balcony=3)
    for x in (86, 101): kit.box('plaster', x, -23, 0, x + 6, -20.6, 41, skip='b'); kit.box('plaster', x + .6, -51, 0, x + 6.6, -48, 40, skip='b')
    kit.prism('plaster', sbox(92, -42, 104, -30), 38.4, 42, topmat='concrete', dv=1.8); blockhouse(kit, SHAPES['studio2'], 3, 3.2, col=(.92, .86, .80))
    # Rowshan Ara Scholars Garden 1 and 2 (women) and Yunus Khan Scholars Garden 1 and 2 (men)
    for n in ('rasg1a', 'rasg1b'):
        blockhouse(kit, SHAPES[n], 10, 3.1, bay=3.7, win=(.5, .46), shade=True, balcony=2)
        E = max(ring(SHAPES[n]), key=lambda e: e.L if e.n[1] < 0 else 0); solar(kit, E, 6, E.L - 6, -14, -3, 31)
        for s in (E.L * .33, E.L * .66): E.box(kit, 'plaster', s - 2.4, s + 2.4, 0, 34, -5, .8, skip='b')
    for n in ('rasg2n', 'rasg2s', 'rasg2m'): blockhouse(kit, SHAPES[n], 12, 3.2, bay=4, win=(.5, .46), shade=True, balcony=2)
    kit.prism('plaster', sbox(-102, 176, -92, 184), 38.4, 43, topmat='concrete')
    for y0, y1 in ((188, 206), (154, 171)): solar(kit, Edge((-120, y0), (-92, y0)), 2, 26, -(y1 - y0), -2, 38.4)
    blockhouse(kit, SHAPES['yk1a'], 7, 3.2, 'brick', (1.25, 1.0, .85), bay=3.6, balcony=2, band=(.90, .84, .72)); blockhouse(kit, SHAPES['yk1a2'], 6, 3.2, 'brick', (1.25, 1.0, .85), bay=3.6, band=(.90, .84, .72))
    for x0, x1 in ((219, 246), (252, 273), (279, 303), (309, 335)): pitched(kit, sbox(x0, -159, x1, -147), 23.2, 1.6, (.09, .36, .68), .3)
    P = SHAPES['yk1b']; blockhouse(kit, P, 14, 3.1, bay=4.1, win=(.46, .44), balcony=2, band=(.70, .22, .20)); kit.prism('plaster', sbox(264, -184, 274, -174), 43.4, 47.5, topmat='concrete'); kit.prism('metalroof', sbox(253, -190.4, 281, -169.6), 45.6, 46, (.40, .41, .43))
    for x in (254, 267, 280):
        for y in (-189, -171): kit.beam('steel', (x, y, 43), (x, y, 45.7), .2, .2)
    P = SHAPES['yk2']; blockhouse(kit, P, 10, 3.1, col=(.84, .93, .90), bay=3.8, win=(.52, .46), balcony=2, band=(.35, .62, .55)); E = max(ring(P), key=lambda e: e.L if e.n[1] < 0 else 0); solar(kit, E, 6, E.L - 6, -19, -3, 31)
    for n in ('l1', 'l2'): blockhouse(kit, SHAPES[n], 8, 3.1, col=(.98, .88, .62), bay=3.8, win=(.55, .5), balcony=2, band=(.86, .74, .48))


def events(kit):
    """The big convention hall, the auditorium and the turf pitch."""
    P = SHAPES['hall']
    for e in ring(P):
        n = round(e.L / 6); q = e.L / n
        for i in range(n):
            e.quad(kit, 'metalroof', i * q, (i + 1) * q, 0, 9.5, 0, (.84, .86, .87)); e.quad(kit, 'metalroof', i * q, (i + 1) * q, 7.6, 9.5, .06, BLUE if i % 3 else (.80, .82, .84))
            e.box(kit, 'steel', i * q - .15, i * q + .15, 0, 9.5, 0, .35, (1.8, 1.8, 1.8))
            if e.n[1] < -.8: e.glass(kit, i * q + .5, (i + 1) * q - .5, .3, 5.6, .08, seed(e, i, 0), 0); e.grid(kit, i * q + .5, (i + 1) * q - .5, .3, 5.6, .13, 4, (2.6, 4.2), 'whiteframe')
    s = Edge((-86, 137), (-46, 135)); n, m = 14, 10                         # shallow vaulted roof
    pt = lambda t, u: (lambda x, y: (x, y, 9.5 + 4.2 * math.sin(math.pi * t) ** .8))(-86 + 40 * t + 4 * u, 137 - 2 * t + 79 * u)
    for i in range(n):
        for j in range(m): v = random.Random(i * 31 + j).uniform(.95, 1.03); kit.face('metalroof', [pt(i / n, j / m), pt((i + 1) / n, j / m), pt((i + 1) / n, (j + 1) / m), pt(i / n, (j + 1) / m)], col=(.80 * v, .77 * v, .70 * v))
        for u, f in ((0, 1), (1, -1)): a, b = pt(i / n, u), pt((i + 1) / n, u); kit.face('metalroof', [(a[0], a[1], 9.4), (b[0], b[1], 9.4), b, a][::f], col=(.86, .88, .9))
    kit.text('signblue', 'Shadhinota Shommelon Kendro', s.pt(20, .3, 8.0), (*s.u, 0), (0, 0, 1), 1.5, .12); s.box(kit, 'plaster', 9, 31, 5.8, 6.3, 0, 5, skip='')
    for x in (9.5, 16.5, 23.5, 30.5): s.box(kit, 'plaster', x - .3, x + .3, 0, 5.8, 4, 4.6, skip='b')
    P = SHAPES['auditorium']
    for e in ring(P): windows(kit, e, 0, 2, 4, 5, 'metalroof', (.80, .84, .88), win=(.5, .3)); e.box(kit, 'metalroof', 0, e.L, 6.4, 8.2, 0, .5, ROOFBLUE)
    pitched(kit, P, 8, 2.4, (.12, .34, .66), 1.4)


def small(kit):
    windowsheds = [('medical', 2, (.88, .90, .90), (.45, .47, .52)), ('food', 1, (.86, .84, .80), (.36, .50, .68))]
    for n, f, c, r in windowsheds:
        for e in ring(SHAPES[n]): windows(kit, e, 0, f, 3.6, 4, col=c, win=(.6, .5))
        pitched(kit, SHAPES[n], f * 3.6, 1.5, r)
    # building under construction: bare concrete floors and columns
    P = SHAPES['frame']; c = list(P.exterior.coords)[:-1]; L = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for k in range(1, 4): kit.prism('concrete', P, k * 3.5 - .3, k * 3.5, (.72, .68, .62))
    for i in range(4):
        for j in range(8): x, y = L(L(c[0], c[1], .04 + i * .306), L(c[3], c[2], .04 + i * .306), .02 + j * .137); kit.box('concrete', x - .25, y - .25, 0, x + .25, y + .25, 12.2, (.68, .64, .58), 'b')


def monuments(kit):
    """Shaheed Minar, steel globe, golf ball, landmark sign and the aeroplane."""
    x, y = -82, -170
    for i in range(5): kit.box('dark', x - 6.5 + i * .5, y - 2.6, 0, x + 6.5 - i * .5, y + 4.2 - i * .75, .22 * (i + 1), (.05, .05, .055), 'b')
    for j, (dx, hh) in enumerate([(-3.9, 2.6), (-2.1, 3.2), (0, 4.6), (2.1, 3.2), (3.9, 2.6)]):
        for s in (-.55, .55): kit.box('plaster', x + dx + s - .13, y - 1.0, 1.1, x + dx + s + .13, y - .75, 1.1 + hh)
        kit.box('plaster', x + dx - .68, y - 1.0, 1.1 + hh, x + dx + .68, y - .75, 1.35 + hh)
        for s in (-.18, .18): kit.box('steel', x + dx + s - .03, y - .92, 1.1, x + dx + s + .03, y - .86, 1.1 + hh)
    kit.face('signred', [(x - math.cos(i * math.pi / 14) * 1.25, y - 1.15 + .0, 3.3 + math.sin(i * math.pi / 14) * 1.25) for i in range(28)][::-1]); kit.face('signred', [(x + math.cos(i * math.pi / 14) * 1.25, y - .60, 3.3 + math.sin(i * math.pi / 14) * 1.25) for i in range(28)][::-1])
    # globe
    gx, gy, r, cz = -96, 103, 2.6, 4.0; kit.cyl('plaster', gx, gy, 0, 1.0, 2.2, 1.9, n=20); kit.cyl('steel', gx, gy, 1.0, 1.5, .5, n=8)
    for k in range(9):
        a = k * math.pi / 9; P = [(gx + r * math.sin(t) * math.cos(a), gy + r * math.sin(t) * math.sin(a), cz + r * math.cos(t)) for t in [i * math.pi / 10 for i in range(21)]]
        for p, q in zip(P, P[1:]): kit.beam('whiteframe', p, q, .07, .07)
    for k in range(1, 7):
        t = k * math.pi / 7; P = [(gx + r * math.sin(t) * math.cos(a), gy + r * math.sin(t) * math.sin(a), cz + r * math.cos(t)) for a in [i * math.pi / 10 for i in range(21)]]
        for p, q in zip(P, P[1:]): kit.beam('whiteframe', p, q, .06, .06)
    for lat, lon, w, h in ((.75, .3, 7, 5), (1.2, 1.7, 6, 6), (1.7, 3.0, 5, 7), (1.0, 3.9, 9, 5), (1.9, 5.2, 5, 4)):      # continents as steel plates
        for i in range(w):
            for j in range(h):
                if (i - w / 2 + .5) ** 2 / (w / 2) ** 2 + (j - h / 2 + .5) ** 2 / (h / 2) ** 2 > 1: continue
                f = lambda u, v: (gx + r * math.sin(lat + v * .13) * math.cos(lon + u * .15), gy + r * math.sin(lat + v * .13) * math.sin(lon + u * .15), cz + r * math.cos(lat + v * .13)); kit.face('whiteframe', [f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)])
    # golf ball
    gx, gy, r = -101, -139, .85
    for i in range(12):
        t0, t1 = i * math.pi / 12, (i + 1) * math.pi / 12; kit.ring('plaster', gx, gy, r - r * math.cos(t0), r - r * math.cos(t1), r * math.sin(t0) + .001, r * math.sin(t1) + .001, 20, (.97, .97, .97) if i % 2 else (.8, .8, .8))
    # landmark sign on the north road
    x, y = -47, -18.6
    for i, ch in enumerate('DIU'): kit.text('signred', ch, (x + (i - 1) * 2.7, y, .8), (1, 0, 0), (0, 0, 1), 3.3, .6, bold=.05); kit.text('signred', ch, (x - (i - 1) * 2.7, y, .8), (-1, 0, 0), (0, 0, 1), 3.3, .6, bold=.05)
    kit.box('plaster', x - 4.6, y - .9, 0, x + 4.6, y + .9, .8, skip='b')
    # aeroplane on display
    x, y, z = 55, 214, 2.2; prof = [(-7, .15), (-6, .5), (-3, .8), (2, .85), (4.6, .7), (6, .35), (6.6, .05)]
    for (a, r0), (b, r1) in zip(prof, prof[1:]):
        for i in range(12):
            t, u = i * math.pi / 6, (i + 1) * math.pi / 6; kit.face('metalroof', [(x + r0 * math.cos(t), y + a, z + r0 * math.sin(t)), (x + r0 * math.cos(u), y + a, z + r0 * math.sin(u)), (x + r1 * math.cos(u), y + b, z + r1 * math.sin(u)), (x + r1 * math.cos(t), y + b, z + r1 * math.sin(t))][::-1], col=(.9, .91, .93) if i < 6 else BLUE)
    kit.box('metalroof', x - 6.5, y - .6, z - .1, x + 6.5, y + 1.3, z + .08, (.88, .9, .92)); kit.box('metalroof', x - 2.4, y - 6.8, z + .2, x + 2.4, y - 5.8, z + .32, (.88, .9, .92)); kit.box('metalroof', x - .08, y - 7, z + .3, x + .08, y - 5.6, z + 2.6, BLUE)
    for dx, dy in ((-1.6, -.4), (1.6, -.4), (0, 4.4)): kit.beam('steel', (x + dx, y + dy, 0), (x + dx, y + dy, z), .14, .14)
