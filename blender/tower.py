"""Knowledge Tower (Academic Building 4): a 14-storey slab, an 11-storey south wing and the round hall between them.
Sizes come from the satellite view, storeys and facades from photographs."""
import math, random
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from facade import *

P0, H = 1.4, 3.45                                      # height of the plinth, floor to floor
Z = lambda k: P0 + H * k
D_ = (-.836, -.549); N_ = (-.549, .836)                # along the slab (south-west) and across it (north-west)
B = (-84.0, -6.0); LEN, WID, NF = 64.0, 20.0, 14
S = lambda d, w: (B[0] + D_[0] * d + N_[0] * w, B[1] + D_[1] * d + N_[1] * w)
SLAB = Polygon([S(0, 0), S(0, WID), S(LEN, WID), S(LEN, 0)])
WF = 11
WING = sbox(-139, -98, -118.5, -36); BLOCK = sbox(-125, -87, -113.6, -59)
BACK = Polygon([S(27, WID), S(27, WID + 9), S(66, WID + 9), S(66, WID)])
C, R = (-111.0, -34.0), 22.6                           # the round hall
DRUM = Point(C).buffer(R, 24)
POOL = sbox(-137, -114, -114, -102)
SHAPES = dict(slab=SLAB, wing=WING, block=BLOCK, back=BACK, drum=DRUM)
FOOT = unary_union([SLAB, WING, BLOCK, BACK, DRUM])
ENTRY = math.radians(-33)                              # the entrance looks towards the playground


def build(kit):
    kit.group = 'tower'
    plinth(kit); slab(kit); wing(kit); drum(kit); back(kit); roofs(kit); entrance(kit); annex(kit)


def inside(q, *shapes): return any(s.contains(Point(q)) for s in shapes)


def plinth(kit):
    kit.prism('concrete', FOOT.buffer(.5, join_style='mitre'), 0, P0, (.72, .72, .70), bottom=False)


def slab(kit):
    top = Z(NF)
    # long side with the university's name
    E = Edge(S(LEN, 0), S(0, 0)); n = 10; q = E.L / n
    for k in range(NF):
        for i in range(n):
            if inside(E.pt((i + .5) * q, .3, 0)[:2], WING) and k < WF: continue
            if inside(E.pt((i + .2) * q, 1, 0)[:2], DRUM) and inside(E.pt((i + .8) * q, 1, 0)[:2], DRUM) and k < 6: continue
            balcony_bay(kit, E, i * q, (i + 1) * q, Z(k), H, k, i)
    for i in range(n + 1): column(kit, E, min(max(i * q, .4), E.L - .4), 0, top)
    # north-east end: long balconies with a cut corner
    E = Edge(S(0, 0), S(0, WID)); L = E.L
    for k in range(NF):
        z = Z(k); t = z + H - .5
        E.quad(kit, 'brick', 0, 2.2, z, z + H, 0); E.quad(kit, 'plaster', 2.2, L, z, z + H, 0)
        for j, (a, b) in enumerate([(2.6, 5.4), (6.2, 8.6), (9.4, 12.2), (13.0, 15.4), (16.2, 18.6)]):
            E.glass(kit, a, b, z + .1, t - .25, .04, seed(E, j, k), k); E.grid(kit, a, b, z + .1, t - .25, .09, 2, (z + 2.1,), 'whiteframe', .09)
        p = [E.pt(.2, 0, 0)[:2], E.pt(.2, .7, 0)[:2], E.pt(1.6, 1.8, 0)[:2], E.pt(L - 1.8, 1.8, 0)[:2], E.pt(L - .3, .7, 0)[:2], E.pt(L - .3, 0, 0)[:2]]
        kit.prism('plaster', Polygon(p), z - .32, z + .05)
        for a, b in zip(p[:-1], p[1:]): e = Edge(a, b); e.rail(kit, 0, e.L, z + .05, -.08)
    kit.prism('plaster', SLAB.buffer(1.0, join_style='mitre'), top - .5, top + .75, dv=0)
    # north-west side and south-west end: windows with small ledges
    E = Edge(S(0, WID), S(LEN, WID)); windows(kit, E, P0, NF, H, 4.2, win=(.66, .55), skip=lambda i, k: inside(E.pt((i + .5) * E.L / round(E.L / 4.2), 1, 0)[:2], BACK) and k < 12)
    E = Edge(S(LEN, WID), S(LEN, 0)); windows(kit, E, P0, NF, H, 5, win=(.6, .55))
    name(kit, top + .75)


