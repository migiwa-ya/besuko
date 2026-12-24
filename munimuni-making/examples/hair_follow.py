"""毛（ヘアカーブ）を、変形する表面に追従させる最小例。Blender 5.3 で確認。
blender -b --factory-startup -P hair_follow.py -- tri     三角形と重心座標で結ぶ（自作のノード）
blender -b --factory-startup -P hair_follow.py -- uv      UV で結ぶ（標準の Deform Curves on Surface）
blender -b --factory-startup -P hair_follow.py -- none    結ばない（対照）
球に毛を植え、シェイプキーで曲げ、「毛の根元」と「曲げた後の表面」の距離を測る。"""
import bpy, sys, math, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

MODE = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'tri'
N, K = 5000, 5                                  # 毛の本数、1本の点の数
rng = np.random.default_rng(1)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=50)
skin = bpy.context.object; me = skin.data

# ---- 毛を植える：三角形を面積に比例して選び、その中の1点を根元にする ----
me.calc_loop_triangles()
co = np.array([v.co for v in me.vertices]); tri = np.array([t.vertices for t in me.loop_triangles])
P = co[tri]; nor = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(nor, axis=1)
t = rng.choice(len(tri), N, p=area / area.sum())
a, b = np.sqrt(rng.random(N)), rng.random(N); w = np.stack([1 - a, a * (1 - b), a * b], 1)
root = (P[t] * w[:, :, None]).sum(1); n = nor[t] / area[t][:, None]
hair = root[:, None] + n[:, None] * np.linspace(0, 6, K)[None, :, None]
cu = bpy.data.hair_curves.new('Fur'); cu.add_curves([K] * N)
cu.position_data.foreach_set('vector', hair.astype('f').ravel())
fur = bpy.data.objects.new('Fur', cu); bpy.context.scene.collection.objects.link(fur); fur.parent = skin

def store(name, kind, val):
    at = cu.attributes.new(name, kind, 'CURVE')
    at.data.foreach_set('value' if kind == 'INT' else 'vector', np.asarray(val, 'i' if kind == 'INT' else 'f').ravel())

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    s = g.interface.new_socket('Surface', in_out='INPUT', socket_type='NodeSocketObject')
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    return g, s.identifier, g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput')

def use(g, sid):
    m = fur.modifiers.new('Follow surface', 'NODES'); m.node_group = g
    getattr(m.properties.inputs, sid).value = skin; fur.update_tag()

