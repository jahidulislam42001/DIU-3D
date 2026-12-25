"""Grounds, roads, water, woods and the villages around the campus. Same axes as campus.py."""
import json, math, os, random
import numpy as np
from mathutils import Vector
from shapely import prepare, contains_xy
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from kit import parts, lerp
from facade import *
import campus, tower

R = random.Random(11)
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'surroundings.json')))
pairs = lambda f: list(zip(f[::2], f[1::2]))
CENTRE = (40, 30)
FIELD = Polygon([(-73, -31), (4, -32.5), (-2, -145), (-82, -141)])
NORTH = Polygon([(-101, 100), (-68, 98), (-60, -8), (-76, -8), (-101, 22)])
GOLF = Polygon([(-116, -118), (-90, -118), (-88, -156), (-121, -156)])
GREEN = Point(-105.5, -141).buffer(1).buffer(8.5)
CAGE = sbox(-145, -157, -124, -120)
COURT = Polygon([(-15.5, -158.5), (.5, -159.5), (2, -191), (-14, -191)])
TURF = sbox(240, -225, 281, -193)
CANAL = LineString([(-262, 150), (-240, 187), (-202, 226), (-160, 247), (-123, 254), (13, 263), (90, 249), (145, 215), (212, 166), (268, 95), (292, 66)]).buffer(12.5, join_style='round')
POND = Polygon([(207, 60), (268, 45), (289, 10), (286, -8), (258, -24), (212, -20), (192, 6), (198, 48)]).buffer(-3).buffer(3)
PLAZA = Polygon([(-86, -152), (-1, -156), (-15, -160), (-15, -179), (-54, -186), (-78, -160)])
WORLD = Point(CENTRE).buffer(460, 48)
OWN = {**campus.SHAPES, 'tower': tower.FOOT, 'pool': tower.POOL.buffer(2.2)}
line = lambda pts, w: LineString(pts).buffer(w / 2, cap_style='flat', join_style='round')
RING = [(-85, -146), (-80.5, -31), (-78, -22), (-62, -24.5), (4, -26.5), (9, -34), (4.5, -146)]
LANES = unary_union([line(RING, 6), line([(-86, -20), (-60, -21), (9, -23), (34, -10.5)], 7), line([(9, -23), (12, -8), (24, 24), (29, 120), (38, 164), (45, 232)], 5.5), line([(-86, -20), (-100, 30), (-106, 100), (-96, 122), (-50, 126), (28, 122)], 6), line([(-255, 128), (-236, 170), (-198, 208), (-158, 229), (-122, 236), (13, 244), (84, 231), (136, 199), (199, 152), (252, 88), (270, 62)], 5.5),
                     line([(28, 100), (60, 94), (118, 70), (165, 78), (182, 40), (178, -20), (150, -62), (60, -60)], 4.5), line([(60, -60), (62, -100), (62, -160)], 5), line([(-150, -10), (-152, -80), (-147, -160)], 5), line([(28, 24), (60, 20), (66, -10), (70, -56)], 4), line([(7, -100), (12, -104), (34, -104)], 4)])
CHECK = Polygon([(15, -38), (37, -38), (37.6, -73), (27, -73), (12, -72), (11, -40)])
WOODS = []


def roads():
    main, lanes = [], []
    keep = unary_union([FIELD, NORTH, COURT, PLAZA.buffer(-3), *OWN.values()]).buffer(3)
    for c, f in DATA['roads']:
        l = LineString(pairs(f)); big = c in ('tertiary', 'trunk', 'unclassified'); w = dict(trunk=16, tertiary=8.5, unclassified=6).get(c, 4)
        l = l if big and c != 'unclassified' else l.difference(sbox(-150, -150, 70, 240))
        (main if big else lanes).append(l.buffer(w / 2, cap_style='round').difference(keep))
    return unary_union(main).buffer(0), unary_union(lanes).buffer(0)


ROADS, PATHS = roads()


