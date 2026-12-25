"""Trees and vehicles. Each is one mesh that is placed many times."""
import math, random
from mathutils import Vector
from kit import Kit


def tree(kind):
    k = Kit(); k.group = kind; r = random.Random(sum(map(ord, kind)))
    cards = []                                                    # (centre, size, tint)
    trunk = dict(rain=(3.4, .30), round=(2.6, .24), slim=(2.0, .16), flame=(3.0, .28), palm=(7.5, .20), tier=(8.5, .16), blob=(2.5, .3))[kind]
    bark = (.42, .34, .27) if kind != 'palm' else (.52, .47, .40)
    k.cyl('bark', 0, 0, 0, trunk[0], trunk[1], trunk[1] * .7, n=7, col=bark, cap=False)
    def limb(a, b, w): k.beam('bark', a, b, w, w, bark)
    if kind in ('rain', 'flame'):
        c0 = Vector((0, 0, 6.2)); R, Hh = 6.4, 2.5
        for i in range(6):
            a = i * 1.05 + .3; limb((0, 0, trunk[0] - .2), (math.cos(a) * 3.4, math.sin(a) * 3.4, 5.9), .17)
        for i in range(40):
            a = i * 2.39996; q = math.sqrt((i + .5) / 40); z = 5.6 + Hh * math.sqrt(max(0, 1 - q * q)) * r.uniform(.55, 1.1) + r.uniform(-.3, .3)
            red = kind == 'flame' and r.random() < .5
            cards.append((Vector((math.cos(a) * q * R, math.sin(a) * q * R, z)), r.uniform(3.0, 4.2), (1, 1, 1.001) if red else (1, 1, 1)))
    elif kind in ('round', 'slim'):
        R, Hh, zc, m = (3.1, 3.5, 5.6, 34) if kind == 'round' else (1.5, 4.0, 6.0, 30)
        c0 = Vector((0, 0, zc - 1))
        for i in range(3): a = i * 2.1; limb((0, 0, trunk[0] - .3), (math.cos(a) * R * .5, math.sin(a) * R * .5, zc), .13)
        for i in range(m):
            t = 1 - 2 * (i + .5) / m; a = i * 2.39996; q = math.sqrt(1 - t * t); f = r.uniform(.72, 1.0)
            cards.append((Vector((math.cos(a) * q * R * f, math.sin(a) * q * R * f, zc + t * Hh * f)), r.uniform(2.6, 3.6) * (1 if kind == 'round' else .72), (1, 1, 1)))
    elif kind == 'blob':
        c0 = Vector((0, 0, 3.6))
        for i in range(13):
            t = 1 - 1.5 * (i + .5) / 13; a = i * 2.39996; q = math.sqrt(max(0, 1 - t * t)); cards.append((Vector((math.cos(a) * q * 2.9, math.sin(a) * q * 2.9, 5 + t * 3.2)), 5.0, (.92, .95, .9)))
    elif kind == 'tier':
        c0 = Vector((0, 0, 2))
        for j, (z, R) in enumerate([(3.0, 4.2), (4.6, 3.5), (6.2, 2.7), (7.6, 1.8), (8.7, .8)]):
            for i in range(max(3, int(R * 3.2))): a = i * 2.39996 + j; q = math.sqrt((i + .6) / max(3, int(R * 3.2))); cards.append((Vector((math.cos(a) * q * R, math.sin(a) * q * R, z + r.uniform(-.1, .1))), 2.1, (.9, .95, .85)))
    norm = []                                                      # soft normals that point away from the crown's centre
    for c, s, col in cards:
        d = (c - c0).normalized(); d = (d + Vector((r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(-.2, .7)))).normalized()
        red = col[2] > 1
        if kind == 'tier': d = Vector((r.uniform(-.25, .25), r.uniform(-.25, .25), 1)).normalized()
        a = d.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > .01 else Vector((1, 0, 0)); b = a.cross(d); t = r.random() * 6.28
        u = (a * math.cos(t) + b * math.sin(t)) * s / 2; v = (b * math.cos(t) - a * math.sin(t)) * s / 2
        bend = d * s * .16; pts = [c - u - v - bend, c + u - v - bend, c + u + v - bend, c - u + v - bend]
        zs = [p[2] for p, _, _ in cards]; sh = .62 + .46 * (c.z - min(zs)) / (max(zs) - min(zs) + .01)      # darker underneath
        col = tuple(x * sh for x in col); uv = [(.01, .51), (.49, .51), (.49, .99), (.01, .99)]; mid = c + d * s * .06
        for i in range(4):
            j = (i + 1) % 4; tri = [pts[i], pts[j], mid]; k.face('bloom' if red else 'leaves', [tuple(p) for p in tri], [uv[i], uv[j], (.25, .75)], col); norm += [((p - c0).normalized() + Vector((0, 0, .25))).normalized() for p in tri]
    if kind == 'palm':
        for i in range(15):
            a = i * 2.39996; el = .95 - i * .085; prev = Vector((0, 0, 7.4)); w = 1.0
            for j in range(4):
                e = el - j * .42; nx = prev + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * .95; s = Vector((-math.sin(a), math.cos(a), 0)) * .62
                v0, v1 = .02 + j * .115, .02 + (j + 1) * .115
                k.face('leaves', [tuple(prev - s), tuple(prev + s), tuple(nx + s), tuple(nx - s)], [(.03, v0), (.47, v0), (.47, v1), (.03, v1)], (1.05, 1.05, .9)); norm += [Vector((0, 0, 1))] * 4; prev = nx
    return k, norm


