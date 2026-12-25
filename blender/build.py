"""Builds the Daffodil Smart City campus in Blender and exports it.   python3 blender/build.py [--no-ao] [--blend]"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, unary_union
import campus, materials, plants, site_plan as site, tower
from kit import Kit, parts
ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, 'build'); os.makedirs(OUT, exist_ok=True)
t0 = time.time(); log = lambda *a: print(f'[{time.time() - t0:6.1f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
mats = materials.materials()
kit = Kit()
for part in (tower, campus, site): part.build(kit); log(part.__name__)
obs = kit.objects(mats, scene.collection)
for n, o in obs.items(): log(n, len(o.data.polygons), 'faces')


def shade(o, samples):
    """Soft contact shadows, stored per corner. A copy whose faces are pulled in and lifted a little is shaded, so corners that touch other parts do not turn black."""
    me = o.data; nl = len(me.loops); m = len(me.polygons); scene.cycles.samples = samples
    get = lambda c, k, n, t: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t))
    co = get(me.vertices, 'co', len(me.vertices) * 3, np.float32).reshape(-1, 3); li = get(me.loops, 'vertex_index', nl, np.int32)
    st = get(me.polygons, 'loop_start', m, np.int32); ct = get(me.polygons, 'loop_total', m, np.int32); no = get(me.polygons, 'normal', m * 3, np.float32).reshape(-1, 3)
    fi = np.repeat(np.arange(m), ct); p = co[li]; mid = np.add.reduceat(p, st) / ct[:, None]; d = mid[fi] - p; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
    q = p + d / L * np.minimum(L * .35, .45) + no[fi] * .04
    pm = bpy.data.meshes.new('probe'); pm.from_pydata(q.tolist(), [], [tuple(range(a, a + b)) for a, b in zip(st, ct)])
    ao = pm.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); pm.color_attributes.active_color = ao
    pr = bpy.data.objects.new('probe', pm); scene.collection.objects.link(pr); pm.materials.append(mats['paint'])
    for v in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission'): setattr(pr, v, False)
    bpy.ops.object.select_all(action='DESELECT'); pr.select_set(True); bpy.context.view_layer.objects.active = pr
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    a = get(pm.color_attributes['AO'].data, 'color', nl * 4, np.float32).reshape(-1, 4); c = get(me.color_attributes['Col'].data, 'color', nl * 4, np.float32).reshape(-1, 4)
    c[:, :3] *= .30 + .70 * np.clip(a[:, :1] * 1.15, 0, 1) ** .85; me.color_attributes['Col'].data.foreach_set('color', c.ravel()); bpy.data.objects.remove(pr); log('shaded', o.name, 'mean', round(float(a[:, 0].mean()), 3))


def smooth(o, limit=26):
    """Rounds off drums, ovals and vaults: neighbouring faces that meet at a small angle share their normals."""
    me = o.data; nl = len(me.loops); m = len(me.polygons); a = np.empty(m * 3, np.float32); me.polygons.foreach_get('normal', a); no = a.reshape(-1, 3)
    ct = np.empty(m, np.int32); me.polygons.foreach_get('loop_total', ct); mi = np.empty(m, np.int32); me.polygons.foreach_get('material_index', mi); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); fi = np.repeat(np.arange(m), ct); key = np.c_[np.round(v.reshape(-1, 3)[vi] * 200).astype(np.int64), mi[fi]]
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); order = np.argsort(inv, kind='stable'); cut = np.flatnonzero(np.diff(inv[order])) + 1; out = no[fi].copy(); lim = math.cos(math.radians(limit))
    for g in np.split(order, cut):
        if len(g) < 2: continue
        n = no[fi[g]]; w = (n @ n.T) > lim
        if w.sum() > len(g): s = w.astype(np.float32) @ n; out[g] = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
    me.polygons.foreach_set('use_smooth', np.ones(m, bool)); me.normals_split_custom_set(out.tolist()); log('smoothed', o.name)


for n in ('tower', 'campus'): smooth(obs[n])
if '--no-ao' not in sys.argv:
    scene.render.engine = 'CYCLES'; scene.cycles.use_denoising = False; scene.world = bpy.data.worlds.new('w'); scene.world.light_settings.distance = 26
    obs['city'].hide_render = True
    for n, k in (('tower', 40), ('campus', 32), ('ground', 32), ('village', 16)): shade(obs[n], k)
    obs['city'].hide_render = False

place = {}
def model(k, normals, name):
    for n, o in k.objects(mats, scene.collection).items():
        if normals:
            soft = [i for i, m in enumerate(o.data.materials) if m.name in ('leaves', 'bloom', 'canopy')]
            o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); order = []; it = iter([v for v in normals if v is not None])
            for p in o.data.polygons: order += [tuple(next(it)) if p.material_index in soft else tuple(p.normal) for _ in p.loop_indices]
            o.data.normals_split_custom_set(order)
        o.name = name; o.data.name = name; place[name[5:] if name.startswith('tree_') else name] = name
for kind in ('rain', 'round', 'slim', 'flame', 'palm'): model(*plants.tree(kind), 'tree_' + kind)
for kind in ('wooda', 'woodb', 'ball', 'topiary', 'bush', 'far'): model(*plants.lump(kind), 'tree_' + kind)
for kind in ('bus', 'car', 'shuttle'): model(plants.vehicle(kind), None, kind)
NEAR = (-175, -215, 150, 250)                                      # beyond this box the woods use a lighter tree
T = [t if t[0] not in ('wooda', 'woodb') or NEAR[0] < t[1] < NEAR[2] and NEAR[1] < t[2] < NEAR[3] else ('far', *t[1:]) for t in site.trees()]
log(len(T), 'trees'); V = site.vehicles()
kinds = sorted({t[0] for t in T}); flat = {k: [v for t in T if t[0] == k for v in (t[1], t[2], t[5], t[3], t[4])] for k in kinds}
road = linemerge([LineString(site.pairs(f)) for c, f in site.DATA['roads'] if c == 'tertiary']); road = max(road.geoms, key=lambda l: l.length) if hasattr(road, 'geoms') else road
near = Point(site.CENTRE).buffer(420); solid = unary_union([*[p for p in site.OWN.values()], *[h for h in site.HOUSES if near.intersects(h)], site.CANAL, site.POND, site.CAGE]).simplify(.15)
ring = lambda q: [[round(x, 1), round(y, 1)] for x, y in q.exterior.coords[:-1]]
json.dump(dict(trees=flat, vehicles=[dict(k=k, p=[round(x, 1), round(y, 1)], r=round(r, 3), c=c) for k, x, y, r, c in V], road=[[round(x, 1), round(y, 1)] for x, y in road.coords], loop=site.RING, solid=[ring(q) for q in parts(solid)], lamps=site.LAMPS),
          open(os.path.join(OUT, 'placement.json'), 'w'), separators=(',', ':'), default=float)
raw = os.path.join(OUT, 'raw.glb')
bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=False, export_animations=False, export_image_format='AUTO', export_apply=False)
log('raw.glb', round(os.path.getsize(raw) / 1e6, 1), 'MB')
if '--blend' in sys.argv:                                          # the full scene, with every tree and vehicle in place
    for k, x, y, s, r, z in T + [(v[0], v[1], v[2], 1, v[3], 0) for v in V]:
        o = bpy.data.objects[place[k]].copy(); scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    for n in place.values(): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'diu-campus.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'diu-campus-full.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False); log('blend and full glb')
