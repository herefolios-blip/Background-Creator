"""Run the Blender helpers against a stubbed bpy (no Blender needed).

Usage: python tests/stub_test.py [path/to/index.html]
Checks furniture meshes and placement, door/vent/art snapping and wall openings, chairs around a table,
bookcase runs, uploaded-photo pictures, and that every wall/floor finish and picture pattern builds.
Prints TOTAL FAILS: 0 on success.
"""
import os
import sys, types, math, random, re, collections
from unittest.mock import MagicMock

html = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'), encoding='utf-8').read()
code = re.search(r'<script type="text/plain" id="hlp">\n(.*?)</script>', html, re.S).group(1)
compile(code, 'hlp', 'exec')

class Mesh:
    def __init__(s, n): s.name = n; s.verts = []; s.faces = []; s.polygons = []; s.materials = []
    def from_pydata(s, v, e, f):
        s.verts = [tuple(x) for x in v]; s.faces = [tuple(x) for x in f]
        s.polygons = [types.SimpleNamespace(vertices=x, use_smooth=False) for x in f]
    def update(s): pass
class BM:
    faces = []
    def from_mesh(s, m): pass
    def to_mesh(s, m): pass
    def free(s): pass
class Nodes:
    def new(s, *a): return MagicMock()
    def get(s, k): return None
    def clear(s): pass
class Mat(dict):
    def __init__(s, n): super().__init__(); s.name = n; s.node_tree = types.SimpleNamespace(nodes=Nodes(), links=types.SimpleNamespace(new=lambda *a: None)); s.use_nodes = False
    def copy(s): return Mat(s.name)
    def __hash__(s): return id(s)
class V(tuple):
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
    def __new__(cls, a=(0, 0, 0)): return tuple.__new__(cls, tuple(a))
class Mx:
    def __init__(s, o): s.o = o
    def __matmul__(s, v): return V(world_pt(s.o, v))
class Mod:
    def __init__(s, n, t): s.name = n; s.type = t; s.object = None
class Mods(list):
    def new(s, n, t): m = Mod(n, t); s.append(m); return m
class Obj:
    def __init__(s, n, d): s.name = n; s.data = d; s.location = (0, 0, 0); s.rotation_euler = (0, 0, 0); s.modifiers = Mods(); s.users_collection = []; s.type = 'MESH'; s.hide_render = False; s.parent = None
    matrix_world = property(lambda s: Mx(s))
    bound_box = property(lambda s: [tuple(p) for p in [(min(v[0] for v in s.data.verts), min(v[1] for v in s.data.verts), min(v[2] for v in s.data.verts)), (max(v[0] for v in s.data.verts), max(v[1] for v in s.data.verts), max(v[2] for v in s.data.verts))]] and [(x, y, z) for x in (min(v[0] for v in s.data.verts), max(v[0] for v in s.data.verts)) for y in (min(v[1] for v in s.data.verts), max(v[1] for v in s.data.verts)) for z in (min(v[2] for v in s.data.verts), max(v[2] for v in s.data.verts))])
class Coll:
    def __init__(s, n): s.name = n; s.objects = types.SimpleNamespace(link=lambda o, s=s: (s.items.append(o), o.users_collection.append(s))); s.items = []
class Objs(list):
    def new(s, n, d): o = Obj(n, d); s.append(o); return o
class Colls(list):
    def get(s, n): return next((c for c in s if c.name == n), None)
    def new(s, n): c = Coll(n); s.append(c); return c