def name(kit, z):
    """The lit name on its steel frame above the long side."""
    E = Edge(S(39, .4), S(1.5, .4))
    for i in range(20):
        s = E.L * i / 19; E.bar(kit, 'frame', (s, 0, z), (s, 0, z + 3.7), .1); E.bar(kit, 'frame', (s, 0, z + 3.2), (s, -2.4, z), .08)
    for j in range(12): E.bar(kit, 'frame', (0, .02, z + .5 + j * .29), (E.L, .02, z + .5 + j * .29), .06)
    E.quad(kit, 'signmesh', 0, E.L, z + .5, z + 3.75, -.02)
    kit.text('sign', 'Daffodil International University', E.pt(E.L / 2, .12, z + 1.25), (*E.u, 0), (0, 0, 1), 3.05, .25, bold=.012)


def wing(kit):
    top = Z(WF)
    F = lambda x, y0, y1: Edge((x, y0), (x, y1))        # faces east
    # corner bay with a grid of windows
    E = F(-118.5, -98, -87)
    for k in range(WF):
        z = Z(k); E.quad(kit, 'plaster', 0, 1.5, z, z + H, 0); E.quad(kit, 'plaster', 1.5, E.L, z, z + .7, 0); E.quad(kit, 'plaster', 1.5, E.L, z + H - .25, z + H, 0)
        E.glass(kit, 1.5, E.L, z + .7, z + H - .25, -.15, seed(E, 1, k), k); E.grid(kit, 1.5, E.L, z + .7, z + H - .25, -.08, 7, (z + 1.5, z + 2.4), 'frame', .07); E.box(kit, 'plaster', 1.4, E.L, z + .55, z + .7, 0, .3)
    column(kit, E, .46, 0, top, -.3, .5, .8)
    # projecting block: galleries, the glass stair and the lift
    E = F(-113.6, -87, -59)
    for k in range(WF):
        balcony_bay(kit, E, 0, 8.2, Z(k), H, k, 0, D=2.2); balcony_bay(kit, E, 16.2, 19.4, Z(k), H, k, 1, D=2.2); balcony_bay(kit, E, 19.4, 28, Z(k), H, k, 2, D=2.2)
        E.quad(kit, 'plaster', 8.2, 16.2, Z(k), Z(k) + H, -2.2)
    for s in (.42, 27.58): column(kit, E, s, 0, top + H, -2.2, .4)
    column(kit, E, 19.4, 0, top, -2.2, .1, .6); column(kit, E, 8.2, 0, top, -2.2, .1, .5); column(kit, E, 16.2, 0, top, -2.2, .1, .5)
    lift(kit, E, 9.9, 0, top + 2.6, 3.0); stair(kit, *E.pt(13.6, .3, 0)[:2], 2.6, 0, WF, top + 2.4)
    for e in (Edge((-118.5, -87), (-113.6, -87)), Edge((-113.6, -59), (-118.5, -59))): windows(kit, e, P0, WF, H, 9, win=(.0, .0), start=99)
    # open frame above the block
    E.box(kit, 'plaster', -.3, 28.3, top + H - .7, top + H + .3, -1.2, .7, WHITE, ''); E.box(kit, 'plaster', -.3, 28.3, top - .3, top + .9, -.4, .5, WHITE, '')
    for s in (0, 27.2): E.box(kit, 'plaster', s, s + .8, top, top + H, -9, -1.2, WHITE, ''); E.box(kit, 'plaster', s, s + .8, top + H - .7, top + H + .3, -9, -1.2, WHITE, '')
    E.box(kit, 'plaster', 0, 28, top + H - .7, top + H + .3, -9.8, -9, WHITE, '')
    for z in (top + 1.5, top + 2.1): E.bar(kit, 'bluerail', (.8, -.6, z), (27.2, -.6, z), .07)
    # recessed bays next to the slab
    E = F(-118.5, -59, -36); q = E.L / 4
    for k in range(WF):
        for i in range(4): balcony_bay(kit, E, i * q, (i + 1) * q, Z(k), H, k, i + 3)
    for i in range(1, 5): column(kit, E, i * q, 0, top)
    E.box(kit, 'plaster', 0, E.L, top - .5, top + .7, -.4, 1.2)
    # south end and west side
    E = Edge((-139, -98), (-118.5, -98)); windows(kit, E, P0, WF, H, 6.8, win=(.62, .52), shade=False)
    for k in range(WF): E.box(kit, 'plaster', 14.5, 19.5, Z(k) + .75, Z(k) + .95, 0, 1.0)
    windows(kit, Edge((-139, -36), (-139, -98)), P0, WF, H, 4.4, win=(.62, .55))


