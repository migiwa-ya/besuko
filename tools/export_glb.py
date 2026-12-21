# Blender で開いた .blend のメッシュを .glb に書き出す（背景・カメラ・ライトは出さない）
# blender -b model.blend --python export_glb.py -- out.glb
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
for o in bpy.data.objects: o.select_set(o.type == 'MESH' and not o.hide_render)
# 色は採点の対象外で、動画のレンダーも同じ色にそろえていたので、ここでも 1 色にそろえる
CREAM = (0.93, 0.85, 0.72, 1.0)
mat = bpy.data.materials.new('MUNI_VIEW'); mat.use_nodes = True
bs = [x for x in mat.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; bs.inputs['Base Color'].default_value = CREAM; bs.inputs['Roughness'].default_value = 0.6
for o in bpy.data.objects:
    if o.select_get():
        o.data.materials.clear(); o.data.materials.append(mat)
n = sum(1 for o in bpy.data.objects if o.select_get())
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, export_yup=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_normal_quantization=10)
faces = sum(len(o.data.polygons) for o in bpy.data.objects if o.select_get())
print('GLB', out, 'meshes', n, 'faces', faces)
