# 作品の OBJ を、ブラウザ用の軽い .glb にする（面を減らし、灰色1色）。
# blender -b --factory-startup -P export_obj_glb.py -- 三角形の上限 in.obj out.glb [in.obj out.glb ...]
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]; cap = int(a[0])
for src, out in zip(a[1::2], a[2::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=src, forward_axis='Y', up_axis='Z', global_scale=.01)
    objs = [o for o in bpy.data.objects if o.type == 'MESH']
    m = bpy.data.materials.new('grey'); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.42, .42, .42, 1); b.inputs['Roughness'].default_value = .65
    tri = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        if tri > cap:
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = cap / tri; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(45))
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_normal_quantization=10)
    print('GLB', out, tri, sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons))
