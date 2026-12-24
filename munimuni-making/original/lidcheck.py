"""blender -b in.blend --python lidcheck.py -- <out.json>
各状態・各フレームで、瞼（lid を動かすと形が変わるメッシュ）の頂点と目の殻（透過の材質）の距離の最小値（面が交差したら 負の交差面対の数）、
瞼に結び付いた毛の根元と瞼の表面の最大距離を測る。"""
import bpy, sys, json
from mathutils.bvhtree import BVHTree
out = sys.argv[-1]; c = bpy.data.objects['MUNI_EyeCtrl']; s = bpy.context.scene
def dg(): return bpy.context.evaluated_depsgraph_get()
def world_mesh(o):
    e = o.evaluated_get(dg()); m = e.to_mesh(); W = e.matrix_world
    v = [W @ x.co for x in m.vertices]; f = [p.vertices[:] for p in m.polygons]; e.to_mesh_clear(); return v, f
def setv(r, l):
    c['lid_R'], c['lid_L'] = r, l; c.update_tag(); bpy.context.view_layer.update()
shells = [o for o in s.objects if o.type == 'MESH' and any(m and m.node_tree and any(n.type == 'BSDF_PRINCIPLED' and n.inputs['Transmission Weight'].default_value > .5 for n in m.node_tree.nodes) for m in o.data.materials)]
# アクションの値は、ほかの値を入れる前に読む（先に lid を書き換えると読み違える）
VALS = {}
for an, n in [('Blink.Open', 24), ('Blink.Standard', 48)]:
    if an not in bpy.data.actions: VALS[an] = None; continue
    c.animation_data_create(); c.animation_data.action = bpy.data.actions[an]
    sl = getattr(c.animation_data.action, 'slots', None)
    if sl and len(sl) and c.animation_data.action_slot is None: c.animation_data.action_slot = sl[0]
    VALS[an] = []
    for f in range(1, n + 1):
        s.frame_set(f); VALS[an].append((float(c['lid_R']), float(c['lid_L'])))
    c.animation_data.action = None
s.frame_set(1)
setv(0, 0); A = {o.name: world_mesh(o)[0] for o in s.objects if o.type == 'MESH'}
setv(1, 1); B = {o.name: world_mesh(o)[0] for o in s.objects if o.type == 'MESH'}
lids = [n for n in A if len(A[n]) == len(B[n]) and max((a - b).length for a, b in zip(A[n], B[n])) > .5 or len(A[n]) != len(B[n])]
hairs = [o for o in s.objects if o.type == 'CURVES' and o.data.surface and o.data.surface.name in lids]
def measure():
    sb = []
    for o in shells:
        v, f = world_mesh(o); sb.append(BVHTree.FromPolygons(v, f))
    dmin = 1e9; hits = 0
    for n in lids:
        v, f = world_mesh(s.objects[n]); lb = BVHTree.FromPolygons(v, f)
        for b in sb:
            hits += len(lb.overlap(b))
            for p in v[::2]:
                h = b.find_nearest(p)
                if h[0] is not None: dmin = min(dmin, h[3])
    if hits: dmin = -hits
    hmax = 0
    for o in hairs:
        v, f = world_mesh(o.data.surface); b = BVHTree.FromPolygons(v, f)
        ce = o.evaluated_get(dg()).data; W = o.matrix_world
        for cv in list(ce.curves)[::5]:
            hmax = max(hmax, b.find_nearest(W @ ce.points[cv.first_point_index].position)[3])
    return round(dmin, 3), round(hmax, 4)
res = {'lids': lids, 'shells': [o.name for o in shells], 'lid_hairs': [o.name for o in hairs], 'states': {}, 'frames': {}}
for st, v in [('standard', (c['std_lid_R'], c['std_lid_L'])), ('open', (0, 0)), ('half', (.5, .5)), ('closed', (1, 1))]:
    setv(*v); res['states'][st] = measure()
for an, vals in VALS.items():
    if vals is None: res['frames'][an] = 'MISSING'; continue
    rows = []
    for f, v in enumerate(vals, 1):
        setv(*v); rows.append([f, round(v[0], 3), round(v[1], 3), *measure()])
    res['frames'][an] = rows
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False); print('LIDCHECK', json.dumps(res['states']), res['lids'])