bpy = types.ModuleType('bpy')
bpy.data = types.SimpleNamespace(meshes=types.SimpleNamespace(new=Mesh), materials=types.SimpleNamespace(new=Mat), objects=Objs(), collections=Colls(), lights=MagicMock(), images=[], texts=MagicMock())
bpy.context = MagicMock()
bmesh = types.ModuleType('bmesh'); bmesh.new = lambda: BM(); bmesh.ops = types.SimpleNamespace(recalc_face_normals=lambda *a, **k: None)
mu = types.ModuleType('mathutils'); mu.Vector = V; mu.Matrix = MagicMock; mu.Euler = MagicMock
sys.modules.update({'bpy': bpy, 'bmesh': bmesh, 'mathutils': mu})
def ray_cast(dg, o, d, distance=1e9):
    best = None
    for ob in bpy.data.objects:
        if 'wall' not in ob.name.lower(): continue
        w = world(ob); lo = [min(p[i] for p in w) for i in range(3)]; hi = [max(p[i] for p in w) for i in range(3)]
        tmin, tmax, axis = 0.0, distance, None
        for i in range(3):
            if abs(d[i]) < 1e-9:
                if o[i] < lo[i] or o[i] > hi[i]: tmax = -1
                continue
            t1, t2 = (lo[i] - o[i]) / d[i], (hi[i] - o[i]) / d[i]
            if t1 > t2: t1, t2 = t2, t1
            if t1 > tmin: tmin, axis = t1, i
            tmax = min(tmax, t2)
        if tmax >= tmin and axis is not None and (best is None or tmin < best[0]):
            n = [0, 0, 0]; n[axis] = -1 if d[axis] > 0 else 1
            best = (tmin, V(tuple(o[i] + d[i] * tmin for i in range(3))), V(n), ob)
    if best: return (True, best[1], best[2], 0, best[3], None)
    return (False, V(), V(), 0, None, None)
sc = types.SimpleNamespace(ray_cast=ray_cast, camera=None, collection=types.SimpleNamespace(children=types.SimpleNamespace(link=lambda c: None)))
G = {'bpy': bpy, 'math': math, 'sc': sc, 'CLEAR_ZONE_W': 0, 'TALENT_DIST': 2.8, 'CLEAR_ZONE_NAMES': []}
exec(compile(code, 'hlp', 'exec'), G)

def world_pt(o, p):
    return tuple(r + l for r, l in zip(rot(tuple(p), o.rotation_euler), o.location))
def rot(p, e):
    a, b, c = e
    x, y, z = p
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    return (x, y, z)
def world(o):
    return [tuple(r + l for r, l in zip(rot(v, o.rotation_euler), o.location)) for v in o.data.verts]

def open_edges(m):
    ec = collections.Counter()
    for f in m.faces:
        if len(set(f)) < 3: return 'degenerate face'
        if any(i < 0 or i >= len(m.verts) for i in f): return 'bad index'
        for i in range(len(f)):
            ec[tuple(sorted((f[i], f[(i + 1) % len(f)])))] += 1
    bad = [e for e, c in ec.items() if c != 2]
    return ('%d open/non-manifold edges' % len(bad)) if bad else None

fails = 0
def check(label, cond, msg=''):
    global fails
    if not cond:
        fails += 1; print('  FAIL', label, msg)

