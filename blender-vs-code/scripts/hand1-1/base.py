import bpy as b
from math import radians
O=b.ops.object
M=b.ops.mesh
T=b.ops.transform
O.select_all(action='SELECT')
O.delete()
b.context.scene.unit_settings.system='METRIC'
b.context.scene.unit_settings.scale_length=.001
def mod(o,typ,**kw):
 m=o.modifiers.new(typ,typ)
 for k,v in kw.items():setattr(m,k,v)
 O.modifier_apply(modifier=m.name)
# 各行は押し出す断面の中心、横と縦の半径、X と Z の回転角（度）
def loft(name,rows):
 M.primitive_circle_add(vertices=16,fill_type='NGON')
 o=b.context.object;o.name=name
 O.mode_set(mode='EDIT')
 p=(0,0,0);a=c=0;w=h=1
 def rot(axis,d):
  if d:T.rotate(value=radians(d),orient_axis=axis,orient_type='GLOBAL')
 for i,(x,y,z,u,v,f,g) in enumerate(rows):
  if i:M.extrude_region()
  rot('Z',-c);rot('X',-a)
  T.resize(value=(u/w,v/h,1))
  rot('X',f);rot('Z',g)
  T.translate(value=(x-p[0],y-p[1],z-p[2]))
  p=(x,y,z);a=f;c=g;w=u;h=v
 M.select_all(action='SELECT');M.normals_make_consistent(inside=False)
 O.mode_set(mode='OBJECT')
 mod(o,'SUBSURF',levels=2)
 return o
hand=loft('Manus',[
(-1,0,-6,36,31,0,0),
 (-1,0,0,36,31,0,0),
 (-1,0,25,32.5,29,0,0),
 (-3,0,51,31,26,0,0),
 (-3,0,64,32,28,0,0),
 (-3,-1,73,32,27,0,0),
 (-4,-2,84,35,26,0,0),
 (-5,-3,99,42,24,0,0),
 (-13,-5,119,42,21,0,0),
 (-20,-6,140,37,20,0,0),
 (-22,-7,151,33,19,0,0),
 (-20,-8,160,30,16,0,0),
 (-17,-9,169,24,12,0,0),
 (-10,-9,173,22,7,0,0)])
def bulb(x,y,z,w,d,l,rx=0,ry=0,rz=0):
 M.primitive_uv_sphere_add(segments=32,ring_count=20,location=(x,y,z),rotation=tuple(map(radians,(rx,ry,rz))))
 b.context.object.scale=(w,d,l)
bulb(22,-19,105,25,20,41,12,34)
bulb(-29,-17,108,20,14,43,9,-23)
bulb(-14,-18,86,22,11,20,0,-27)
bulb(28,-18,125,14,13,25,13,64)
# metacarpal arch, first web and heads
bulb(-7,1,131,22,11,37,6,8)
bulb(-11,-16,123,26,12,36,5,17)
bulb(-19,0,125,22,13,32,4,10)
bulb(17,-13,134,13,14,27,12,-48)
bulb(0,3,156,11,7,19,18,0)
bulb(-15,4,158,10,7,18,17,0)
bulb(-33,4,152,10,8,13,14,0)
bulb(-46,1,139,9,10,16,16,0)
bulb(-38,-13,128,20,16,23,10,-19)
loft('Pollex' ,[
 (28, -22, 111, 18, 16, 39, 54),
 (44, -28, 124, 18, 17, 40, 50),
 (50, -31, 132, 15, 15, 36, 39),
 (54, -35, 144, 11.8, 13, 27, 20),
 (57, -38, 155, 13.2, 13, 34, 0),
 (57, -43, 159, 13.5, 13, 48, -28),
 (52, -48, 166, 10.6, 12, 52, -40),
 (49, -52, 171, 11, 11, 50, -40),
 (47, -55, 176, 9, 9, 49, -34),
 (45, -56, 178, 6, 6, 49, -34),
 (44, -56, 179, 3, 3, 49, -34)])
