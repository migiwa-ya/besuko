import bpy as b
from mathutils import Vector, Matrix
from math import radians
O=b.ops.object
M=b.ops.mesh
C=b.context
O.select_all(action='SELECT')
O.delete()
C.preferences.filepaths.save_version=0
C.scene.unit_settings.system='METRIC'
C.scene.unit_settings.scale_length=.001
C.scene.unit_settings.length_unit='MILLIMETERS'

def mod(o,name,kind,**kw):
    m=o.modifiers.new(name,kind)
    for k,v in kw.items():setattr(m,k,v)
    return m

# 各行は断面の中心と二つの半径。円の面を順に押し出す。

def loft(name,rows,n=24):
    x,y,z,w,d=rows[0]
    M.primitive_circle_add(vertices=n,radius=1,fill_type='NGON',location=(x,y,z))
    o=C.object
    o.name=name
    O.mode_set(mode='EDIT')
    b.ops.transform.resize(value=(w,d,1))
    for a,h,t,u,v in rows[1:]:
        M.extrude_region_move(TRANSFORM_OT_translate={'value':(a-x,h-y,t-z)})
        b.ops.transform.resize(value=(u/w,v/d,1))
        x,y,z,w,d=a,h,t,u,v
    M.select_all(action='SELECT')
    M.normals_make_consistent()
    O.mode_set(mode='OBJECT')
    mod(o,'Contour','SUBSURF',levels=2,render_levels=2)
    return o

base=loft('Carpus',[(-5.6,0,-5,37.5,31),(-5.6,0,0,37.5,31),(-5,0,30,33,28),(-6,0,53,32.5,27),(-6,0,65,33,27),(-6,1,73,33,26),(-7,2,85,36,25),(-11,3,106,43,22),(-19,4,126,45,20),(-23,3,142,39,18),(-22,1,155,36,17),(-18,-1,165,31,15),(-12,-2,171,26,12),(-10,-2,175,17,8),(-10,-2,176,8,4)])
O.transform_apply(location=True,rotation=True,scale=True)
parts=[]

def ball(name,p,s,rot=(0,0,0)):
    M.primitive_uv_sphere_add(segments=32,ring_count=20,location=p)
    o=C.object
    o.scale=s
    o.name=name
    o.rotation_euler=tuple(map(radians,rot))
    parts.append(o)
    return o
ball('Thenar',(19,-14,105),(24.5,20.5,40.5),(-13,29,-7))
ball('Hypothenar',(-31,-10,108),(24,15,45),(6,-26,0))
ball('Heel',(-10,-11,83),(28.5,16,24),(0,-20,0))
ball('Web',(22,-13,127.8),(26,13,14),(0,13,0))
ball('Transverse pad',(-23,-8,148),(37,11,16),(0,-25,0))
ball('Ulna',(-24,8,63),(9,13,15))
ball('Radius',(17,6,67),(10,14,16))
ball('Outer palm',(-49,1,129),(15,16,27),(0,-21,0))
ball('Abductor',(28,-9,107),(13,15,33),(-26,38,0))
for x,y,z,r in [(-5,4,163,12.8),(-23,4.5,162,13),(-40,4,152,12),(-53,3,141,10)]:
    ball('Head',(x,y,z),(r,r,r*1.52))
ball('Adductor',(16,-4,116),(11,14,28),(-10,40,0))
ball('Ulnar pad',(-52,-8,125),(13.4,12,24),(12,-18,0))
ball('Carpal pads',(2,-12,84),(26,15,22),(-12,27,0))

# 指の芯。各点の最後の数がベベル半径 (mm)。

def path(name,pts):
    c=b.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.resolution_u=8
    s=c.splines.new('BEZIER')
    s.bezier_points.add(len(pts)-1)
    s.radius_interpolation='BSPLINE'
    for p,(x,y,z,r) in zip(s.bezier_points,pts):
        p.co=(x,y,z)
        p.radius=r
        p.handle_left_type=p.handle_right_type='AUTO'
    o=b.data.objects.new(name,c)
    C.collection.objects.link(o)
    return o