if MODE == 'tri':
    # 根元ごとに「どの三角形の、どの位置か」と「その三角形の、曲げる前の向き」を覚える
    e1, e2 = P[t][:, 1] - P[t][:, 0], P[t][:, 2] - P[t][:, 0]
    fr = np.stack([e1, np.cross(n, e1), n], 1); fr /= np.linalg.norm(fr, axis=2, keepdims=True)   # 行＝軸 ＝ 逆回転
    for i in range(3): store(f'Vertex {i}', 'INT', tri[t][:, i])
    store('Bind weights', 'FLOAT_VECTOR', w); store('Rest root', 'FLOAT_VECTOR', root)
    store('Inverse frame', 'FLOAT_VECTOR', [Matrix(f).to_euler()[:] for f in fr])
    g, sid, gi, go = group('Follow by triangle'); link = g.links.new
    def attr(name, kind='FLOAT_VECTOR'):
        q = g.nodes.new('GeometryNodeInputNamedAttribute'); q.data_type = kind; q.inputs['Name'].default_value = name; return q.outputs[0]
    def vec(op, x, y):
        q = g.nodes.new('ShaderNodeVectorMath'); q.operation = op; link(x, q.inputs[0]); link(y, q.inputs[3 if op == 'SCALE' else 1]); return q.outputs[0]
    ob = g.nodes.new('GeometryNodeObjectInfo'); ob.transform_space = 'RELATIVE'; link(gi.outputs[1], ob.inputs[0])
    pos = g.nodes.new('GeometryNodeInputPosition').outputs[0]
    sep = g.nodes.new('ShaderNodeSeparateXYZ'); link(attr('Bind weights'), sep.inputs[0])
    v, term = [], []
    for i in range(3):                          # 曲げた後の、三角形の3つの角
        s = g.nodes.new('GeometryNodeSampleIndex'); s.data_type = 'FLOAT_VECTOR'; s.domain = 'POINT'
        link(ob.outputs['Geometry'], s.inputs[0]); link(pos, s.inputs['Value']); link(attr(f'Vertex {i}', 'INT'), s.inputs['Index'])
        v.append(s.outputs[0]); term.append(vec('SCALE', v[i], sep.outputs[i]))
    new_root = vec('ADD', vec('ADD', term[0], term[1]), term[2])
    e1n, e2n = vec('SUBTRACT', v[1], v[0]), vec('SUBTRACT', v[2], v[0])
    ax = g.nodes.new('FunctionNodeAxesToRotation'); ax.primary_axis = 'Z'; ax.secondary_axis = 'X'
    link(vec('CROSS_PRODUCT', e1n, e2n), ax.inputs[0]); link(e1n, ax.inputs[1])
    ro = g.nodes.new('FunctionNodeRotateRotation'); link(attr('Inverse frame'), ro.inputs[0]); link(ax.outputs[0], ro.inputs[1])
    rv = g.nodes.new('FunctionNodeRotateVector'); link(vec('SUBTRACT', pos, attr('Rest root')), rv.inputs[0]); link(ro.outputs[0], rv.inputs[1])
    sp = g.nodes.new('GeometryNodeSetPosition'); link(gi.outputs[0], sp.inputs[0]); link(vec('ADD', new_root, rv.outputs[0]), sp.inputs['Position']); link(sp.outputs[0], go.inputs[0])
    use(g, sid)

if MODE == 'uv':
    # 面ごとに重ならない小さな UV を割り当て、根元の UV を覚える。あとは標準のノードに任せる
    uv = me.uv_layers.new(name='FurUV'); m = len(me.polygons); side = math.ceil(math.sqrt(m)); L = np.zeros((len(me.loops), 2))
    for i, p in enumerate(me.polygons):
        for j, l in enumerate(p.loop_indices):
            q = 2 * math.pi * (j + .5) / p.loop_total
            L[l] = ((i % side + .5 + .42 * math.cos(q)) / side, (i // side + .5 + .42 * math.sin(q)) / side)
    uv.data.foreach_set('uv', L.ravel()); me.uv_layers.active = uv
    loops = np.array([x.loops for x in me.loop_triangles])
    store('surface_uv_coordinate', 'FLOAT2', (L[loops[t]] * w[:, :, None]).sum(1))
    cu.surface = skin; cu.surface_uv_map = 'FurUV'; skin.add_rest_position_attribute = True
    g, sid, gi, go = group('Follow by UV'); d = g.nodes.new('GeometryNodeDeformCurvesOnSurface')
    g.links.new(gi.outputs[0], d.inputs[0]); g.links.new(d.outputs[0], go.inputs[0]); use(g, sid)

# ---- 確かめる：曲げる前と後で、全部の根元から表面までの距離を測る ----
def measure(label):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(skin, dg); d = fur.evaluated_get(dg).data
    p = np.empty(len(d.points) * 3, 'f'); d.position_data.foreach_get('vector', p)
    gap = [tree.find_nearest(q)[3] for q in p.reshape(-1, K, 3)[:, 0].tolist()]
    print(f'{MODE:>4} {label}  根元と表面の距離  平均 {np.mean(gap):.6f} mm　最大 {np.max(gap):.6f} mm')
measure('曲げる前')
skin.shape_key_add(name='Basis'); key = skin.shape_key_add(name='Bend')
for q in key.data: x, y, z = q.co; q.co = (x + .26 * z, y + .004 * z * z, z - .13 * x)
key.value = 1
measure('曲げた後')