SPEC = {  # fn: (kwargs, front-name keys, back-name keys, expected half-w, half-d, height)
 'bed': (dict(), ('_mattress',), ('_headboard',), 0.9, 1.05, 1.06),
 'nightstand': (dict(), ('_drawer',), ('_body',), 0.25, 0.2, 0.72),
 'dresser': (dict(), ('_drawer',), ('_body',), 0.65, 0.3, 1.2),
 'wardrobe': (dict(), ('_door',), ('_body',), 0.65, 0.35, 2.05),
 'counter': (dict(), ('_flute', '_panel'), ('_body',), 1.05, 0.35, 1.5),
 'stool': (dict(), (), (), 0.3, 0.3, 0.75),
 'bench': (dict(), (), (), 0.75, 0.25, 0.5),
 'display_unit': (dict(), (), ('_back',), 0.65, 0.25, 1.6),
}
FACES = [(0, -1), (1, 0), (0, 1), (-1, 0)]
for fn, (kw, front, back, hw, hd, hh) in SPEC.items():
    for style in ('modern', 'midcentury', 'industrial'):
        for fc in FACES:
            G['LAYOUT'].clear(); G['LAYOUT_LOG'].clear(); G['SHELVES'].clear(); G['FRONTS'].clear()
            before = len(bpy.data.objects)
            L = (3.0, 4.0, 0)
            try:
                r = G[fn]('T_' + fn, L, facing=fc, style=style, **kw)
            except Exception as e:
                import traceback; traceback.print_exc(); fails += 1; print('  EXC', fn, style, fc, repr(e)); continue
            objs = list(bpy.data.objects)[before:]
            tag = '%s/%s/%s' % (fn, style, fc)
            check(tag, r is not None and len(objs) > 4, 'returned %r, %d objs' % (r, len(objs)))
            fx, fy = fc
            th = math.atan2(-fx, fy)
            ex = (math.cos(th), math.sin(th)); ey = (-math.sin(th), math.cos(th))
            lo = [9e9] * 3; hi = [-9e9] * 3
            for o in objs:
                e = open_edges(o.data)
                if e: check(tag, False, o.name + ': ' + e)
                for p in world(o):
                    lx = (p[0] - L[0]) * ex[0] + (p[1] - L[1]) * ex[1]
                    ly = (p[0] - L[0]) * ey[0] + (p[1] - L[1]) * ey[1]
                    for i, v in enumerate((lx, ly, p[2])):
                        lo[i] = min(lo[i], v); hi[i] = max(hi[i], v)
                if not (o.users_collection): check(tag, False, o.name + ' not in a collection')
            check(tag, lo[2] > -0.005, 'below floor %.3f' % lo[2])
            check(tag, lo[2] < 0.03, 'floats: lowest z %.3f' % lo[2])
            check(tag, hi[2] < hh, 'too tall %.2f > %.2f' % (hi[2], hh))
            check(tag, hi[2] > hh * 0.55, 'too short %.2f' % hi[2])
            check(tag, -hw - 0.02 < lo[0] and hi[0] < hw + 0.02, 'x extent %.2f..%.2f (limit %.2f)' % (lo[0], hi[0], hw))
            check(tag, -hd - 0.04 < lo[1] and hi[1] < hd + 0.04, 'y extent %.2f..%.2f (limit %.2f)' % (lo[1], hi[1], hd))
            def cy(keys):
                v = []
                for o in objs:
                    if any(k in o.name for k in keys):
                        w = world(o); v.append(sum((p[0] - L[0]) * ey[0] + (p[1] - L[1]) * ey[1] for p in w) / len(w))
                return sum(v) / len(v) if v else None
            f_, b_ = cy(front), cy(back)
            if front and b_ is not None and f_ is not None:
                check(tag, f_ > b_, 'front %.2f not ahead of back %.2f' % (f_, b_))
            if fn == 'bed':
                check(tag, b_ is not None and b_ < -0.5, 'headboard not at back: %s' % b_)
print('bad param tolerance:')
for fn in SPEC:
    G['LAYOUT'].clear()
    try:
        G[fn](123, (0, 0, 0), facing='x', style=5, width='abc', color='red', wood=None)
        G[fn]('P', (9, 9, 0), facing=(0, 0), style=None)
    except Exception as e:
        fails += 1; print('  EXC', fn, repr(e))
G['LAYOUT'].clear()
a = G['bed']('B1', (0, 0, 0)); b = G['bed']('B2', (0.2, 0.2, 0)); check('collision', a is not None and b is not None and tuple(b[:2]) != (0.2, 0.2) if isinstance(b, tuple) else True)
G['LAYOUT'].clear()
G['bed']('B3', (0, 0, 0)); print('LAYOUT after bed:', len(G['LAYOUT']), 'entry; log:', G['LAYOUT_LOG'])
r = G['nightstand']('N1', (0.0, 0.0, 0)); print('nightstand on top of bed ->', 'None (skipped)' if r is None else 'moved/placed', G['LAYOUT_LOG'][-1:])
# existing helper sanity so the stub is trusted
G['LAYOUT'].clear(); n0 = len(bpy.data.objects); s_ = G['sofa']('S', (0, 0, 0)); bad = [o.name for o in list(bpy.data.objects)[n0:] if open_edges(o.data)]
print('existing sofa: %d objs, open meshes: %s' % (len(bpy.data.objects) - n0, bad[:5]))

# ======================= wall, door, vent, art, seating, runs, finishes =======================
def reset():
    G['LAYOUT'].clear(); G['LAYOUT_LOG'].clear(); G['SHELVES'].clear(); G['FRONTS'].clear(); G['CUT_LOG'].clear(); G['SURF_LOG'].clear(); G['MATS'].clear(); G['_RB'].clear()
    bpy.data.objects.clear(); bpy.data.collections.clear()
def mkbox(name, size, loc, col):
    G['box'](name, size, loc, None, col, 0)
def room(walls=True):
    reset()
    mkbox('Floor_Main', (6, 5, 0.1), (0, 0, -0.05), 'Shell')
    if walls:
        mkbox('Wall_Back', (6.4, 0.2, 2.8), (0, 2.6, 1.4), 'Shell')
        mkbox('Wall_Left', (0.2, 5.4, 2.8), (-3.1, 0, 1.4), 'Shell')
        mkbox('Wall_Right', (0.2, 5.4, 2.8), (3.1, 0, 1.4), 'Shell')