def build(kit):
    kit.group = 'ground'
    own = unary_union(list(OWN.values())); water = unary_union([CANAL, POND] + [Polygon(pairs(f)).buffer(0) for f in DATA['water']]).difference(unary_union([own.buffer(4), ROADS]))
    bridge = line([(38, 238), (34, 275)], 4); near = sbox(-150, -200, 75, 60)
    white = unary_union([tower.FOOT.buffer(7), sbox(-86, -60, -76, -8)]).difference(FIELD)
    layers = [('grass', FIELD, 'mow'), ('grass', NORTH, 'mow'), ('grass', GREEN, 'green'), ('lawn', GOLF, 0), ('grass', CAGE, 0), ('turf', TURF, 0), ('court', COURT, 0), ('check', CHECK, 1), ('redpavers', PLAZA, 1),
              ('pavers', LANES, 1), ('pavers', white, 1), ('asphalt', ROADS, 1), ('water', water, 0), ('soil', PATHS, 0), ('soil', unary_union([sbox(88, -112, 112, -70), Polygon([(120, 196), (160, 190), (205, 150), (190, 120), (150, 165)]), Polygon([(-194, 40), (-140, 45), (-138, 172), (-192, 170)]), Polygon([(22, 150), (34, 150), (30, 108), (22, 108)])]), 0),
              ('lawn', sbox(-160, -200, 120, 240).difference(sbox(75, -200, 130, -20)), 0)]
    crops = []                                                               # vegetable plots, as seen from the air
    for (x, y, w, l) in [(-195, -20, 34, 52), (-190, -95, 26, 60), (-240, -60, 40, 70), (-300, 10, 60, 60), (150, -240, 80, 60), (340, -60, 60, 90), (360, 60, 70, 70), (-250, 250, 70, 60), (330, 150, 60, 60), (120, 300, 70, 60), (150, -330, 60, 70), (-60, -300, 50, 50), (-330, -130, 60, 60), (230, 270, 90, 60), (380, -170, 60, 70), (-160, 320, 80, 50), (30, 330, 60, 50)]:
        for i in range(int(w // 9)): crops.append((sbox(x + i * 9, y, x + i * 9 + 8.2, y + l), R.uniform(.75, 1.2)))
    done = unary_union([p for n, p in OWN.items() if n not in ('pool',)]).buffer(-.2)
    for mat, poly, kind in layers:
        q = poly.intersection(Point(CENTRE).buffer(1250)).difference(done).buffer(0); done = unary_union([done, poly]).buffer(0)
        if mat == 'water': kit.poly('water', q, -.55, cell=90); banks(kit, q); continue
        if kind == 'mow':
            x0, y0, x1, y1 = q.bounds; i = 0; y = y0
            while y < y1: c = (1.06, 1.08, 1.0) if i % 2 else (.92, .97, .90); kit.poly('grass', q.intersection(sbox(x0, y, x1, y + 6)), 0, col=c, cell=16); y += 6; i += 1
            continue
        if mat in ('turf', 'court'): kit.poly('paint', q, 0, col=(.10, .30, .10) if mat == 'turf' else (.10, .36, .30), cell=8); continue
        tone = (lambda z: (lambda v: (v, v, v))(R.uniform(.93, 1.05))) if mat in ('pavers', 'redpavers', 'check') else (1.12, 1.16, 1.0) if kind == 'green' else (1, 1, 1)
        a = q.intersection(near); kit.poly(mat, a, 0, col=tone, cell=4 if kind else 9); kit.poly(mat, q.difference(near), 0, col=tone, cell=60 if mat in ('lawn', 'asphalt', 'soil') else 0)
    CROPS.clear()
    for p, v in crops:
        q = p.difference(done); CROPS.append(q); done = unary_union([done, q])
        kit.poly('farm', q, 0, col=(v, v * 1.02, v * .9))
    kit.poly('scrub', WORLD.difference(done), 0, cell=60, col=lambda q: (lambda v: (v, v, v * .95))(R.uniform(.9, 1.15)))
    ringp = Point(CENTRE).buffer(1500, 32).difference(unary_union([WORLD, water, ROADS, PATHS.intersection(Point(CENTRE).buffer(700))])); kit.poly('far', ringp, -.03, col=lambda q: (lambda v: (v, v * 1.02, v * .85))(R.uniform(.95, 1.35)), cell=130)
    markings(kit); fences(kit); furniture(kit); villages(kit)


CROPS = []


def banks(kit, q):
    """Grass slopes down to the water."""
    for p in parts(q):
        if p.distance(Point(CENTRE)) > 430: continue
        for r in [p.exterior, *p.interiors]:
            c = list(r.coords); c = c if r.is_ccw == (r is p.exterior) else c[::-1]
            for a, b in zip(c, c[1:]):
                L = math.dist(a, b)
                if L < .05: continue
                n = (-(b[1] - a[1]) / L * 1.6, (b[0] - a[0]) / L * 1.6); kit.face('lawn', [(*a, 0), (a[0] + n[0], a[1] + n[1], -.56), (b[0] + n[0], b[1] + n[1], -.56), (*b, 0)], col=(.8, .8, .7))
                kit.face('lawn', [(*a, 0), (*b, 0), (b[0] + n[0], b[1] + n[1], -.56), (a[0] + n[0], a[1] + n[1], -.56)], col=(.8, .8, .7))


def stroke(kit, pts, w=.13, z=.025, mat='line', col=(1, 1, 1)): kit.poly(mat, LineString(pts).buffer(w / 2, cap_style='square', join_style='mitre'), z, col=col)


def goal(kit, x, y, d, w=3.66):
    for s in (-w, w): kit.beam('whiteframe', (x + s, y, 0), (x + s, y, 2.44), .12, .12); kit.beam('whiteframe', (x + s, y, 2.4), (x + s, y - 1.8 * d, 0), .06, .06)
    kit.beam('whiteframe', (x - w - .06, y, 2.44), (x + w + .06, y, 2.44), .12, .12); kit.beam('whiteframe', (x - w, y - 1.8 * d, .04), (x + w, y - 1.8 * d, .04), .06, .06)


def pitch(kit, x0, x1, y0, y1, box=(20, 16.5), small=(9, 5.5), rad=9.15, col=(1, 1, 1), goals=True, gw=3.66):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; stroke(kit, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], col=col); stroke(kit, [(x0, cy), (x1, cy)], col=col)
    kit.poly('line', Point(cx, cy).buffer(rad).difference(Point(cx, cy).buffer(rad - .13)), .025, col=col)
    for y, d in ((y0, 1), (y1, -1)):
        for w, l in (box, small): stroke(kit, [(cx - w, y), (cx - w, y + l * d), (cx + w, y + l * d), (cx + w, y)], col=col)
        if goals: goal(kit, cx, y, d, gw)


def markings(kit):
    pitch(kit, -69, 1, -139, -37, col=(.62, .70, .58))
    for cx, a, b in ((-41.5, -100, -72), (-83, 26, 62)):                     # cricket wickets
        kit.poly('soil', sbox(cx - 1.6, a, cx + 1.6, b), .018, col=(1.05, 1.02, .95)); ym = (a + b) / 2
        for y in (ym - 10.06, ym + 10.06):
            stroke(kit, [(cx - 1.4, y), (cx + 1.4, y)], .07, .035)
            for s in (-.11, 0, .11): kit.beam('whiteframe', (cx + s, y, 0), (cx + s, y, .72), .05, .05)
    pitch(kit, 242, 279, -224, -194, (8, 6), (4, 3), 4, gw=1.8)
    # basketball: green surround, red keys, blue circles
    a, b = (-6.8, -161.5), (-6.0, -188.5); cx = -6.5
    kit.poly('paint', sbox(-13, -189, .2, -161).intersection(COURT), .02, col=(.12, .40, .34))
    for y, d in ((-162, -1), (-188, 1)):
        kit.poly('paint', sbox(cx - 2.45, min(y, y + 5.8 * d), cx + 2.45, max(y, y + 5.8 * d)), .03, col=(.50, .10, .08)); kit.poly('paint', Point(cx, y + 5.8 * d).buffer(1.8), .035, col=(.05, .22, .50))
        stroke(kit, [(cx - 2.45, y), (cx - 2.45, y + 5.8 * d), (cx + 2.45, y + 5.8 * d), (cx + 2.45, y)], .08, .045); arc = Point(cx, y + 1.5 * d).buffer(6.7).difference(Point(cx, y + 1.5 * d).buffer(6.62)).intersection(sbox(-13, min(y, y + 14 * d), .2, max(y, y + 14 * d))); kit.poly('line', arc, .045)
        kit.beam('steel', (cx, y - 1.4 * d, 0), (cx, y - 1.4 * d, 3.1), .18, .18); kit.beam('steel', (cx, y - 1.4 * d, 3.1), (cx, y + .6 * d, 3.4), .12, .12); kit.box('plaster', cx - .9, y + .6 * d - .03, 2.9, cx + .9, y + .6 * d + .03, 3.95)
        for i in range(10): t, u = i * math.pi / 5, (i + 1) * math.pi / 5; kit.beam('signred', (cx + .23 * math.cos(t), y + .9 * d + .23 * math.sin(t), 3.05), (cx + .23 * math.cos(u), y + .9 * d + .23 * math.sin(u), 3.05), .03, .03)
    stroke(kit, [(-13, -161), (.2, -161), (.2, -189), (-13, -189), (-13, -161)], .08, .045); stroke(kit, [(-13, -175), (.2, -175)], .08, .045); kit.poly('line', Point(cx, -175).buffer(1.8).difference(Point(cx, -175).buffer(1.72)), .045)
    # painted alpona on the paths beside the playground
    r = random.Random(3)
    for i in range(34):
        t = i / 33; x, y = lerp((-81, -36), (-85, -140), t) if i % 2 else lerp((-60, -21.5), (4, -23.4), t); c = r.choice([(.80, .22, .12), (.10, .30, .58), (.86, .62, .12), (.90, .88, .82), (.12, .45, .30)])
        for j in range(6): a = j * math.pi / 3 + i; q = Point(x + math.cos(a) * .85, y + math.sin(a) * .85).buffer(.42, 4); kit.poly('paint', q, .03, col=c)
        kit.poly('paint', Point(x, y).buffer(.45, 5), .032, col=(.92, .9, .84))
    # centre line on the public road
    for c, f in DATA['roads']:
        if c != 'tertiary': continue
        l = LineString(pairs(f))
        if l.distance(Point(CENTRE)) > 420: continue
        for d in np.arange(0, l.length - 3, 8): p, q = l.interpolate(d), l.interpolate(d + 3); stroke(kit, [(p.x, p.y), (q.x, q.y)], .13, .03, 'paint', (.88, .86, .80))


def fence(kit, pts, h=1.9, mat='whiteframe', step=2.6, bars=.36, base=.45, post='plaster'):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); E = Edge(a, b); m = max(1, int(L / step)); E.box(kit, 'plaster', 0, L, 0, base, -.12, .12, (.85, .83, .8), skip='b')
        for z in (base + .25, h): E.bar(kit, mat, (0, 0, z), (L, 0, z), .05)
        for i in range(m + 1): s = L * i / m; E.box(kit, post, s - .13, s + .13, 0, h + .2, -.13, .13, (.8, .8, .78), skip='b')
        if bars:
            for i in range(int(L / bars)): s = (i + .5) * bars; E.quad(kit, mat, s - .02, s + .02, base, h, 0); kit.face(mat, [E.pt(s + .02, 0, base), E.pt(s - .02, 0, base), E.pt(s - .02, 0, h), E.pt(s + .02, 0, h)])