def lift(kit, E, s, z0, z1, w):
    """Glass lift shaft."""
    for e in (Edge(E.pt(s - w / 2, -.4, 0)[:2], E.pt(s - w / 2, 1.5, 0)[:2]), Edge(E.pt(s - w / 2, 1.5, 0)[:2], E.pt(s + w / 2, 1.5, 0)[:2]), Edge(E.pt(s + w / 2, 1.5, 0)[:2], E.pt(s + w / 2, -.4, 0)[:2])):
        n = round((z1 - z0) / 1.15); m = max(1, round(e.L / .95))
        for j in range(n):
            a, b = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n; e.quad(kit, 'shaft', 0, e.L, a, b, 0); e.quad(kit, 'frame', 0, e.L, b - .04, b + .04, .05, (2.2, 2.4, 2.5))
        for i in range(m + 1): e.quad(kit, 'frame', e.L * i / m - .04, e.L * i / m + .04, z0, z1, .05, (2.2, 2.4, 2.5))


def stair(kit, x, y, r, z0, nf, ztop, n=16):
    """Round glass stair with a white band at every floor."""
    for k in range(-1, nf):
        a = Z(k) + .6 if k >= 0 else z0; b = Z(k + 1) - .25
        for i in range(n):
            t0, t1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; e = Edge((x + r * math.cos(t0), y + r * math.sin(t0)), (x + r * math.cos(t1), y + r * math.sin(t1)))
            e.quad(kit, 'shaft', 0, e.L, a, b, 0); e.quad(kit, 'frame', -.04, .04, a, b, .04)
            for f in (.36, .7): e.quad(kit, 'frame', 0, e.L, a + (b - a) * f - .035, a + (b - a) * f + .035, .04)
        kit.cyl('plaster', x, y, b, b + .85, r + .28, n=n * 2, cap=True)
    kit.cyl('shaft', x, y, Z(nf) + .6, ztop, r, n=n, cap=False); kit.cyl('plaster', x, y, ztop, ztop + .3, r + .2, n=n * 2)