def ext(objs):
    lo = [9e9] * 3; hi = [-9e9] * 3
    for o in objs:
        for p in world(o):
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    return lo, hi
def by(prefix): return [o for o in bpy.data.objects if o.name.startswith(prefix)]
def closed(tag, objs):
    for o in objs:
        e = open_edges(o.data)
        if e: check(tag, False, o.name + ': ' + e)
print('wall tools:')
# --- door with a deliberately wrong facing and 0.2 m off the wall
room(); n0 = len(bpy.data.objects)
d = G['door']('Door_A', (0.5, 2.3, 0), facing=(1, 0))
check('door built', d is not None)
parts = by('Door_A'); lo, hi = ext(parts)
check('door parallel to wall (thin in y)', hi[1] - lo[1] < 0.3 and hi[0] - lo[0] > 0.9, 'x %.2f y %.2f' % (hi[0] - lo[0], hi[1] - lo[1]))
leaf = [o for o in parts if o.name.endswith('_leaf')][0]; ll, lh = ext([leaf])
check('leaf inside wall thickness', 2.5 < ll[1] and lh[1] < 2.7, 'leaf y %.3f..%.3f' % (ll[1], lh[1]))
cases = [o for o in parts if '_case' in o.name]; cl_, ch_ = ext(cases)
check('casing sits proud on the wall face, no gap', ch_[1] > 2.49 and cl_[1] < 2.52, 'casing y %.3f..%.3f' % (cl_[1], ch_[1]))
cut = by('Cutter_Door_A')
check('cutter exists and is hidden', len(cut) == 1 and cut[0].hide_render)
wb = [o for o in bpy.data.objects if o.name == 'Wall_Back'][0]
check('back wall got the boolean', any(m.type == 'BOOLEAN' and m.object is cut[0] for m in wb.modifiers))
check('side walls untouched', all(not any(m.type == 'BOOLEAN' for m in o.modifiers) for o in bpy.data.objects if o.name in ('Wall_Left', 'Wall_Right', 'Floor_Main')))
check('cut logged', any('opening cut in 1' in x for x in G['CUT_LOG']), str(G['CUT_LOG']))
closed('door meshes', parts)
# door right against the wall must not be pushed away by reserve()
room(); G['door']('Door_B', (-2.0, 2.5, 0), facing=(0, -1)); lo, hi = ext(by('Door_B'))
check('door stays on the wall (was pushed 0.15 m off before)', hi[1] > 2.45 and lo[1] > 2.3, 'y %.2f..%.2f' % (lo[1], hi[1]))
check('door x stays put', abs((lo[0] + hi[0]) / 2 + 2.0) < 0.05, 'x centre %.2f' % ((lo[0] + hi[0]) / 2))
# door with no walls in the scene: falls back to a surface mounted door, no crash
room(walls=False); r = G['door']('Door_C', (1.0, 2.5, 0), facing=(0, -1))
check('door without walls still built', r is not None and len(by('Door_C')) > 8)
check('no boolean without walls', not any(m.type == 'BOOLEAN' for o in bpy.data.objects for m in o.modifiers))
# door on a side wall: facing is corrected to point into the room
room(); G['door']('Door_D', (-2.9, 0.0, 0), facing=(0, -1)); lo, hi = ext(by('Door_D'))
check('side-wall door is parallel to that wall', hi[0] - lo[0] < 0.3 and hi[1] - lo[1] > 0.9, 'x %.2f y %.2f' % (hi[0] - lo[0], hi[1] - lo[1]))
# --- vent
room(); v = G['vent']('Vent_A', (-1.0, 2.4, 2.3), facing=(0, -1)); parts = by('Vent_A'); lo, hi = ext([o for o in parts if '_frame' in o.name])
check('vent built', v is not None)
check('vent frame on the wall face', hi[1] < 2.53 and lo[1] > 2.35, 'y %.3f..%.3f' % (lo[1], hi[1]))
check('vent slats recessed into the wall', any(o.name.startswith('Vent_A_slat') and ext([o])[0][1] > 2.5 for o in parts))
check('vent opening cut', any('Vent_A: opening cut' in x for x in G['CUT_LOG']), str(G['CUT_LOG']))
closed('vent meshes', parts)
# --- art snaps onto the wall
room(); a = G['art']('Art_A', (0.0, 2.35, 1.5), 0.8, 1.0, facing=(0, -1), seed=3); parts = by('Art_A'); lo, hi = ext(parts)
check('art built', a is not None)
check('art touches the wall (back within 3 cm)', 2.4 < hi[1] <= 2.5 and 2.5 - hi[1] < 0.04 or abs(hi[1] - 2.5) < 0.04, 'y %.3f..%.3f' % (lo[1], hi[1]))
closed('art meshes', parts)
# art kinds and frames never crash and use different materials
room(); mats = set()
for sd in range(1, 9):
    for kind in ('auto', 'abstract', 'stripes', 'circles', 'horizon'):
        r = G['art']('Ak%d%s' % (sd, kind), (-2.5 + 0.0 * sd, 2.35, 1.5), 0.5, 0.6, facing=(0, -1), seed=sd, kind=kind, frame='auto')
        G['LAYOUT'].clear()