def fences(kit):
    fence(kit, [(10.6, -40), (10.6, -72)]); fence(kit, [(10.0, -102), (8.4, -152)], bars=0)
    fence(kit, [(-14.5, -194), (3.5, -194), (10, -196)], bars=0); fence(kit, [(-146, -159.5), (-122, -160), (-94, -166)], h=2.2, bars=0, step=4)
    # golf practice cage: tall poles and netting
    x0, y0, x1, y1 = CAGE.bounds
    for x in np.linspace(x0, x1, 4):
        for y in np.linspace(y0, y1, 6):
            if x in (x0, x1) or y in (y0, y1): kit.beam('steel', (x, y, 0), (x, y, 11), .16, .16)
    for z in np.arange(1, 11.1, 2.5):
        for a, b in (((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (x1, y1))): kit.beam('net', (*a, z), (*b, z), .03, .03)
    kit.box('tileroof', x0, y0 - 4, 3.2, x1 + 3, y0 + .5, 3.4); [kit.beam('steel', (x, y0 - 3.6, 0), (x, y0 - 3.6, 3.2), .12, .12) for x in np.linspace(x0, x1 + 3, 7)]
    # boundary wall along the public road and the gate posts
    for a, b in (((-15, -196), (12, -200)), ((14, -200), (42, -228))): E = Edge(a, b); E.box(kit, 'plaster', 0, E.L, 0, 2.2, -.12, .12, (.95, .94, .9), skip='b')


def furniture(kit):
    # street lamps on the campus lanes
    for l in ([(-86.5, -34), (-89, -146)], [(9.6, -36), (6.2, -146)], [(-56, -18), (6, -18.5)], [(32.5, 30), (33, 118)], [(-60, 100), (-57, 0)], [(-122, 232), (84, 226)], [(-198, 203), (-122, 232)], [(84, 226), (248, 83)]):
        g = LineString(l); n = max(2, round(g.length / 24))
        for i in range(n):
            p = g.interpolate((i + .5) / n, True); LAMPS.append((round(p.x, 1), round(p.y, 1))); kit.cyl('frame', p.x, p.y, 0, 6.2, .08, .05, n=6, cap=False); kit.box('frame', p.x - .5, p.y - .12, 6.15, p.x + .5, p.y + .12, 6.28); kit.box('lamp', p.x - .45, p.y - .1, 6.05, p.x + .45, p.y + .1, 6.16)
    # benches around the playground, round tree seats by the academic building
    for i in range(12):
        t = (i + .5) / 12; x, y = lerp((-77.6, -36), (-83, -136), t); kit.box('plaster', x - .25, y - 1, .38, x + .25, y + 1, .5); [kit.box('plaster', x - .2, y + s - .1, 0, x + .2, y + s + .1, .38) for s in (-.7, .7)]
    for x, y in ((17, -50), (29, -46), (24, -62), (33, -58)): kit.cyl('brick', x, y, 0, .5, 1.6, n=14, cap=False); kit.cyl('soil', x, y, .5, .501, 1.6, n=14); kit.ring('plaster', x, y, .5, .56, 1.75, 1.4, 14)
    # little gazebos along the lake and the garden pavilions called Bonomaya
    for x, y, r, c in [(-150, 226, 2.4, (.35, .22, .16)), (-60, 236, 2.4, (.35, .22, .16)), (60, 232, 2.4, (.35, .22, .16)), (170, 170, 2.4, (.35, .22, .16)), (44, 62, 5, (.62, .16, .13)), (182, 86, 5, (.80, .70, .52)), (-20, 60, 3, (.20, .42, .30))]:
        for i in range(6): a = i * math.pi / 3; kit.beam('slats', (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), 0), (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), 2.6), .14, .14)
        kit.ring('metalroof', x, y, 2.6, 4.0, r * 1.2, .05, 6, c); kit.cyl('pavers', x, y, 0, .15, r, n=12)
        for i in range(6): a = (i + .5) * math.pi / 3; kit.cyl('plaster', x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), .15, .55, .28, n=7)
    # steps down to the lake, boats and the footbridge
    for i in range(5): kit.box('marble', -30 - i * .1, 247.5 + i * .55, -.55, -16 + i * .1, 248.6 + i * .55, -.02 - i * .1, skip='b')
    for x, y, a, c in [(-10, 256, .2, (.75, .08, .06)), (2, 258, -.1, (.05, .45, .30)), (70, 250, .3, (.80, .10, .08)), (180, 188, .8, (.9, .65, .1)), (235, 6, 1.2, (.10, .30, .62)), (-168, 243, .4, (.75, .1, .08))]: boat(kit, x, y, a, c)
    a, b = (37, 246), (34, 276); E = Edge(a, b); E.box(kit, 'concrete', -2, E.L + 2, .9, 1.2, -1.6, 1.6, skip='')
    for w in (-1.5, 1.5): E.bar(kit, 'signred', (-2, w, 2.1), (E.L + 2, w, 2.1), .08); [E.bar(kit, 'signred', (s, w, 1.2), (s, w, 2.1), .06) for s in np.linspace(-2, E.L + 2, 14)]
    for s in (8, 16, 24): E.box(kit, 'concrete', s - .3, s + .3, -.6, .9, -1.4, 1.4, skip='')
    for s, d in ((-2, -1), (E.L + 2, 1)): kit.face('concrete', [E.pt(s, 1.6, 1.2), E.pt(s, -1.6, 1.2), E.pt(s + 5 * d, -1.6, 0), E.pt(s + 5 * d, 1.6, 0)][::d])
    # flags in front of the gate
    for i, c in enumerate([(.02, .30, .16), (.85, .85, .85), (.03, .22, .62)]):
        x, y = -52 + i * 3, -154.6 - i * .4; kit.cyl('steel', x, y, 0, 9, .05, n=6); kit.face('metalroof', [(x, y, 7.4), (x + 2.2, y + .3, 7.3), (x + 2.2, y + .3, 8.7), (x, y, 8.8)], col=c); kit.face('metalroof', [(x, y, 8.8), (x + 2.2, y + .3, 8.7), (x + 2.2, y + .3, 7.3), (x, y, 7.4)], col=c)


