"""Small mesh kit: collects faces per material, then hands them to Blender."""
import math, random
from collections import defaultdict
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union

# metres covered by one repeat of each texture
TILE = dict(far=160.0, brick=2.0, concrete=4.0, plaster=6.0, grass=6.0, lawn=5.0, scrub=18.0, farm=14.0, asphalt=9.0, soil=16.0,
            pavers=2.4, redpavers=2.0, check=4.8, slats=1.6, canopy=5.0)


class Buf:
    def __init__(s):
        s.v, s.f, s.uv, s.col = [], [], [], []


class Kit:
    """group -> material -> faces. A group becomes one Blender object."""

    def __init__(s):
        s.g = defaultdict(lambda: defaultdict(Buf)); s.group = 'campus'

    def face(s, mat, pts, uv=None, col=(1, 1, 1)):
        b = s.g[s.group][mat]; n = len(b.v)
        b.v.extend(pts); b.f.append(tuple(range(n, n + len(pts))))
        if uv is None:
            t = TILE.get(mat, 4.0)
            a, c, d = Vector(pts[0]), Vector(pts[1]), Vector(pts[-1])
            nr = (c - a).cross(d - a)
            if nr.length < 1e-9 and len(pts) > 3:
                nr = (Vector(pts[2]) - c).cross(a - c)
            nr.normalize()
            if abs(nr.z) > 0.7:
                uv = [(p[0] / t, p[1] / t) for p in pts]
            else:
                h = Vector((-nr.y, nr.x, 0)); h.normalize()
                uv = [((p[0] * h.x + p[1] * h.y) / t, p[2] / t) for p in pts]
        b.uv.append(uv); b.col.append(col)

    def poly(s, mat, P, z, up=True, col=(1, 1, 1), cell=0, zf=None):
        """Flat polygon (shapely, holes allowed). cell>0 cuts it into a grid so shading can vary across it."""
        for p in parts(P):
            if cell:
                x0, y0, x1, y1 = p.bounds
                i0, i1, j0, j1 = int(x0 // cell), int(x1 // cell), int(y0 // cell), int(y1 // cell)
                bits = [q for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)
                        for q in parts(p.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)))]
            else:
                bits = [p]
            for q in bits:
                c = col(q) if callable(col) else col
                rings = [list(q.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in q.interiors]
                flat = [pt for r in rings for pt in r]
                if len(rings) == 1 and len(flat) == 4 and q.convex_hull.area - q.area < 1e-6:
                    tris = [(0, 1, 2, 3)]
                else:
                    tris = tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in rings])
                for t in tris:
                    pts = [flat[i] for i in t]
                    ar = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
                    if abs(ar) < 1e-6:
                        continue
                    if (ar > 0) != up:
                        pts = pts[::-1]
                    s.face(mat, [(x, y, zf(x, y) if zf else z) for x, y in pts], col=c)

    def wall(s, mat, a, b, z0, z1, col=(1, 1, 1), uv=None, du=0, dv=0):
        """Vertical quad from a to b, facing the right-hand side of a->b. du/dv subdivide it."""
        L = math.dist(a, b)
        nu = max(1, round(L / du)) if du else 1; nv = max(1, round((z1 - z0) / dv)) if dv else 1
        for i in range(nu):
            for j in range(nv):
                p = lerp(a, b, i / nu); r = lerp(a, b, (i + 1) / nu)
                h0 = z0 + (z1 - z0) * j / nv; h1 = z0 + (z1 - z0) * (j + 1) / nv
                s.face(mat, [(*p, h0), (*r, h0), (*r, h1), (*p, h1)], uv, col)

    def prism(s, mat, P, z0, z1, col=(1, 1, 1), top=True, bottom=True, sides=True, topmat=None, dv=0):
        for p in parts(P):
            if top: s.poly(topmat or mat, p, z1, True, col)
            if bottom: s.poly(mat, p, z0, False, col)
            if sides:
                for r, ccw in [(p.exterior, True)] + [(i, False) for i in p.interiors]:
                    c = list(r.coords)
                    if r.is_ccw != ccw: c = c[::-1]
                    for a, b in zip(c, c[1:]): s.wall(mat, a, b, z0, z1, col, dv=dv)

    def obox(s, mat, o, u, v, w, col=(1, 1, 1), skip=''):
        """Box from corner o along three edge vectors (right-handed u, v, w)."""
        o, u, v, w = map(Vector, (o, u, v, w)); P = lambda a, b, c: tuple(o + u * a + v * b + w * c)
        F = {'b': [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], 't': [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
             's': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 'n': [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
             'w': [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], 'e': [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]}
        for k, f in F.items():
            if k not in skip: s.face(mat, [P(*c) for c in f], col=col)

    def box(s, mat, x0, y0, z0, x1, y1, z1, col=(1, 1, 1), skip=''):
        s.obox(mat, (x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), (0, 0, z1 - z0), col, skip)

    def beam(s, mat, a, b, w, h, col=(1, 1, 1)):
        """Rectangular bar between two 3D points."""
        a, b = Vector(a), Vector(b); d = b - a
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        s.obox(mat, a - side * w / 2 - up * h / 2, side * w, d, up * h, col) if side.cross(d).dot(up) > 0 else \
            s.obox(mat, a + side * w / 2 - up * h / 2, -side * w, d, up * h, col)

    def cyl(s, mat, x, y, z0, z1, r0, r1=None, n=12, col=(1, 1, 1), cap=True, dz=0):
        r1 = r0 if r1 is None else r1
        k = max(1, round((z1 - z0) / dz)) if dz else 1
        for j in range(k):
            a, b = j / k, (j + 1) / k
            s.ring(mat, x, y, z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, r0 + (r1 - r0) * a, r0 + (r1 - r0) * b, n, col)
        if cap and r1 > 1e-3:
            s.face(mat, [(x + r1 * math.cos(i * 2 * math.pi / n), y + r1 * math.sin(i * 2 * math.pi / n), z1) for i in range(n)], col=col)

    def ring(s, mat, x, y, z0, z1, r0, r1, n, col=(1, 1, 1)):
        for i in range(n):
            a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            p = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z0), (x + r0 * math.cos(b), y + r0 * math.sin(b), z0),
                 (x + r1 * math.cos(b), y + r1 * math.sin(b), z1), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1)]
            s.face(mat, p if r1 > 1e-3 else p[:3], col=col)

    def text(s, mat, string, o, u, up, size, depth, col=(1, 1, 1), align='CENTER', bold=0.0):
        """Raised letters. o is the middle of the base line, u points to the reader's right."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = string; cu.size = size; cu.extrude = depth / 2; cu.align_x = align; cu.offset = bold; cu.resolution_u = 2
        ob = bpy.data.objects.new('t', cu); me = ob.to_mesh()
        o, u, up = Vector(o), Vector(u).normalized(), Vector(up).normalized(); n = u.cross(up)
        for p in me.polygons:
            s.face(mat, [tuple(o + u * v.x + up * v.y + n * (v.z + depth / 2)) for v in (me.vertices[i].co for i in p.vertices)], [(0, 0)] * len(p.vertices), col)
        ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

    def objects(s, mats, coll):
        out = {}
        for g, bm in s.g.items():
            V, F, U, C, M, names = [], [], [], [], [], []
            for m, b in bm.items():
                k = len(names); names.append(m); n = len(V)
                V += b.v; F += [tuple(i + n for i in f) for f in b.f]; M += [k] * len(b.f)
                for u in b.uv: U += u
                for f, c in zip(b.f, b.col): C += [c] * len(f)
            me = bpy.data.meshes.new(g); me.from_pydata(V, [], F)
            for m in names: me.materials.append(mats[m])
            me.polygons.foreach_set('material_index', M)
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', [x for u in U for x in u])
            me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', [x for c in C for x in (*c[:3], 1)])
            me.update()
            ob = bpy.data.objects.new(g, me); coll.objects.link(ob); out[g] = ob
        return out


def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


def parts(P):
    if P.is_empty: return []
    if P.geom_type == 'Polygon': return [P] if P.area > 1e-4 else []
    if hasattr(P, 'geoms'): return [q for g in P.geoms for q in parts(g)]
    return []