check('art kinds ran', True)
check('art patterns used', any(k.startswith('art_stripes') for k in G['MATS']) and any(k.startswith('art_circles') for k in G['MATS']) and any(k.startswith('art_horizon') for k in G['MATS']), str(list(G['MATS'])[:8]))
check('art frames vary', len([k for k in G['MATS'] if k.startswith('art_frame')]) >= 4, str([k for k in G['MATS'] if k.startswith('art_frame')]))
room(); r = G['art']('Art_I', (0, 2.35, 1.5), 0.5, 0.6, image='/no/such/file.png'); check('missing image falls back', r is not None and any('not found' in x for x in G['PH_LOG']))
G['PH_LOG'].clear()
bpy.data.images = {'photo1_ab12': types.SimpleNamespace(size=(1600, 900))}
room(); r = G['art']('Art_P', (0, 2.35, 1.5), 0.5, 0.6, image='photo1_ab12', seed=2); check('photo art built', r is not None)
check('photo material made once with the crop', any(k.startswith('artimg_photo1_ab12_') for k in G['MATS']), str(list(G['MATS'])[:6]))
check('no image errors for a packed photo', not any('ART image' in x for x in G['PH_LOG'][-3:]), str(G['PH_LOG'][-3:]))
closed('photo art meshes', by('Art_P'))
room(); r = G['art']('Art_Q', (0, 2.35, 1.5), 0.5, 0.6, image='photo9_missing'); check('unknown photo name falls back to a painted picture', r is not None and any('not found' in x for x in G['PH_LOG']))
# --- seating
print('seating, runs, kinds:')
room(); G['table']('Table_Main', (0.0, -0.5, 0), w=2.4, d=1.0, facing=(0, -1))
tl, th_ = ext(by('Table_Main')); tc = ((tl[0] + th_[0]) / 2, (tl[1] + th_[1]) / 2)
cs = G['chairs_around']('Chair_Set', (0.0, -0.5, 0), 2.4, 1.0, n=8, facing=(0, -1), style='modern', kind='meeting', table='Table_Main')
check('8 chairs placed around the table', len(cs) == 8, 'got %d; log %s' % (len(cs), G['LAYOUT_LOG'][-3:]))
bad = 0
for c in cs:
    base = c.name.rsplit('_seat', 1)[0]; parts = [o for o in by(base)]
    seat = c; sw = world(seat); sp = (sum(p[0] for p in sw) / len(sw), sum(p[1] for p in sw) / len(sw))
    back = [o for o in parts if o.name.endswith('_back')][0]; bw = world(back); bp = (sum(p[0] for p in bw) / len(bw), sum(p[1] for p in bw) / len(bw))
    to_table = (tc[0] - sp[0], tc[1] - sp[1]); away = (bp[0] - sp[0], bp[1] - sp[1])
    if to_table[0] * away[0] + to_table[1] * away[1] >= 0: bad += 1