def drum(kit):
    top = Z(7); n = 24; A = lambda i: ENTRY + (i - .5) * 2 * math.pi / n * 1.0
    pt = lambda t, r: (C[0] + r * math.cos(t), C[1] + r * math.sin(t))
    dt = 2 * math.pi / n
    for i in range(n):
        t0, t1 = A(i), A(i + 1); mid = (t0 + t1) / 2
        if inside(pt(mid, R - .5), SLAB, WING): continue
        E = Edge(pt(t0, R), pt(t1, R)); B_ = Edge(pt(t0, R - 1.1), pt(t1, R - 1.1))
        for k in range(2, 7):
            z = Z(k)
            kit.face('plaster', [(*pt(t0, R + .35), z - .5), (*pt(t1, R + .35), z - .5), (*pt(t1, R + .35), z + .06), (*pt(t0, R + .35), z + .06)])
            kit.face('concrete', [(*pt(t0, R + .35), z + .06), (*pt(t1, R + .35), z + .06), (*pt(t1, R - 1.1), z + .06), (*pt(t0, R - 1.1), z + .06)], col=(.8, .8, .78))
            kit.face('plaster', [(*pt(t0, R - 1.1), z - .5), (*pt(t1, R - 1.1), z - .5), (*pt(t1, R + .35), z - .5), (*pt(t0, R + .35), z - .5)], col=(.85, .85, .84))
            B_.glass(kit, 0, B_.L, z, z + H - .5, 0, seed(E, i, k), k); B_.grid(kit, 0, B_.L, z, z + H - .5, .06, 4, (z + 2.2,), 'frame', .08)
            e = Edge(pt(t0, R + .25), pt(t1, R + .25)); e.rail(kit, .3, e.L - .3, z + .06, 0)
        for k in (0,):
            B_.glass(kit, 0, B_.L, P0, Z(2) - .5, 0, seed(E, i, 0), 0, (1.6, 1.4, 1.2)); B_.grid(kit, 0, B_.L, P0, Z(2) - .5, .06, 4, (P0 + 2.6, P0 + 4.4), 'frame', .07)
        for t in (t0,):
            x, y = pt(t, R + .1); kit.cyl('plaster', x, y, 0, top + .4, .46, n=12, cap=False, dz=H)
    x, y = pt(ENTRY + math.radians(35), R + .6); stair(kit, x, y, 2.9, 0, 7, top - .1)
    t = ENTRY + math.radians(46.5); e = Edge(pt(t - .07, R), pt(t + .07, R)); lift(kit, e, e.L / 2, 0, top + .2, 2.7)
    # pale wall and glass stair where the hall meets the south wing
    e = Edge(pt(math.radians(-93), R + .7), pt(math.radians(-83), R + .7)); e.box(kit, 'plaster', 0, e.L, 0, top, -2, 0)
    # copper-coloured roof with a sloping underside
    m = 20; ro, zo = 27.6, top + 1.5
    for i in range(m):
        a, b = i * 2 * math.pi / m, (i + 1) * 2 * math.pi / m
        lo = lambda t: (*pt(t, R - .6), top - .15); f0 = lambda t: (*pt(t, ro), zo); f1 = lambda t: (*pt(t, ro), zo + .45); up = lambda t: (*pt(t, R + 1.3), zo + .9)
        for u in range(2):
            c, d = a + (b - a) * u / 2, a + (b - a) * (u + 1) / 2
            q = lambda t, r, z: (*pt(t, r), z); p0, p1 = f0(a), f0(b); w = lambda s: tuple(p0[j] + (p1[j] - p0[j]) * s for j in range(3)); up_ = lambda s: (w(s)[0], w(s)[1], zo + .45)
            kit.face('copper', [lo(c), w(u / 2), w((u + 1) / 2), lo(d)][::-1], col=(.8, .8, .8) if (i + u) % 2 else (.86, .86, .86)); kit.face('copper', [w(u / 2), w((u + 1) / 2), up_((u + 1) / 2), up_(u / 2)])
        kit.face('copper', [f1(a), f1(b), up(b), up(a)], col=(1.1, 1.05, 1.02))
    kit.prism('plaster', Point(C).buffer(R + 1.6, 24).difference(Point(C).buffer(R + .9, 24)), zo + .5, zo + 1.7, bottom=False)
    kit.poly('tileroof', Point(C).buffer(R + 1, 24), zo + .75, cell=5, col=lambda q: (lambda v: (v, v, v))(random.uniform(.9, 1.08)))
    kit.prism('plaster', Point(C).buffer(R - 6, 24).difference(Point(C).buffer(R - 6.5, 24)), zo + .7, zo + 1.2, bottom=False)
    # faceted glass dome
    dome = [(7.0, 0), (6.6, 1.3), (5.2, 2.5), (3.0, 3.4), (.02, 3.8)]
    for (r0, z_0), (r1, z_1) in zip(dome, dome[1:]): kit.ring('dome', *C, zo + 1.1 + z_0, zo + 1.1 + z_1, r0, r1, 20)
    for i in range(20):
        t = i * math.pi / 10
        for (r0, z_0), (r1, z_1) in zip(dome, dome[1:]): kit.beam('whiteframe', (*pt(t, r0 + .03), zo + 1.13 + z_0), (*pt(t, r1 + .03), zo + 1.13 + z_1), .09, .09)
    for i in range(14):                                                # cooling units standing in a ring around it
        t = i * math.pi / 7 + .12; c, s = math.cos(t), math.sin(t); r = 9.4; o = (C[0] + c * r - s * -.85, C[1] + s * r + c * -.85, zo + .8)
        kit.obox('plaster', o, (-s * 1.7, c * 1.7, 0), (c * .9, s * .9, 0), (0, 0, 1.75), (.95, .95, .93))
        for k in (0, 1): kit.obox('dark', (o[0] - s * (.1 + k * .8) + c * .88, o[1] + c * (.1 + k * .8) + s * .88, o[2] + .2), (-s * .7, c * .7, 0), (c * .05, s * .05, 0), (0, 0, 1.3), (.2, .22, .23))


