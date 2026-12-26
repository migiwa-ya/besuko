import bpy as b
from math import radians as rad
from mathutils import Vector, Euler
O=b.ops.object
M=b.ops.mesh
T=b.ops.transform
O.select_all(action='SELECT')
O.delete(use_global=True)
s=b.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
parts=[]
def active():return b.context.object
def mod(obj,t,name=None):return obj.modifiers.new(name or t,t)
def apply(m):O.modifier_apply(modifier=m.name)
def rot(angle,axis):
    if angle:T.rotate(value=rad(angle),orient_axis=axis,orient_type='GLOBAL')
def loft(name,rows,n=16):
    # Each row places one cross section by transforming an extruded face.
    # XYZ centre, two radii, flexion (X) and spread (Z) in degrees.
    M.primitive_circle_add(vertices=n,fill_type='NGON',enter_editmode=True)
    prev=Vector()
    a=h=0
    w=d=1
    for i,(x,y,z,u,v,p,q) in enumerate(rows):
        if i:M.extrude_region()
        rot(-h,'Z');rot(-a,'X')
        T.resize(value=(u/w,v/d,1))
        rot(p,'X');rot(q,'Z')
        pos=Vector((x,y,z))
        T.translate(value=pos-prev)
        prev=pos
        a,h,w,d=p,q,u,v
    M.select_all(action='SELECT')
    M.normals_make_consistent(inside=False)
    O.mode_set(mode='OBJECT')
    obj=active();obj.name=name
    m=mod(obj,'SUBSURF');m.levels=m.render_levels=2
    apply(m)
    parts.append(obj)
    return obj
def bulk(x,y,z,w,d,l,rx=0,ry=0,rz=0):
    M.primitive_uv_sphere_add(segments=32,ring_count=24,location=(x,y,z),rotation=tuple(map(rad,(rx,ry,rz))))
    o=active();o.scale=(w,d,l);parts.append(o)
loft('Carpus',[(x,y,z,u,v,0,0) for z,x,y,u,v in [
(-4,0,0,30.6,27.2), (-1,0,0,30.6,27.2),
    (3,0,0,30.5,27.1),
    (28,0,0,29.3,26.1),
    (48,.3,0,29.9,25.4),
    (57,0,0,31.2,25.6),
    (64,-.4,0,31.9,25.6),
    (73,-.7,0,32.7,24),
    (86,-.5,0,38.5,22.8),
    (99,-2,1,42,21.8),
    (115,-6,1,45,21.5),
    (134,-15,1,39,21.2),
    (146,-16,0,34,20.4),
    (156,-12,0,31,18),
    (163,-7,-1,27,15),
    (170,4,-2,17,12),
    (175,9,-2,11,8),
    (176,10,-2,6,4)]],24)
bulk(22,-11,99,26,16,38,8,29,-10)
bulk(-25,-10,106,21,15,41,1,-19)
bulk(34,-4,106,16,18,30,18,40)
bulk(34,-10,126,23,10,14,10,17)
bulk(-15,-9,144,33,12,14,2,-16)
loft('Pollex',[
(33,-10,102,13,13,24,52),
    (45,-15,119,14,14,30,52),
    (54,-19,128,14,14,32,49),
    (59,-24,135,12.8,12.4,34,29),
    (61,-29,144,12.1,11,40,4),
    (63.7,-33,151,14.4,13.5,55,-22),
    (61,-39,157,13.1,12.4,62,-32),
    (56.5,-44,162,11.8,10.6,59,-38),
    (54,-49,168,11.8,11.1,55,-37),
    (51,-53,174,9.6,9,54,-37),
    (49,-55,176,6.5,6.5,54,-37),
    (48,-56,177,3,3,54,-37)])