loft('Index',[
 (-1, -6, 137, 12, 14, 14, 0),
 (-2, -8, 163, 14, 16, 19, 0),
 (0, -12, 172, 12.0, 13, 27, 5),
 (6, -20, 188, 12.1, 12, 30, 8),
 (9, -24, 198, 12.6, 12, 38, 15),
 (13, -28, 205, 12.6, 12, 53, 23),
 (18, -34, 210, 10.6, 11, 62, 26),
 (26, -44, 215, 9.7, 9.7, 63, 28),
 (30, -48, 217, 10.5, 10.5, 66, 26),
 (35, -54, 218, 8.8, 9, 80, 24),
 (41, -64, 220, 9.5, 9.0, 67, 24),
 (46, -70, 222, 8.7, 8.0, 65, 24),
 (48, -74, 224, 6, 5.5, 63, 24),
 (49, -77, 225, 3, 2.5, 63, 24)])
loft('Medius',[
 (-14, -5, 148, 14, 16, 10, 0),
 (-15, -7, 166, 14, 16, 15, 0),
 (-18, -12, 178, 11.5, 13, 24, -7),
 (-22, -19, 187, 11.5, 12, 33, -8),
 (-22, -24, 192, 12.4, 12.5, 45, 0),
 (-21, -30, 195, 12.4, 12.4, 70, 11),
 (-16, -38, 198, 9.8, 10, 83, 21),
 (-7, -49, 201, 9.8, 10.2, 86, 32),
 (1, -54, 204, 11.5, 11.5, 96, 37),
 (6, -59, 203, 11.3, 11, 114, 44),
 (15, -65, 197, 9.6, 9.5, 125, 40),
 (20, -68, 195, 9, 9, 125, 40),
 (22, -70, 193, 7, 7, 125, 40),
 (23, -71, 192, 3, 3, 125, 40)])
loft('Anularis',[
 (-29, -6, 138, 14, 16, 10, 0),
 (-30, -8, 156, 13, 16, 18, -9),
 (-36, -13, 165, 12, 12, 27, -14),
 (-38, -21, 169, 11.5, 11, 38, -16),
 (-38, -26, 172, 11.8, 11.8, 51, -7),
 (-36, -31, 174, 11.8, 11.8, 76, 9),
 (-30, -39, 176, 10, 9.9, 87, 31),
 (-21, -48, 178, 9.7, 10, 91, 32),
 (-15, -53, 179, 10.8, 11, 103, 40),
 (-10, -58, 178, 10, 10, 123, 48),
 (-1, -64, 171, 9, 9, 130, 50),
 (2, -67, 168, 8, 8, 130, 50),
 (3, -69, 167, 4, 4, 130, 50),
 (4, -70, 166, 2, 2, 130, 50)])
loft('Minimus',[
 (-42, -7, 124, 12, 16, 6, 0),
 (-46, -8, 139, 12, 15, 17, -11),
 (-47, -14, 143, 11, 10, 34, -10),
 (-47, -21, 145, 10, 10, 49, -9),
 (-45, -26, 147, 10.3, 10.7, 67, 0),
 (-43, -31, 148, 9.9, 9.7, 82, 15),
 (-37, -40, 150, 8.5, 8.6, 89, 32),
 (-31, -45, 152, 9.6, 9.8, 99, 39),
 (-27, -49, 152, 9, 9, 117, 48),
 (-20, -55, 146, 8.1, 8.1, 125, 53),
 (-15, -58, 143, 6.8, 6.8, 125, 53),
 (-13, -60, 141, 3, 3, 125, 53)])
O.select_all(action='SELECT');b.context.view_layer.objects.active=hand;O.join()
hand.data.remesh_voxel_size=.54
O.voxel_remesh()
O.mode_set(mode="EDIT")
M.select_all(action="SELECT")
M.separate(type="LOOSE")
O.mode_set(mode="OBJECT")
hand=max(b.context.selected_objects,key=lambda obj:len(obj.data.polygons))
for obj in list(b.context.selected_objects):
 if obj!=hand:b.data.objects.remove(obj,do_unlink=True)
b.context.view_layer.objects.active=hand
mod(hand,'SMOOTH',factor=1.25,iterations=23)
hand.data.use_mirror_x=False
b.ops.wm.save_as_mainfile(filepath='/tmp/base.blend')