def entrance(kit):
    """Wide steps, stone cheeks and the hanging canopy."""
    E = Edge(*[(C[0] + (R + .5) * math.cos(t), C[1] + (R + .5) * math.sin(t)) for t in (ENTRY - .32, ENTRY + .32)]); m = 9
    for i in range(m):
        z = P0 * (m - i) / m; w = i * .62; g = .5 + i * .55; E.box(kit, 'marble', -g, E.L + g, 0, z, -2.5, 3.4 + w, (.93, .88, .80), 'nb')
    for s0, s1 in ((-2.6, -.6), (E.L + .6, E.L + 2.6)):
        for j in range(3): E.box(kit, 'copper', s0, s1, 0, 1.9 - j * .5, 1 + j * 1.9, 2.9 + j * 1.9, (1.0, .9, .85), 'b')
    z = Z(2) + .1; a, b = -1.6, E.L - 1.0
    E.box(kit, 'copper', a, b, z, z + .45, 5.6, 6.0, skip=''); E.box(kit, 'copper', a, b, z, z + .3, 1.0, 1.3, skip='')
    for i in range(10): s = a + (b - a) * i / 9; E.bar(kit, 'copper', (s, .8, z + .2), (s, 6, z + .2), .18, .3)
    kit.face('canopyglass', [E.pt(a, 6, z + .36), E.pt(b, 6, z + .36), E.pt(b, .9, z + .36), E.pt(a, .9, z + .36)])
    for i in range(4):
        s = a + 1.2 + (b - a - 2.4) * i / 3; E.bar(kit, 'copper', (s, 1.0, z + 3.6), (s, 5.6, z + .4), .16); E.bar(kit, 'copper', (s, 1.0, z - 3.4), (s, 4.8, z), .16); E.bar(kit, 'copper', (s, .9, z - 3.6), (s, .9, z + 3.8), .2)
    # doors
    e = Edge(*[(C[0] + (R - 1.0) * math.cos(t), C[1] + (R - 1.0) * math.sin(t)) for t in (ENTRY - .24, ENTRY + .24)])
    for s in (e.L * .28, e.L * .72): e.box(kit, 'whiteframe', s - 1.6, s + 1.6, P0, P0 + 3.0, .2, .6); e.quad(kit, 'warmlit', s - 1.4, s + 1.4, P0, P0 + 2.8, .65, (.35, .33, .3))


def back(kit):
    """Stair towers and service rooms behind the slab."""
    c = [S(27, WID), S(27, WID + 9), S(66, WID + 9), S(66, WID)]; h = Z(12)
    for e in (Edge(c[0], c[1]), Edge(c[1], c[2]), Edge(c[2], c[3]), Edge(c[3], S(64, WID))):
        if e.L > .5: windows(kit, e, P0, 12, H, 4.8, win=(.5, .4))
    for d in (31, 61):
        x, y = S(d, WID + 9); kit.cyl('plaster', x, y, 0, h + 3, 3.2, n=20, dz=H)
        for k in range(12): kit.cyl('shaft', x, y, Z(k) + 1, Z(k) + 2.4, 3.24, n=20, cap=False)