LAMPS = []


def boat(kit, x, y, a, c):
    ca, sa = math.cos(a), math.sin(a); f = lambda u, v, z: (x + u * ca - v * sa, y + u * sa + v * ca, z - .5)
    o = [(-2.4, -.6), (1.6, -.7), (2.9, 0), (1.6, .7), (-2.4, .6)]
    for p, q in zip(o, o[1:] + o[:1]): kit.face('metalroof', [f(p[0] * .85, p[1] * .7, 0), f(q[0] * .85, q[1] * .7, 0), f(*q, .55), f(*p, .55)], col=c)
    kit.face('metalroof', [f(*p, .42) for p in o], col=(.55, .42, .30)); [kit.face('metalroof', [f(u, -.6, .55), f(u + .4, -.6, .55), f(u + .4, .6, .55), f(u, .6, .55)], col=(.8, .7, .5)) for u in (-1.6, -.2, 1.0)]


def villages(kit):
    """Houses and shops from open map data. Heights are estimated from the plan size."""
    own = unary_union(list(OWN.values())).buffer(5); keep = unary_union([own, FIELD, NORTH, GOLF, CAGE, COURT, PLAZA, LANES, TURF, ROADS.buffer(-1.5), CANAL, POND, CHECK]); prepare(keep)
    r = random.Random(5)
    for f, nf in DATA['buildings']:
        P = Polygon(pairs(f)).buffer(0)
        if P.is_empty or P.geom_type != 'Polygon' or keep.intersects(P): continue
        d = P.centroid.distance(Point(CENTRE)); A = P.area; kit.group = 'village' if d < 430 else 'city'
        inner = sbox(-160, -198, 125, 236).contains(P)
        if inner and P.distance(tower.FOOT) < 22: continue
        n = 1 if inner else min(nf, 12) if nf else r.choices([1, 2, 3, 4, 6], [9, 3, 0, 0, 0] if A < 130 else [6, 3, 2, 1, .4] if A < 260 else [3, 2, 2, 2, 2])[0]
        HOUSES.append(P)
        c = r.choice([(.86, .83, .77), (.74, .66, .58), (.80, .82, .82), (.88, .80, .66), (.66, .50, .42), (.78, .84, .80)]); h = n * 3.1 + .3
        for E in ring(P):
            m = max(1, round(E.L / 3.4)); kit.face('citywall', [E.pt(0, 0, 0), E.pt(E.L, 0, 0), E.pt(E.L, 0, h), E.pt(0, 0, h)], [(0, 0), (m, 0), (m, n), (0, n)], c)
        if n == 1 and A < 260 and d < 430 and r.random() < .75:
            campus.pitched(kit, P, h, 1.1, r.choice([(.45, .42, .40), (.52, .30, .22), (.50, .55, .58), (.38, .46, .52)]), .4)
        else: kit.poly('paint', P, h, col=r.choice([(.52, .50, .46), (.60, .57, .52), (.46, .44, .42)]))
        if n > 2 and d < 430: x, y = P.representative_point().coords[0]; kit.cyl('dark', x, y, h, h + 1.6, .7, n=8, col=(.07, .07, .08))