fingers=[
('Index', [(-6,2,151,14),
        (-6,-3,169,13.5),
        (-2.5,-13,188,13.2),
        (1,-21,205,12.2),
        (5,-26,211,12),
        (11.5,-39,219.6,9.4),
        (18,-47,221.3,9.9),
        (23.2,-55,222,9.4),
        (29,-64,222.6,8.8),
        (34,-69,223,6.7),
        (36.5,-72,223,3),
        (37.6,-72.8,223,.6)]),
('Middle',[(-21,4,149,13),
        (-26,-1,171,13.3),
        (-29,-11,190,12.4),
        (-30,-22,201,12.8),
        (-27,-30,204,11.6),
        (-22,-41,207,10.7),
        (-16,-49,208,11),
        (-7,-54,204,10.3),
        (1,-60,199,9.6),
        (6,-63,196,8.2),
        (10,-65,194,4.5),
        (11,-65.5,193,0.6)]),
('Ring',[(-38,2,138,12),
        (-42,-3,156,11.8),
        (-44.6,-19,172,10.8),
        (-45.8,-31,180,11.5),
        (-41,-37,182,10.8),
        (-36,-45,185,10),
        (-32,-52,184,10.7),
        (-24,-56,177,9.9),
        (-18,-61,171,9),
        (-14,-64,167,7.6),
        (-10,-66,164,4),
        (-9,-66.5,163,.5)]),
('Little',[(-46,2,118,10),
        (-55,-4,137,10.9),
        (-54,-24,148,9.7),
        (-52.5,-35,151.5,10),
        (-50,-41,154,9),
        (-46,-47,157,8.4),
        (-42,-51,157,8.7),
        (-36,-55,152,8.1),
        (-29,-59,146,7.6),
        (-26,-61,144,6.3),
        (-24,-62,142,3),
        (-23.4,-62.5,141.5,.5)]),
('Thumb',[(19,-11,99,17),
        (33,-18,114,16),
        (45,-23,129,14.4),
        (49.5,-30,144,12),
        (51,-40,154,13.7),
        (48,-46,157,13),
        (43,-51,162,11.8),
        (39,-56,168,11),
        (36,-59,173,8.8),
        (34,-60,176,6),
        (33,-61,177.5,3),
        (33,-61,178,.6)])]
curves=[]
for (name,pts),(dx,dz) in zip(fingers,[(6.5,-3.55),(4.6,-2.7),(4.5,-3.4),(2.3,-4.1),(5,.2)]):
    curves.append(path(name,pts[:5]+[(x+dx,y,z+dz,r*1.09) for x,y,z,r in pts[5:]]))

g=b.data.node_groups.new('Hand • living sections','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')

def node(t,x,y):
    n=g.nodes.new(t)
    n.location=(x,y)
    return n
link=g.links.new
join=node('GeometryNodeJoinGeometry',500,100)
link(node('NodeGroupInput',200,400).outputs[0],join.inputs[0])
profile=node('GeometryNodeCurvePrimitiveCircle',-100,200)
profile.inputs['Resolution'].default_value=40
for i,o in enumerate(curves+parts):
    inf=node('GeometryNodeObjectInfo',-500,-290*i)
    inf.label=o.name
    inf.inputs['Object'].default_value=o
    inf.transform_space='RELATIVE'
    out=inf.outputs['Geometry']
    if o in curves:
        tube=node('GeometryNodeCurveToMesh',100,-290*i)
        tube.inputs['Fill Caps'].default_value=True
        link(node('GeometryNodeInputRadius',-130,-290*i).outputs[0],tube.inputs['Scale'])
        link(out,tube.inputs['Curve'])
        link(profile.outputs[0],tube.inputs['Profile Curve'])
        out=tube.outputs[0]
    link(out,join.inputs[0])
    o.hide_render=True
    o.hide_set(True)
link(join.outputs[0],node('NodeGroupOutput',750,100).inputs[0])
mod(base,'Anatomy','NODES',node_group=g)
mod(base,'Skin','REMESH',mode='VOXEL',voxel_size=.59,use_smooth_shade=True)

# Remove isolated fragments after voxel fusion.