def lump(kind):
    """Far tree or clipped bush: a closed, bumpy crown without transparent leaves, cheap enough for thousands of copies."""
    k = Kit(); k.group = kind; r = random.Random(len(kind) * 7 + ord(kind[-1])); g = (1 + 5 ** .5) / 2
    V = [Vector(v).normalized() for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    parts = dict(wooda=[((0, 0, 5.4), (3.6, 3.4, 3.4)), ((2.3, 1.2, 4.6), (2.3, 2.2, 2.2)), ((-1.6, -1.9, 6.4), (2.2, 2.3, 2.1))], woodb=[((0, 0, 6.2), (2.7, 2.6, 4.2)), ((1.3, -1.2, 4.6), (2.0, 2.1, 2.4))],
                 far=[((0, 0, 5.2), (3.6, 3.4, 3.9)), ((1.9, 1.1, 3.9), (2.4, 2.3, 2.7))], ball=[((0, 0, 1.0), (1.0, 1.0, .98))], topiary=[((0, 0, 3.0), (1.75, 1.75, 1.55))], bush=[((0, 0, .5), (.95, .85, .62))])[kind]
    norm = []; fine = kind in ('ball', 'topiary')
    if kind in ('wooda', 'woodb', 'topiary'): k.cyl('bark', 0, 0, 0, 3 if kind != 'topiary' else 1.8, .22 if kind != 'topiary' else .12, .16 if kind != 'topiary' else .1, n=5, col=(.36, .29, .22), cap=False); norm += [None] * 20
    for c, R in parts:
        W = {}
        def vert(v):
            key = tuple(round(x, 4) for x in v)
            if key not in W: f = r.uniform(.97, 1.03) if fine else r.uniform(.82, 1.14); W[key] = (Vector(c) + Vector((v.x * R[0] * f, v.y * R[1] * f, v.z * R[2] * f)), v)
            return W[key]
        for a, b, d in F:
            a, b, d = V[a], V[b], V[d]; ab, bd, da = (a + b).normalized(), (b + d).normalized(), (d + a).normalized()
            for t in (((a, ab, da), (b, bd, ab), (d, da, bd), (ab, bd, da)) if kind not in ('bush', 'far') else ((a, b, d),)):
                q = [vert(v) for v in t]; m = sum((v.z for _, v in q)) / 3; sh = .74 + .34 * m; pts = [tuple(p) for p, _ in q]; u0 = r.random()
                n = sum((v for _, v in q), Vector()).normalized(); h = Vector((-n.y, n.x, 0)); h = h.normalized() if h.length > .1 else Vector((1, 0, 0)); w = n.cross(h)
                k.face('canopy', pts, [(Vector(p).dot(h) / 5 + u0, Vector(p).dot(w) / 5) for p in pts], (sh, sh, sh)); norm += [(v + Vector((0, 0, .25))).normalized() for _, v in q]
    return k, norm


def vehicle(kind):
    k = Kit(); k.group = kind; W = (1, 1, 1)
    if kind == 'shuttle':                                                   # the open campus shuttle seen in the photos
        k.box('tint', -2.1, -.75, .3, 2.1, .75, .85, W); k.box('plaster', -2.0, -.8, 1.95, 2.1, .8, 2.05); k.box('tint', -2.0, -.8, 2.05, 2.1, .8, 2.1, W)
        for x in (-1.9, -.6, .7, 1.95):
            for y in (-.72, .72): k.beam('dark', (x, y, .85), (x, y, 1.95), .05, .05, (.8, .8, .8))
        for x in (-1.5, -.4, .7): k.box('plaster', x, -.65, .85, x + .5, .65, 1.0, (.8, .7, .5)); k.box('plaster', x, -.65, 1.0, x + .1, .65, 1.5, (.8, .7, .5))
        L, B = 4.2, 1.5; wx, wr, yy = (-1.4, 1.4), .3, B / 2
    elif kind == 'bus':
        L, B = 9.6, 2.45
        k.box('tint', -L / 2, -B / 2, .45, L / 2, B / 2, 1.35, W); k.box('plaster', -L / 2 + .02, -B / 2 + .02, 1.3, L / 2 - .02, B / 2 - .02, 1.5, (.93, .9, .85), 'tb')
        k.box('dark', -L / 2 + .06, -B / 2 + .05, 1.5, L / 2 - .1, B / 2 - .05, 2.55, (.06, .07, .08)); k.box('tint', -L / 2 + .02, -B / 2, 2.5, L / 2 - .1, B / 2, 2.95, W)
        for i in range(8):
            x = -L / 2 + .1 + i * 1.32
            for y in (-B / 2 + .02, B / 2 - .06): k.box('tint', x, y, 1.5, x + .13, y + .04, 2.5, W)
        for i in range(3): k.box('plaster', -3 + i * 2.5, -.6, 2.95, -1.8 + i * 2.5, .6, 3.12, (.85, .85, .83))
        wx, wr, yy = (-2.9, 3.0), .48, B / 2; k.box('lampf', L / 2 - .02, -1.0, .7, L / 2 + .02, -.6, .9); k.box('lampf', L / 2 - .02, .6, .7, L / 2 + .02, 1.0, .9)
    else:
        L, B = 4.3, 1.72
        k.box('tint', -L / 2, -B / 2, .28, L / 2, B / 2, .82, W)
        a, b = (-1.55, -.95), (.55, 1.2)
        P = lambda x, y, z: (x, y, z)
        t0, t1, h0, h1 = -1.0, .45, .82, 1.38; y0, y1 = B / 2 - .06, B / 2 - .22
        lo = [(-1.75, -y0, h0), (1.15, -y0, h0), (1.15, y0, h0), (-1.75, y0, h0)]; hi = [(t0, -y1, h1), (t1, -y1, h1), (t1, y1, h1), (t0, y1, h1)]
        for i in range(4): j = (i + 1) % 4; k.face('dark', [lo[i], lo[j], hi[j], hi[i]], col=(.05, .06, .07))
        k.face('tint', hi, col=W); wx, wr, yy = (-1.3, 1.35), .32, B / 2
        k.box('lampf', L / 2 - .02, -.75, .55, L / 2 + .02, -.4, .7); k.box('lampf', L / 2 - .02, .4, .55, L / 2 + .02, .75, .7)
    for x in wx:
        for s in (-1, 1):
            n = 12
            for i in range(n):
                a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; p = lambda t, y: (x + math.cos(t) * wr, y, wr + math.sin(t) * wr); y0, y1 = s * (yy - .2), s * (yy + .03)
                k.face('dark', [p(a, y0), p(b, y0), p(b, y1), p(a, y1)][::s], col=(.05, .05, .05))
            k.face('dark', [(x + math.cos(i * 2 * math.pi / n) * wr, s * (yy + .03), wr + math.sin(i * 2 * math.pi / n) * wr) for i in range(n)][::-s], col=(.09, .09, .09))
    return k