def annex(kit):
    """Low glass hall and outside steps at the north-east end."""
    E = Edge(S(-7.5, 6), S(-7.5, WID - 1)); o = Polygon([S(-7.5, 6), S(-7.5, WID - 1), S(0, WID - 1), S(0, 6)])
    for e in ring(o)[:]:
        if SLAB.buffer(.2).contains(Point(e.pt(e.L / 2, .1, 0)[:2])): continue
        curtain(kit, e, P0, Z(3), 3); e.box(kit, 'plaster', 0, e.L, Z(3) - .4, Z(3) + .2, -.2, .4, skip='')
        for s in (.2, e.L - .2): e.box(kit, 'plaster', s - .25, s + .25, 0, Z(3), -.3, .25)
        e.rail(kit, 0, e.L, Z(3) + .1, 0)
    kit.prism('concrete', o, 0, P0, (.72, .72, .7), bottom=False); kit.poly('concrete', o, Z(3), col=(.9, .88, .84))
    for i in range(8): E.box(kit, 'marble', 0, E.L, 0, P0 * (8 - i) / 8, 0, .6 + i * .5, (.95, .72, .62), 'nb')


def roofs(kit):
    r = random.Random(4); tone = lambda q: (lambda v: (v, v, v))(r.uniform(.86, 1.04))
    top = Z(NF); kit.poly('concrete', SLAB, top + .78, col=lambda q: tuple(c * r.uniform(.8, .95) for c in (1, .97, .9)), cell=6); parapet(kit, SLAB.buffer(.9, join_style='mitre'), top + .75, .9)
    E = Edge(S(LEN, 0), S(0, 0)); solar(kit, E, 4, 26, -18, -3.5, top + .78); solar(kit, E, 28, 60, -18, -3.5, top + .78)
    t = Z(WF); W = unary_union([WING.difference(SLAB), BLOCK]); kit.poly('concrete', W, t + .02, col=tone, cell=6); parapet(kit, WING.difference(SLAB), t, 1.0)
    chk = sbox(-126, -96, -119.5, -52); kit.poly('check', chk, t + .06)
    E = Edge((-138, -96), (-138, -46)); solar(kit, E, 3, 16, -11, -1, t); solar(kit, E, 20, 46, -11, -1, t)
    for x0, y0, x1, y1, h in ((-137, -60, -128, -52, 3.4), (-125, -50, -119.5, -42, 3.0)): kit.prism('plaster', sbox(x0, y0, x1, y1), t, t + h, dv=1.7, topmat='concrete')
    for dy in (0, 7):                                                       # tilted solar frames seen above the wing
        for j in range(3): kit.obox('solar', (-124.6 + j * 1.6, -49.5 + dy * .5, t + 3.6), (1.4, 0, 0), (0, 2.4, 1.5), (0, -.03, .05))
    b = Z(12); kit.poly('concrete', BACK, b, col=tone); parapet(kit, BACK, b, 1.0)
    for d, w0, w1, h in ((34, 3, 15, 3.6), (56, 10, 18, 3.0)): kit.prism('plaster', Polygon([S(d, w0), S(d, w1), S(d + 7, w1), S(d + 7, w0)]), top + .75, top + .75 + h, topmat='concrete', dv=1.8)
    x, y = S(20, 10); kit.beam('frame', (x, y, top), (x, y, top + 9), .1, .1)
    # swimming pool on the south side
    kit.prism('concrete', POOL.buffer(2.2).difference(POOL), 0, .6, bottom=False, topmat='check'); kit.poly('pool', POOL, .35)
    for i in range(1, 6): y = -114 + 2 * i; kit.poly('paint', sbox(-136, y - .1, -115, y + .1), .37, col=(.05, .14, .4))
    for x in (-138.6, -112.4): kit.box('plaster', x - .15, -116, .5, x + .15, -100.5, 2.2)
