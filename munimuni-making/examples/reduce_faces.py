"""面を減らす3つの方法を、同じ部品で比べる最小例。Blender 5.3 で確認。
blender -b --factory-startup -P reduce_faces.py
A 間引き：Decimate モディファイア（面の多い自然な形に。元の形を保ちやすいが、三角形になる）
B 張り直し：QuadriFlow（四角形だけのそろった格子に。面数を指定する）
C 作り直し：円い部品は、分割数を減らして輪から作り直す（目や舌のような、式で作れる部品に）
減らしたあとは、面数だけでなく「元の表面からのずれ」と「自己交差」を測る。"""
import bpy, math, numpy as np
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)

def rings(name, seg, ring, r=13., h=4.):
    """円い部品：円周 seg 分割、輪 ring 本のドーム。裏面と中心の2点で閉じる"""
    rows = [(i / ring, 1) for i in range(1, ring + 1)] + [(i / ring, 0) for i in range(ring, 0, -1)]
    V = [(r * q * math.cos(a), r * q * math.sin(a), h * math.sqrt(max(0, 1 - q * q * .9)) * top)
         for q, top in rows for a in np.arange(seg) * 2 * math.pi / seg] + [(0, 0, h), (0, 0, 0)]
    n = len(rows); F = [(i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg) for i in range(n - 1) for j in range(seg)]
    F += [(n*seg, j, (j+1) % seg) for j in range(seg)] + [(n*seg+1, (n-1)*seg+(j+1) % seg, (n-1)*seg+j) for j in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def tree(o):
    me = o.data; return BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])

def report(label, o, base):
    a, b = tree(o), tree(base); me = o.data
    gap = max(max(b.find_nearest(v.co)[3] for v in me.vertices), max(a.find_nearest(v.co)[3] for v in base.data.vertices))
    hit = sum(1 for i, j in a.overlap(a) if i < j and not set(me.polygons[i].vertices) & set(me.polygons[j].vertices))
    print(f'{label:<22}{len(me.polygons):>7,} 面　ずれ 最大 {gap:.3f} mm　自己交差 {hit}')

def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def copy(o):
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); active(c); return c

# 内訳を先に出す：どの部品が面を使っているか
def breakdown():
    for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: -len(o.data.polygons)):
        print(f'  {o.name:<20}{len(o.data.polygons):>8,}')

# 頭の代わり：少しでこぼこした、約33万面の球
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8, radius=60); head = bpy.context.object; head.name = 'Head'
for v in head.data.vertices:
    d = v.co.normalized(); v.co += d * (2.5 * math.sin(4 * d.x) * math.cos(3 * d.z) - 3 * math.exp(-((d.x / .1) ** 2 + ((d.z - .1) / .1) ** 2)) * (d.y < 0))
eye = rings('Eye layer', 128, 50)
print('内訳'); breakdown()

report('頭　元', head, head)
a = copy(head); m = a.modifiers.new('Reduction', 'DECIMATE'); m.ratio = .191
bpy.ops.object.modifier_apply(modifier=m.name); report('頭　A 間引き .191', a, head)
b = copy(head); bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=6000, use_mesh_symmetry=False, seed=3)
report('頭　B 張り直し', b, head)
report('目　元 128×50', eye, eye)
report('目　C 作り直し 52×18', rings('Eye layer low', 52, 18), eye)