g=b.data.node_groups.new('Connected skin','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
link=g.links.new
islands=node('GeometryNodeInputMeshIsland',-600,0)
count=node('GeometryNodeAccumulateField',-380,0)
count.data_type='INT'
count.domain='POINT'
count.inputs['Value'].default_value=1
link(islands.outputs[0],count.inputs['Group ID'])
small=node('ShaderNodeMath',-160,0)
small.operation='LESS_THAN'
small.inputs[1].default_value=1000
link(count.outputs['Total'],small.inputs[0])
remove=node('GeometryNodeDeleteGeometry',60,200)
remove.domain='POINT'
link(node('NodeGroupInput',-200,300).outputs[0],remove.inputs[0])
link(small.outputs[0],remove.inputs['Selection'])
link(remove.outputs[0],node('NodeGroupOutput',300,200).inputs[0])
mod(base,'Single shell','NODES',node_group=g)
mod(base,'Blend','SMOOTH',factor=1.4,iterations=39)

# Curves drawn on the hand and fitted to the skin in Geometry Nodes.

g=b.data.node_groups.new('Palmar and dorsal relief','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
link=g.links.new
skin=node('NodeGroupInput',-1050,600).outputs[0]
normal=node('GeometryNodeInputNormal',700,500).outputs[0]
total=None
row=0

# ガイドを肌の上に投影し、ガイドまでの距離で変位の幅を決める。

# 正ならすじなどの隆起、負ならしわ。変位はジオメトリノードで行う。

def relief(name,lines,width,height):
    global total,row
    y=-row*850
    row+=1
    c=b.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.resolution_u=20
    for pts in lines:
        s=c.splines.new('BEZIER')
        s.bezier_points.add(len(pts)-1)
        for p,pt in zip(s.bezier_points,pts):
            p.co=pt
            p.handle_left_type=p.handle_right_type='AUTO'
    obj=b.data.objects.new(name,c)
    C.collection.objects.link(obj)
    obj.hide_render=True
    obj.hide_set(True)
    info=node('GeometryNodeObjectInfo',-1430,y)
    info.label=name
    info.inputs['Object'].default_value=obj
    wire=node('GeometryNodeCurveToMesh',-850,y)
    link(info.outputs['Geometry'],wire.inputs[0])
    proj=node('GeometryNodeProximity',-850,y-170)
    link(skin,proj.inputs[0])
    fit=node('GeometryNodeSetPosition',-620,y)
    link(wire.outputs[0],fit.inputs[0])
    link(proj.outputs['Position'],fit.inputs['Position'])
    near=node('GeometryNodeProximity',-400,y)
    near.target_element='EDGES'
    link(fit.outputs[0],near.inputs[0])
    fall=node('ShaderNodeMapRange',-180,y)
    fall.interpolation_type='SMOOTHSTEP'
    link(near.outputs['Distance'],fall.inputs['Value'])
    fall.inputs['From Max'].default_value=width
    fall.inputs['To Min'].default_value=height
    fall.inputs['To Max'].default_value=0
    value=fall.outputs[0]
    if name not in ('Nail folds','Nail plates'):

        # Fade at both ends using distance along each guide spline.
        fac=node('GeometryNodeSplineParameter',-1810,y-420)
        mid=node('ShaderNodeMath',-1630,y-420)
        mid.operation='SUBTRACT'
        link(fac.outputs[0],mid.inputs[0])
        mid.inputs[1].default_value=.5
        dist=node('ShaderNodeMath',-1420,y-420)
        dist.operation='ABSOLUTE'
        link(mid.outputs[0],dist.inputs[0])
        save=node('GeometryNodeStoreNamedAttribute',-1120,y-110)
        save.data_type='FLOAT'
        save.domain='POINT'
        save.inputs['Name'].default_value='tip'
        link(info.outputs['Geometry'],save.inputs[0])
        link(dist.outputs[0],save.inputs['Value'])
        link(save.outputs[0],wire.inputs[0])
        nearest=node('GeometryNodeSampleNearest',-600,y-220)
        nearest.domain='POINT'
        link(fit.outputs[0],nearest.inputs[0])
        attr=node('GeometryNodeInputNamedAttribute',-600,y-400)
        attr.data_type='FLOAT'
        attr.inputs[0].default_value='tip'
        sample=node('GeometryNodeSampleIndex',-390,y-230)
        sample.data_type='FLOAT'
        sample.domain='POINT'
        link(fit.outputs[0],sample.inputs[0])
        link(attr.outputs[0],sample.inputs['Value'])
        link(nearest.outputs[0],sample.inputs['Index'])
        fade=node('ShaderNodeMapRange',30,y-190)
        fade.interpolation_type='SMOOTHSTEP'
        link(sample.outputs[0],fade.inputs[0])
        fade.inputs[1].default_value=.18
        fade.inputs[2].default_value=.5
        fade.inputs[3].default_value=1
        fade.inputs[4].default_value=0
        mul=node('ShaderNodeMath',220,y)
        mul.operation='MULTIPLY'
        link(fade.outputs[0],mul.inputs[0])
        link(value,mul.inputs[1])
        value=mul.outputs[0]
    if total:
        add=node('ShaderNodeMath',100+row*110,y)
        add.operation='ADD'
        link(total,add.inputs[0])
        link(value,add.inputs[1])
        value=add.outputs[0]
    total=value

def finish():
    scale=node('ShaderNodeVectorMath',1600,0)
    scale.operation='SCALE'
    link(normal,scale.inputs[0])
    link(total,scale.inputs['Scale'])
    shape=node('GeometryNodeSetPosition',1800,0)
    link(skin,shape.inputs[0])
    link(scale.outputs[0],shape.inputs['Offset'])
    link(shape.outputs[0],node('NodeGroupOutput',2050,0).inputs[0])
    mod(base,'Creases and tendons','NODES',node_group=g)

# 指節に合わせて爪やしわのガイドを置くためのローカル座標系。

def frame(axis,up):
    z=Vector(axis).normalized()
    x=Vector(up).cross(z).normalized()
    return Matrix((x,z.cross(x),z)).transposed()
nails=[]
plates=[]

for center,axis,up,w,l,d in [
    ((37.5,-65,219.5),(12,-17,2),(-.48,-.56,.63),7.5,9.2,9),
    ((6.7,-61,196),(16,-10,-10),(.17,-.68,.75),7.4,9.1,9.6),
    ((-12.5,-62,166),(14,-10,-14),(.26,-.71,.73),7.1,8.6,9),
    ((-26,-60,141),(12,-6,-10),(.30,-.69,.74),6,7.3,7.5),
    ((44,-56,169),(-10,-11,15),(.67,-.73,.13),8.3,10.2,12)]:
    R=frame(axis,up)

    def local(x,y,z):return Vector(center)+R@Vector((x,y,z))
    nails.append([local(x*w,d*y,z*l) for x,z,y in [(-.81,.90,.66),(-1,.57,.68),(-1,-.43,.77),(-.76,-.87,.94),(0,-1.03,1.07),(.76,-.87,.94),(1,-.43,.77),(1,.57,.68),(.81,.9,.66),(0,1.04,.74),(-.81,.90,.66)]])
    plates.append([local(0,d,-l*.65),local(0,d,0),local(0,d*.85,l*.78)])

relief('Nail folds',nails,1.02,-.44)

relief('Nail plates',plates,6.4,.19)

relief('Palmar flexion',[
    [(13,-16,151),(2,-17,138),(-4,-18,118),(-3,-23,102),(4,-26,87),(18,-23,75)],
    [(7,-17,154),(-7,-17,141),(-20,-16,124),(-30,-21,107),(-45,-21,91)],
    [(-10,-19,163),(-19,-19,142),(-27,-17,131),(-36,-19,122),(-47,-21,116),(-59,-14,110)],
    [(-32,-18,71),(-17,-25,65),(-8,-27,66),(-1,-26,69),(10,-24,74),(26,-16,79)],
    [(26,-27,135),(32,-32,127),(43,-34,119)],
    [(-13,-17,171),(-4,-18,169),(6,-16,170)],
    [(-58,-15,132),(-48,-18,136),(-42,-17,143)]
    ],1.72,-.64)

relief('Extensors',[
    [(-5,27,54),(-5,26,79),(-3,24,101),(-4,22,128),(-2,20,153),(0,19,167)],
    [(-10,27,57),(-10,26,78),(-11,25,101),(-16,23,134),(-21,19,163)],
    [(-16,25,50),(-14,25,75),(-20,24,103),(-31,21,131),(-39,17,152)],
    [(-23,22,61),(-19,23,75),(-26,22,98),(-42,18,124),(-53,14,141)],
    [(8,24,72),(17,19,89),(31,8,107),(43,-6,127)],
    [(-4,-30,16),(-1,-29,35),(1,-27,49),(0,-27,61),(-4,-27,74)],
    [(7,-26,15),(10,-25,38),(12,-24,55),(17,-21,74)]
    ],6.1,1.12)
creases=[]
crowns=[]

for center,axis,up,r in [
    ((3,-24,209),(10,-18,18),(-.1,.64,.78),12),
    ((-28,-26,202),(9,-20,11),(-.25,.36,.87),12),
    ((-44,-32,181),(11,-19,9),(-.19,.35,.94),11),
    ((-53,-36,153),(10,-16,6),(-.22,.29,.96),9),
    ((24,-47,218),(13,-18,3),(-.21,.2,.94),10),
    ((-12,-49,206),(15,-13,-5),(.01,-.14,1),10),
    ((-27.5,-52,180),(15,-12,-8),(.1,-.28,1),9.5),
    ((-40,-51,152),(14,-9,-6),(.06,-.22,1),8),
    ((52,-42,156),(-4,-14,14),(.95,.2,.37),13)]:
    R=frame(axis,up)

    def at(x,h,z):return Vector(center)+R@Vector((x*r,h*r,z))
    crowns.append([at(-.92,.55,0),at(-.36,.95,1),at(.25,1,1),at(.94,.5,0)])
    for t in [-3.6,-1,1.2,3.4]:
        creases.append([at(-1,.38,t-1),at(-.63,.79,t),at(-.16,1,t+.6+t*.13),at(.49,.88,t),at(.95,.42,t-.8)])
    creases.append([at(-1,-.2,0),at(-.64,-.64,0),at(0,-.85,0),at(.7,-.68,.6),at(1,-.25,1)])

relief('Joint heads',crowns,8.1,.87)

relief('Joint folds',creases,1.03,-.29)

relief('Secondary folds',[
    [(-28,-22,65),(-18,-25,61),(-10,-27,61),(1,-26,65),(17,-24,71)],
    [(-29,-24,58),(-14,-26,57),(-2,-27,60),(14,-26,64)],
    [(-18,-22,107),(-16,-21,92),(-19,-22,79),(-28,-19,72)],
    [(-19,-19,136),(-14,-17,124),(-11,-21,108),(-12,-24,91)],
    [(-6,-21,124),(-7,-21,106),(0,-26,92),(9,-27,85)],
    [(20,-25,138),(34,-33,124),(45,-34,113)],
    [(23,-28,139),(36,-34,128),(48,-35,117)],
    [(29,-31,148),(38,-37,139),(50,-39,136),(58,-32,137)],
    [(29,-33,143),(38,-37,136),(49,-37,133),(57,-31,134)],
    [(-16,-18,174),(-6,-19,171),(2,-18,172),(10,-15,174)],
    [(-16,-18,167),(-7,-18,168),(4,-16,166)],
    [(-55,-17,120),(-44,-19,122),(-35,-18,127),(-25,-17,129)],
    [(-57,-12,108),(-45,-21,116),(-34,-18,121)]
    ],1.25,-.30)


relief('Thenar and hypothenar folds',[
    [(18,-31,130),(28,-34,119),(37,-32,113),(46,-29,110)],
    [(28,-33,141),(37,-36,126),(44,-36,120),(51,-32,117)],
    [(22,-30,147),(33,-34,131),(39,-36,126),(54,-33,120)],
    [(34,-32,151),(40,-39,143),(49,-42,140),(61,-33,143)],
    [(37,-38,157),(42,-44,149),(52,-46,146),(61,-40,148)],
    [(41,-36,131),(50,-36,128),(59,-31,129)],
    [(6,-27,125),(15,-33,116),(29,-34,109),(41,-29,103)],
    [(1,-27,118),(9,-31,109),(16,-34,103),(36,-30,93)],
    [(-1,-25,112),(9,-32,100),(21,-33,93),(32,-29,90)],
    [(0,-26,109),(5,-29,100),(17,-31,89),(27,-28,85)],
    [(6,-31,120),(19,-35,126),(30,-32,137)],
    [(4,-30,116),(14,-33,122),(25,-34,129)],
    [(-4,-22,140),(-8,-21,124),(-6,-23,108),(-2,-26,96)],
    [(-21,-18,128),(-16,-21,114),(-8,-24,101),(5,-26,82)],
    [(-27,-21,115),(-16,-23,103),(-7,-26,89),(-2,-27,77)],
    [(-40,-23,88),(-31,-25,92),(-23,-24,103),(-19,-20,115)],
    [(-42,-20,90),(-35,-25,94),(-30,-26,101)],
    [(-39,-19,83),(-29,-25,87),(-23,-24,95)],
    [(-54,-18,103),(-42,-23,110),(-34,-24,114)],
    [(-60,-13,123),(-52,-18,125),(-45,-20,129)],
    [(-58,-14,127),(-51,-19,129),(-43,-18,136)],
    [(-25,-22,59),(-16,-25,54),(-3,-27,51),(6,-26,51)],
    [(-27,-21,77),(-17,-26,76),(-8,-26,80),(0,-27,87)],
    [(-17,-19,169),(-6,-19,168),(8,-15,163)],
    [(-12,-19,174),(-6,-19,172),(5,-17,169),(11,-13,170)]
    ],1.04,-.17)

relief('Palmar pads',[
    [(-51,-21,106),(-43,-22,110),(-30,-23,117),(-18,-21,129)],
    [(-36,-23,94),(-26,-24,104),(-19,-21,117),(-9,-19,131)],
    [(-27,-23,72),(-12,-26,72),(1,-27,76),(13,-26,83)],
    [(0,-25,97),(3,-30,111),(9,-31,123),(23,-31,134)],
    [(33,-34,121),(40,-36,129),(50,-37,133),(57,-30,130)]
    ],8.7,.93)


relief('Dorsal joint lines',[
    [(-16,13,169),(-6,18,167),(3,16,168),(9,10,172)],
    [(-16,12,167),(-6,18,165),(4,16,166),(10,10,170)],
    [(-35,13,165),(-26,18,162),(-17,17,163),(-12,14,167)],
    [(-35,12,163),(-26,18,160),(-17,17,161),(-12,14,165)],
    [(-51,11,154),(-44,16,152),(-34,15,152),(-30,14,157)],
    [(-60,9,144),(-56,14,141),(-48,16,141),(-43,14,144)],
    [(-26,19,67),(-12,26,68),(5,26,68),(18,20,73)],
    [(-24,22,64),(-13,26,65),(3,26,65),(18,20,70)],
    [(-21,21,70),(-7,27,71),(6,26,72),(20,19,77)]
    ],1.24,-.17)

relief('Basal flexion',[
    [(-16,-17,176),(-10,-19,172),(-4,-19,171),(5,-17,172),(9,-11,174)],
    [(-15,-16,172),(-10,-18,170),(-4,-17,169),(5,-16,168),(9,-10,170)],
    [(-11,-18,155),(-4,-19,154),(2,-18,154),(11,-13,155)],
    [(-54,-21,148),(-49,-23,144),(-43,-24,141),(-40,-19,140)],
    [(33,-46,154),(40,-52,150),(49,-53,149),(59,-48,151)],
    [(34,-46,151),(41,-50,148),(51,-53,147),(60,-45,150)]
    ],1.37,-.38)

finish()

mod(base,'Budget','DECIMATE',ratio=.8)
M.primitive_cube_add(size=300,location=(0,0,-150))
cut=C.object
cut.name='Cut at zero'
cut.hide_set(True)
cut.hide_render=True
mod(base,'Forearm plane','BOOLEAN',object=cut,operation='DIFFERENCE',solver='FLOAT')

# The cut is at the origin. Scale from this plane after all relief has been made.

g=b.data.node_groups.new('Height in millimetres','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
link=g.links.new
hand=node('NodeGroupInput',-900,200).outputs[0]
box=node('GeometryNodeBoundBox',-700,0)
link(hand,box.inputs[0])
xyz=node('ShaderNodeSeparateXYZ',-500,0)
link(box.outputs['Max'],xyz.inputs[0])
height=node('ShaderNodeMath',-300,0)
height.operation='DIVIDE'
height.inputs[0].default_value=230
link(xyz.outputs['Z'],height.inputs[1])
size=node('ShaderNodeCombineXYZ',-100,0)
size.inputs[0].default_value=size.inputs[1].default_value=1
link(height.outputs[0],size.inputs['Z'])
measure=node('GeometryNodeTransform',120,230)
link(hand,measure.inputs['Geometry'])
link(size.outputs[0],measure.inputs['Scale'])
link(measure.outputs[0],node('NodeGroupOutput',370,230).inputs[0])
mod(base,'230 mm','NODES',node_group=g)
C.view_layer.objects.active=base
base.select_set(True)
for area in C.screen.areas:
    if area.type=='VIEW_3D':
        region=area.spaces.active.region_3d
        region.view_location=(0,0,115)
        region.view_distance=355
        region.view_rotation=(.70710678,.70710678,0,0)
        region.view_perspective='ORTHO'
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