loft('Index',[
(9,1,146,12,14,10,0),
    (8,0,159,12,14,15,0),
    (7,-2,169,11.8,14,21,5),
    (9,-8,180,11.6,12.4,26,7),
    (15,-16,196,11.9,12,32,10),
    (19,-20,205,12.8,12.6,43,12),
    (21,-24,209,13.2,12.5,60,15),
    (26,-30,212,11.8,11.3,69,17),
    (35,-43,216,10.6,10.1,75,21),
    (40,-49,218,11.8,11,77,23),
    (43,-54,219,10.1,9.4,80,23),
    (48,-63,221,10,9.4,78,23),
    (50,-68,222,9.1,8.1,74,23),
    (51,-72,223,6.2,5.8,74,23),
    (52,-74,224,3,3,74,23)])
loft('Medius',[
(-10,3,142,13,13,10,0),
    (-10,1,159,13,14,22,0),
    (-13,-4,170,12.7,14,36,0),
    (-14,-15,186,11.8,12.2,40,0),
    (-15,-22,196,12.2,12,52,6),
    (-15,-27,199,13.1,12.8,74,14),
    (-13,-34,200,12,11.4,81,20),
    (-5,-48,203,10.6,10,81,25),
    (1,-54,205,11.9,11.6,95,31),
    (6,-59,203,10.9,10,112,35),
    (13,-66,197,10.4,9.4,119,36),
    (17,-70,194,8.4,7.8,119,36),
    (19,-72,193,6,5,119,36),
    (20,-73,192,3,3,119,36)])
loft('Annularis',[
(-30,1,130,12,13,14,0),
    (-30,0,150,12,13,27,0),
    (-32,-7,161,11.8,12,49,0),
    (-32,-21,174,10.9,11,51,0),
    (-33,-26,178,12.6,12.3,68,6),
    (-32,-32,178,11.5,10.6,88,18),
    (-27,-45,180,9.9,9.6,89,21),
    (-24,-50,180,11.6,11.1,103,30),
    (-20,-55,176,10.4,9.7,121,34),
    (-14,-62,169,9.3,8.5,125,36),
    (-11,-65,166,7.4,7,125,36),
    (-10,-67,165,4.5,4,125,36),
    (-9,-68,164,2,2,125,36)])
loft('Minimus',[
(-43,0,119,10,12,16,0),
    (-45,-2,139,10.6,12,40,0),
    (-46,-11,143,10.5,10.5,66,0),
    (-44,-24,149,9.7,9.6,66,0),
    (-42,-31,151,10.4,10.3,83,14),
    (-41,-37,151,9.2,9,91,26),
    (-36,-44,150,8.7,8.7,96,35),
    (-33,-48,149,9.8,9.4,112,40),
    (-28,-53,144,8.5,8,121,43),
    (-24,-57,141,7.8,7,122,43),
    (-22,-59,139,5.5,5,122,43),
    (-21,-60,138,2.5,2,122,43)])
# metacarpal heads
bulk(9,6,157,12,13,20,14)
bulk(-8,8,155,14,13,21,15)
bulk(-28,6,147,12,13,20,19)
bulk(-41,3,137,11,12,18,20)
bulk(-43,-5,124,11,13,21,18,-13)
bulk(2,-9,79,30,17,19,0,0,-6)
bulk(46,-18,117,14,13,23,27,27)
O.select_all(action='DESELECT')
for o in parts:o.select_set(True)
b.context.view_layer.objects.active=parts[0]
O.join()
hand=active()
hand.name='Right hand'
hand.data.remesh_voxel_size=.51
O.voxel_remesh()
m=mod(hand,'SMOOTH');m.factor=.94;m.iterations=38;apply(m)
O.mode_set(mode="EDIT")
M.select_all(action="SELECT")
M.bisect(plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,use_fill=True)
M.select_linked()
M.select_all(action="INVERT")
M.delete(type="VERT")
O.mode_set(mode="OBJECT")
O.shade_smooth()
m=mod(hand,'DECIMATE');m.ratio=.68;apply(m)
exec(open("/work/src/finish.py").read())
# Calibrate the final height after remeshing.
hand.scale.z=230/229.58
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