HOUSES = []


def trees():
    """(kind, x, y, scale, turn). Rows and gardens on the campus, then the woods around it."""
    r = random.Random(21); T = []; add = lambda k, x, y, s=1, z=0: T.append((k, round(x, 2), round(y, 2), round(s, 2), round(r.random() * 6.28, 2), z))
    row = lambda k, a, b, step, s=1, j=.3: [add(k, *(c + r.uniform(-j, j) for c in lerp(a, b, i / max(1, int(math.dist(a, b) / step)))), s * r.uniform(.88, 1.12)) for i in range(int(math.dist(a, b) / step) + 1)]
    for i in range(8): x, y = lerp((-79, -149.4), (-6, -153), (i + .5) / 8); add('round', x, y, .6)
    row('ball', (-77.4, -34), (-82.4, -138), 5.2, .75, .1); row('ball', (6, -36), (.6, -143), 4.6, .8, .1); row('ball', (-70, -28.6), (3, -30), 5.2, .75, .1)
    row('round', (13.5, -41), (13.2, -70), 6.5, .85); row('round', (14, -104), (12.5, -150), 6, .95); row('round', (21, -105), (24, -158), 7.5, 1.0); row('rain', (33, -108), (35, -160), 11, .8)
    row('palm', (26, -40), (34, -70), 7, .75); row('palm', (-88, -118), (-90, -140), 6, .8); row('palm', (-137, -118), (-114, -118), 5, .7); row('palm', (-150, 233), (84, 232), 14, .8)
    for x, y in ((-83.0, -45.5), (-81.6, -57), (-89.5, -66), (-79, -13)): add('palm', x, y, .72)
    for x, y, s in ((17, -50, .9), (29, -46, .8), (24, -62, .9), (33, -58, .75)): add('round', x, y, s, .4)
    # shady grove called Kathal Tola, between the tower and the playground
    G = Polygon([(-111, -66), (-91, -66), (-90, -116), (-110, -114)]); n = 0
    while n < 26:
        x, y = r.uniform(-111, -88), r.uniform(-116, -64)
        if G.contains(Point(x, y)) and all(math.hypot(x - t[1], y - t[2]) > 4.2 for t in T[-n:] if n): add('rain' if n % 3 == 0 else 'round', x, y, r.uniform(.7, 1.0)); n += 1
    row('rain', (-91.5, -120), (-93.5, -156), 9, .85); row('round', (-120, -120), (-121, -156), 7, .9); [add('flame', x, y, .8) for x, y in ((-68, -178), (-60, -184))]; row('flame', (-79, -174), (-92, -170), 8, .7)
    for x, y in ((-52, -157), (-33, -160), (-60, -161), (-26, -163), (-34, -176), (-55, -176)): add('palm', x, y, .6); add('bush', x + 1.5, y + .5, 1.2); add('bush', x - 1.2, y - .8, 1.0)
    row('round', (-104, 20), (-103, 100), 7, .95); row('round', (-64, 98), (-57, 4), 6.5, 1.0); row('round', (24, 30), (25.5, 98), 8, .95); row('slim', (-118, 240), (86, 235), 12, .9); row('slim', (90, 226), (258, 84), 12, .9)
    for i in range(70): add('bush', *r.choice([(r.uniform(-108, -92), r.uniform(-60, -112)), (r.uniform(-56, -28), r.uniform(-154.5, -158)), (r.uniform(11.4, 12.4), r.uniform(-40, -70)), (r.uniform(35, 60), r.uniform(30, 90)), (r.uniform(-60, -10), r.uniform(-184, -190))]), r.uniform(.8, 1.4))
    # woods: dense planting everywhere that is not built, farmed or water
    crop = unary_union(CROPS); water = unary_union([CANAL, POND] + [Polygon(pairs(f)).buffer(0) for f in DATA['water']])
    pit = unary_union([sbox(88, -112, 112, -70), Polygon([(-194, 40), (-140, 45), (-138, 172), (-192, 170)]), Polygon([(120, 196), (160, 190), (205, 150), (190, 120), (150, 165)]), tower.FOOT.buffer(6)])
    block = unary_union([unary_union(list(OWN.values())).buffer(4.5), unary_union([h.buffer(2.6) for h in HOUSES]), FIELD.buffer(5), NORTH.buffer(3), GOLF, CAGE.buffer(2), COURT.buffer(2), PLAZA.buffer(1), TURF.buffer(2), LANES.buffer(1.8), ROADS.buffer(2.2), PATHS.buffer(1.6), CHECK, crop, water.buffer(2.2), pit])
    prepare(block); wave = lambda x, y: .5 + .5 * math.sin(x * .021 + 1.3 * math.sin(y * .017)) * math.cos(y * .024 + 1.1 * math.sin(x * .013))
    taken = {}; near = 0
    def free(x, y, d):
        i, j = int(x // 6), int(y // 6)
        return all(math.hypot(x - a, y - b) > d for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in taken.get((i + u, j + v), ()))
    for t in T: taken.setdefault((int(t[1] // 6), int(t[2] // 6)), []).append((t[1], t[2]))
    for i in range(60000):
        a, q = r.random() * 6.2832, math.sqrt(r.random()) * 600; x, y = CENTRE[0] + math.cos(a) * q, CENTRE[1] + math.sin(a) * q; inner = -150 < x < 125 and -200 < y < 235
        if (wave(x, y) < .26 and not inner) or r.random() < q / 900 or contains_xy(block, x, y) or not free(x, y, 5.0 if inner else 5.7): continue
        taken.setdefault((int(x // 6), int(y // 6)), []).append((x, y)); close = -112 < x < 62 and -196 < y < 20; bank = -170 < x < 70 and 205 < y < 300
        add(r.choices(['round', 'rain', 'slim', 'palm', 'flame'], [6, 2, 2, 1.4, .6])[0] if bank or close and near < 150 else r.choice(['wooda', 'wooda', 'woodb']) if r.random() > (.12 if inner else .015) else 'palm', x, y, r.uniform(.75, 1.25) * (.85 if close else 1)); near += close
    return T


def vehicles():
    r = random.Random(3); C = [(.85, .86, .88), (.08, .08, .10), (.45, .06, .05), (.12, .20, .36), (.75, .68, .52)]; V = []
    for i in range(9): V.append(('bus', 92 + (i % 5) * 3.6, -80 - (i // 5) * 13, math.pi / 2, (.05, .20, .52) if i % 2 else (.80, .82, .84)))
    for i in range(12): V.append(('car', -98 + (i % 6) * 0 - (i % 2) * 5, 104 + i * 2.6 - 6, 0, r.choice(C)))
    V = [v for v in V if not (v[0] == 'car')] + [('car', -112 - (i % 2) * 6, 108 + (i // 2) * 2.7, 0, r.choice(C)) for i in range(12)]
    return V + [('shuttle', 7.4, -58, math.pi / 2, (.04, .12, .50)), ('shuttle', -30, -22.4, 0, (.04, .12, .50))]