check('every chair back faces away from the table', bad == 0, '%d chairs face the wrong way' % bad)
closed('chair meshes', [o for c in cs for o in by(c.name.rsplit('_seat', 1)[0])])
room(); G['table']('Table_Main', (0.0, -0.5, 0), w=2.4, d=1.0, facing=(0, -1))
cs2 = G['chairs_around']('Chair_Set', (0.0, -0.5, 0), 2.4, 1.0, n=8, facing=(0, -1))
print('  note: without table= the chairs collide with the table footprint -> got %d, log %s' % (len(cs2), G['LAYOUT_LOG'][-2:]))
for kind in ('meeting', 'task', 'dining', ''):
    for style in ('modern', 'midcentury', 'industrial'):
        room(); c = G['chair']('K', (0, 0, 0), style=style, kind=kind); check('chair %s/%s' % (kind or 'default', style), c is not None)
        closed('chair %s/%s' % (kind, style), by('K'))
# --- bookcase runs
room(); run = G['bookcase_run']('Lib_Run', (0.0, 2.15, 0), n=4, w=0.9, facing=(0, -1), style='midcentury')
check('4 bookcases in the run', len(run) == 4, 'got %d, log %s' % (len(run), G['LAYOUT_LOG'][-3:]))
xs = sorted((ext([o])[0][0] + ext([o])[1][0]) / 2 for o in [o for o in bpy.data.objects if o.name.endswith('_back') and o.name.startswith('Lib_Run')])
check('run is contiguous (0.9 m pitch)', len(xs) == 4 and all(abs((xs[i + 1] - xs[i]) - 0.9) < 0.02 for i in range(3)), str(xs))
check('run has books', len([o for o in bpy.data.objects if '_Row_S' in o.name]) > 40)
check('no bookcase was moved', not any('moved' in x for x in G['LAYOUT_LOG']), str(G['LAYOUT_LOG']))
room(); run = G['bookcase_run']('Side_Run', (2.6, 0.0, 0), n=3, w=0.9, facing=(-1, 0)); nb = [o for o in bpy.data.objects if o.name.startswith('Side_Run') and '_Row_S' in o.name and '_band' not in o.name and '_title' not in o.name]
check('side-wall run (facing X) now gets books', len(run) == 3 and len(nb) > 20, '%d cases, %d books' % (len(run), len(nb)))
lo, hi = ext([o for o in bpy.data.objects if o.name.startswith('Side_Run')])
check('side-wall books stay inside the cases', hi[0] <= 3.05 and lo[0] >= 2.4 and lo[1] > -1.5 and hi[1] < 1.5, 'x %.2f..%.2f y %.2f..%.2f' % (lo[0], hi[0], lo[1], hi[1]))
check('side run not moved', not any('moved' in x for x in G['LAYOUT_LOG']), str(G['LAYOUT_LOG']))
closed('side-run meshes', [o for o in bpy.data.objects if o.name.startswith('Side_Run')])
# books on a facing-Y case must be unchanged (same count as before for same seed)
room(); G['bookcase']('BC', (0, 2.3, 0), facing=(0, -1), seed=5); n_y = len([o for o in bpy.data.objects if '_Row_S' in o.name])
check('Y-facing bookcase still fills', n_y > 20, str(n_y))
# --- finishes
print('finishes:')
room()
for fin in ('plaster', 'panel', 'stripe', 'grasscloth', 'trellis', 'brick', 'paintedbrick', 'concrete', 'slat', 'tile', 'marble', 'Painted Brick', 'bogus'):
    m = G['wall_mat'](fin, (0.5, 0.45, 0.4), (0.35, 0.3, 0.25), name='w_' + fin)
    check('wall_mat ' + fin, m is not None)
for fin in ('planks', 'concrete', 'stonetile', 'checker', 'carpet'):
    m = G['floor_mat'](fin, (0.5, 0.36, 0.22), None, name='f_' + fin)
    check('floor_mat ' + fin, m is not None)
failed = [x for x in G['SURF_LOG'] if 'FAILED' in x]
check('only the bogus finish falls back', len(failed) == 1 and 'bogus' in failed[0], str(failed))
check('wall_mat tolerates bad args', G['wall_mat']('stripe', 'x', 5, name='w_bad') is not None)
# wall/floor materials must not trip the wood-grain logic when used on boxes
room(); G['box']('Wall_T', (4, 0.2, 2.8), (0, 2.6, 1.4), G['wall_mat']('brick', (0.55, 0.3, 0.22)), 'Shell', 0.0); check('box accepts a finish material', True)
print('TOTAL FAILS:', fails)
sys.exit(1 if fails else 0)
