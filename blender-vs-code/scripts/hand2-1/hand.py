import bpy as b

from math import radians as rad

from mathutils import Vector, Euler
O=b.ops.object
M=b.ops.mesh
T=b.ops.transform
C=b.context
O.select_all(action='SELECT')
O.delete(use_global=False)
C.scene.unit_settings.system='METRIC'
C.scene.unit_settings.scale_length=.001
C.scene.unit_settings.length_unit='MILLIMETERS'
b.context.preferences.edit.use_global_undo=False

def active(o):
    O.select_all(action='DESELECT')
    o.select_set(True)
    C.view_layer.objects.active=o

def mod(o,typ,**kw):
    m=o.modifiers.new(typ,typ)
    for k,v in kw.items():setattr(m,k,v)
    return m

def apply(o,m):
    active(o)
    O.modifier_apply(modifier=m.name)

def ball(loc,size,angles=(0,0,0)):
    M.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc)
    o=C.object
    o.scale=size
    o.rotation_euler=Euler(tuple(map(rad,angles)))
    return o

def rotate(angles,sign):
    for i in (range(3) if sign==1 else reversed(range(3))):
        if angles[i]:T.rotate(value=sign*rad(angles[i]),orient_axis='XYZ'[i],orient_type='GLOBAL')

def loft(name,rows):
    # extrude elliptical sections, pivot at selection median
    M.primitive_circle_add(vertices=24,fill_type='NGON',enter_editmode=True)
    pos=Vector((0,0,0)); a=(0,0,0); w=h=1
    for j,(x,y,z,ww,hh,*rot) in enumerate(rows):
        if j:M.extrude_region()
        rotate(a,-1)
        T.resize(value=(ww/w,hh/h,1))
        a=tuple(rot)+(0,)*(3-len(rot))
        rotate(a,1)
        p=Vector((x,y,z))
        T.translate(value=p-pos)
        pos=p;w=ww;h=hh
    M.select_all(action='SELECT')
    M.normals_make_consistent(inside=False)
    O.mode_set(mode='OBJECT')
    o=C.object;o.name=name
    apply(o,mod(o,'SUBSURF',levels=2))
    return o

# forearm, carpus, metacarpal arch
body=loft('Manus',[
    (0,0,0,33,33),
    (0,0,.4,34.65,34),
    (0,0,2,34.65,34),
    (0,0,25,31.7,32),
    (-1,0,45,30.1,30),
    (-2,-1,59,31,30),
    (-2,-1,67,30.5,29),
    (-4,-2,76,33,28),
    (-3,-3,91,40,26),
    (-10,-4,109,43,25,0,-9,10),
    (-18,-7,126,38,22,0,-17,15),
    (-21,-9,140,35,20,0,-22,15),
    (-21,-10,150,33,18,0,-24,15),
    (-21,-10,155,31,13,0,-24,15),
    (-21,-10,158,26,8,0,-24,15)
])

# thenar and hypothenar masses
ball((19,-21,103),(23,22,36),(15,20,-10))
ball((24,-12,109),(18,17,31),(23,27,0))
ball((-30,-21,105),(19,16,36),(14,-22,14))
ball((-11,-15,84),(23,14,24))
ball((-22,14,65),(8,8,16))

# fingers. rows: center, width and depth radii, curl, lean, turn
loft('Index',[
    (-2, 0, 145, 14, 14),
    (-.8, -1, 162, 13.2, 15, 14),
    (.8, -7, 174, 12.2, 13.5, 25),
    (3.4, -16, 189, 11.3, 12.3, 30),
    (4, -22, 197, 12.1, 13, 37),
    (7, -27, 201, 12, 12.3, 53, 0, 25),
    (11, -35, 205, 10.2, 11.7, 66, 0, 31),
    (16, -45, 210.5, 9.9, 11.4, 65, 0, 30),
    (20, -50, 214, 10.7, 11.3, 66, 0, 28),
    (24, -55, 215, 9.7, 10.2, 74, 0, 26),
    (29, -64, 216, 9.1, 10, 85, 0, 25),
    (32, -69, 218, 8.35, 8.9, 85, 0, 25),
    (35, -73, 219, 6, 6.2, 85, 0, 25),
    (36, -75, 220, 2, 2, 85, 0, 25)
])
loft('Middle',[
    (-21, -7, 143, 14, 15),
    (-21, -12, 159, 13, 16, 18),
    (-23, -20, 173, 11.5, 13, 32),
    (-25, -30, 186, 11.1, 12, 40),
    (-26, -35, 190, 11.8, 12.3, 46),
    (-25, -40, 193, 12, 12.2, 70, 0, 19),
    (-20, -46, 194, 10.4, 11.8, 84, 0, 28),
    (-14, -56, 197, 10.1, 11.15, 82, 0, 32),
    (-9, -62, 199, 11, 11.2, 90, 0, 36),
    (-5, -66, 198, 10.5, 10.4, 106, 0, 40),
    (2, -73, 194, 9.65, 10.25, 119, 0, 42),
    (7, -78, 190, 9.35, 9.2, 120, 0, 42),
    (10, -81, 189, 6, 6.6, 120, 0, 42),
    (11, -82, 188, 2, 2, 120, 0, 42)
])
loft('Ring',[
    (-37, -14, 130, 13, 13),
    (-38, -18, 145, 12, 15, 24),
    (-39, -26, 156, 10.7, 12, 42),
    (-40, -36, 166, 10.4, 11.4, 47),
    (-40, -41, 171, 11.25, 11.85, 60),
    (-39, -46, 172, 10.8, 11, 82, 0, 20),
    (-34, -53, 172, 9.5, 10.5, 90, 0, 32),
    (-30, -59, 173, 9.6, 10.3, 91, 0, 36),
    (-26, -63, 173, 10.6, 10.6, 104, 0, 40),
    (-22, -67, 169, 9.5, 9.7, 125, 0, 43),
    (-16, -72, 163, 9.1, 9.6, 132, 0, 45),
    (-11, -76, 159, 8.3, 8.4, 132, 0, 45),
    (-8, -78, 157, 5.3, 5.4, 132, 0, 45),
    (-7, -79, 156, 2, 2, 132, 0, 45)
])
loft('Little',[
    (-42, -18, 120, 11, 12),
    (-45, -25, 130, 10.8, 13, 30),
    (-47, -33, 138, 9, 10, 51),
    (-47, -41, 144, 8.7, 9.7, 54),
    (-46.5, -46, 146, 9, 9.6, 69, 0, 0),
    (-45, -50, 147, 8.7, 9, 88, 0, 27),
    (-42, -55, 148, 7.5, 8.3, 92, 0, 35),
    (-38, -59, 148, 8.45, 8.7, 104, 0, 40),
    (-34, -62, 145, 7.7, 7.6, 120, 0, 43),
    (-30, -65, 140, 7.6, 8, 128, 0, 48),
    (-25, -68, 136, 7.05, 7.05, 128, 0, 48),
    (-22, -70, 135, 4.2, 4.4, 128, 0, 48),
    (-21, -71, 134, 1.5, 1.5, 128, 0, 48)
])
loft('Thumb',[
    (19, -13, 94, 19, 18, 30, 32),
    (34, -25, 114, 17.2, 18, 32, 32),
    (41, -33, 125, 14.1, 16, 32, 23),
    (44, -38, 133, 13.35, 14.7, 31, 11),
    (47, -43, 143, 11.9, 12.4, 25, 4),
    (50, -47, 151, 13, 13.6, 29, 0),
    (49, -50, 155, 13.4, 13.4, 41, -14),
    (43, -56, 161, 11.35, 12.25, 49, -23),
    (41.5, -63, 167, 11.45, 12.65, 50, -25),
    (39, -67, 171, 10, 10, 50, -25),
    (37, -70, 173, 7, 7, 50, -25),
    (36, -71, 174, 2, 2, 50, -25)
])
ball((-1.5,-10,137),(17.5,17,26),(5,-19,0))
ball((-18,-14,134),(24,17,24),(10,0,12))

# web, dorsal planes and metacarpal heads
ball((15,-15,127),(19,10,8),(15,31,0))
ball((3,-12,139),(14,13,19),(8,-27,4))
ball((-5,5,138),(14,10.8,28),(1,7,0))
ball((-19,0,134),(14,10.5,27),(-5,-5,10))
ball((-32,-6,128),(13,11,22),(5,-14,12))
ball((-41,-13,119),(11,11,21),(6,-18,12))
ball((-34,-22,124),(17,16,23),(13,-28,8))
ball((-5,-16,83),(23,15.4,17),(5,8,0))
ball((24,-22,102),(17,21,32),(24,25,5))
ball((47,-49,150),(10.6,12.4,11.6),(14,0,0))
ball((21,-20,129.8),(19,10,8.7),(10,26,0))
ball((10,-19,136),(14,11,11),(8,32,5))
ball((-10,-18,112),(18,13,25),(3,10,0))
ball((-28,-19,121),(21,17,17),(10,8,0))
ball((-37,-19,110),(14.6,16,18),(5,-12,0))
ball((-18,-17,85),(18,14,16),(9,-28,0))

# digital pads and condyles
ball((-24,-40,192),(11.85,11.9,11.7))
ball((-12,-56,194),(10.15,11.7,9.25),(0,-15,28))
ball((-8,-63,198),(10.85,10.35,10.6))
ball((-40,-42,169.5),(10.85,11.3,10.95))
ball((-32,-55,170),(9.9,11.1,9.5),(0,0,31))
ball((-26,-63,172),(10.4,10,10.2))
ball((-46.4,-47,146),(9,9.4,9.3))
ball((-38,-59,148),(8.1,8.5,8.15))
ball((5,-27,201),(11.75,12.3,12.35))
ball((20,-51,214),(10.4,10.5,10.65))

# flexor pads and knuckles
for x,y,z,r in [(-1.8,-1,161,12.3),(-22,-10,157,12),(-36,-17,145,11.2),(-44,-24,131,9.8)]:
    ball((x,y+6,z),(r,r*.89,r*1.42))
    ball((x,y-10,z-6),(r*1.12,r*.95,r*1.52),(18,0,0))
O.select_all(action='SELECT')
C.view_layer.objects.active=body
O.join()
O.transform_apply(location=True,rotation=True,scale=True)
apply(body,mod(body,'REMESH',mode='VOXEL',voxel_size=.48))
apply(body,mod(body,'SMOOTH',factor=1.4,iterations=22))

# discard isolated interior shells
O.mode_set(mode='EDIT')
M.select_all(action='DESELECT')
O.mode_set(mode='OBJECT')
body.data.vertices[0].select=True
O.mode_set(mode='EDIT')
M.select_linked()
M.select_all(action='INVERT')
M.delete(type='VERT')
O.mode_set(mode='OBJECT')
O.shade_smooth()

from mathutils import Matrix
plates=[]
borders=[]

def frame(direction,normal):
    Y=Vector(direction).normalized()
    X=Y.cross(Vector(normal)).normalized()
    return Matrix((X,Y,X.cross(Y))).transposed()

def project(o,axis,neg):
    apply(o,mod(o,'SHRINKWRAP',target=body,wrap_method='PROJECT',use_positive_direction=not neg,use_negative_direction=neg,**{'use_project_'+axis:True}))

def plate(pos,d,n,w,l):
    mat=frame(d,n)
    M.primitive_plane_add(size=2,location=Vector(pos)+mat.col[2]*10,rotation=mat.to_euler(),enter_editmode=True)
    T.resize(value=(w,l,1),orient_type='LOCAL')
    O.mode_set(mode='OBJECT')
    o=C.object;o.name='Unguis'
    apply(o,mod(o,'SUBSURF',levels=5))
    apply(o,mod(o,'SHRINKWRAP',target=body,wrap_method='NEAREST_SURFACEPOINT'))
    apply(o,mod(o,'SMOOTH',factor=.95,iterations=3))
    O.transform_apply(location=True,rotation=True,scale=True)
    O.duplicate()
    edge=C.object
    O.mode_set(mode='EDIT')
    M.select_all(action='DESELECT')
    M.select_non_manifold()
    M.select_all(action='INVERT')
    M.delete(type='VERT')
    O.mode_set(mode='OBJECT')
    borders.append(edge)
    active(o)
    apply(o,mod(o,'SOLIDIFY',thickness=.94,offset=-.6))
    apply(o,mod(o,'SUBSURF',levels=1))
    O.shade_smooth()
    plates.append((o,pos[2]))
plate((29.8,-67.5,217),(.46,-.87,-.24),(-.4,-.66,1),9,11)
plate((5.3,-78,191),(.61,-.55,-.57),(.29,-.75,.75),9.2,10.5)
plate((-13,-76,160),(.58,-.47,-.66),(.31,-.77,.69),8.4,10)
plate((-27,-68,137.5),(.65,-.42,-.63),(.26,-.73,.7),7.25,8.7)
plate((40,-65.5,169),(-.49,-.61,.63),(.61,-.77,.24),9.7,11.8)

def merge(obs,name):
    active(obs[0])
    for ob in obs:ob.select_set(True)
    if len(obs)>1:O.join()
    o=C.object;o.name=name
    O.transform_apply(location=True,rotation=True,scale=True)
    o.hide_render=True;o.hide_set(True)
    return o
rim=merge(borders,'Nail folds')

def paths(name,lines,front=True):
    cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=12
    for line in lines:
        sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(line)-1)
        for p,co in zip(sp.bezier_points,line):
            p.co=co
            p.handle_left_type=p.handle_right_type='AUTO'
    o=b.data.objects.new(name,cu);C.collection.objects.link(o);active(o)
    O.convert(target='MESH')
    O.mode_set(mode='EDIT');M.select_all(action='SELECT');M.subdivide(number_cuts=2);O.mode_set(mode='OBJECT')
    if front==None:apply(o,mod(o,'SHRINKWRAP',target=body,wrap_method='NEAREST_SURFACEPOINT'))
    else:project(o,'y',not front)
    return merge([o],name)

def palm(*lines):
    return [[(x,-42,z) for x,z in row] for row in lines]
fold=paths('Flexion',palm(
    [(-49,108),(-41,111),(-32,115),(-22,124),(-14,136),(-10,149)],
    [(-40,91),(-29,104),(-22,115),(-10,130),(0,140),(10,146)],
    [(6,144),(-2,132),(-5,117),(-3,99),(3,86),(14,77),(21,76)],
    [(-26,68),(-14,64),(-6,65),(6,70),(15,71),(24,74)],
    [(-24,62),(-16,60),(-10,59),(-3,61),(7,66),(18,69)],
    [(-13,166),(-6,163),(0,162),(6,162),(12,165)],
    [(-31,158),(-22,156),(-13,157)],
    [(-44,140),(-37,139),(-30,141)]))
back=paths('Extensors',[
    [(2,38,72),(1,38,103),(-1,38,132),(-2,38,158)],
    [(-6,38,75),(-8,38,102),(-17,38,134),(-21,38,156)],
    [(-12,38,82),(-17,38,104),(-26,38,125),(-33,38,138)],
    [(-18,38,81),(-26,38,101),(-35,38,116),(-43,38,126)],
    [(14,38,79),(22,38,94),(33,38,111),(41,38,124)],
    [(-9,38,21),(-7,38,42),(-4,38,64)],
    [(6,38,18),(4,38,42),(4,38,61)]],False)
wrist=paths('Flexors',palm([(3,25),(3,36),(2,48),(0,60)],[(12,28),(13,44),(15,59)]))
joints=paths('Joint lines',[
    [(12,-56,221),(21,-51,223),(27,-47,222),(32,-44,217)],
    [(13,-57,221),(24,-52,223),(29,-49,221)],
    [(-16,-68,204),(-12,-65,209),(-7,-62,211),(-2,-58,208),(1,-56,204)],
    [(-13,-70,207),(-8,-66,209),(-4,-63,210),(1,-60,206)],
    [(-34,-69,179),(-30,-66,181),(-26,-63,183),(-20,-59,182),(-17,-56,178)],
    [(-31,-70,179),(-26,-67,182),(-21,-63,181)],
    [(-45,-65,155),(-41,-62,158),(-36,-58,158),(-32,-55,155)],
    [(51,-60,150),(56,-56,154),(60,-48,157),(58,-42,161)],
    [(53,-61,149),(58,-56,152),(62,-48,156)],
    [(31,-45,129),(37,-51,128),(43,-53,127),(50,-52,129),(56,-47,133)],
    [(31,-45,123),(39,-51,123),(46,-52,125),(53,-49,128)],
    [(-6,-38,193),(1,-38,192),(8,-37,192),(15,-33,195)],
    [(-4,-36,189),(3,-37,190),(11,-34,191)],
    [(-34,-49,184),(-28,-51,183),(-22,-51,184),(-17,-48,188)],
    [(-48,-54,162),(-44,-55,161),(-38,-55,161),(-32,-53,164)],
    [(-55,-56,141),(-49,-56,140),(-43,-55,142)]
],None)
dorsal=paths('Knuckle folds',[
    [(-36,-30,197),(-31,-30,202),(-26,-30,204),(-21,-30,202),(-16,-30,198)],
    [(-35,-27,196),(-30,-27,201),(-23,-27,202),(-17,-27,198)],
    [(-49,-36,176),(-43,-36,180),(-37,-36,181),(-31,-36,176)],
    [(-49,-33,173),(-43,-33,178),(-36,-33,179),(-31,-33,174)],
    [(-56,-42,152),(-50,-42,156),(-43,-42,156),(-40,-42,152)],
    [(-4,-17,201),(1,-17,206),(7,-17,208),(14,-17,205),(17,-17,201)],
    [(-3,-14,199),(2,-14,203),(8,-14,205),(14,-14,202)]
],None)
minor=paths('Branches',palm(
    [(-15,166),(-8,165),(-4,165),(6,163)],
    [(-11,160),(-6,162),(-1,163),(6,166)],
    [(-44,115),(-33,120),(-25,127),(-20,136)],
    [(-29,107),(-21,117),(-16,128)],
    [(-27,83),(-20,93),(-17,106),(-18,119)],
    [(-9,70),(-8,80),(-10,96),(-10,110)],
    [(-10,83),(-15,91),(-23,99)],
    [(-30,72),(-24,75),(-17,78),(-11,84)],
    [(-25,68),(-21,72),(-16,72),(-9,76)],
    [(-5,87),(-9,99),(-14,109),(-17,116)],
    [(3,140),(-2,126),(-3,115),(-1,106)],
    [(0,96),(6,88),(17,81),(23,80)],
    [(4,103),(10,94),(22,85),(30,85)],
    [(6,101),(14,96),(24,89),(31,87)],
    [(11,104),(17,101),(26,93),(35,90)],
    [(17,107),(25,101),(32,96),(37,95)],
    [(1,115),(8,122),(15,126),(22,127)],
    [(20,132),(24,126),(29,120),(36,114)],
    [(23,130),(29,125),(35,120),(42,116)],
    [(-20,56),(-12,55),(-7,56),(-1,56),(8,60)],
    [(-15,50),(-8,48),(1,47)]
))
tips=paths('Digital creases',[
    [(-19,-68,199),(-16,-70,203),(-11,-69,207),(-6,-66,209),(-2,-61,208)],
    [(-18,-71,202),(-13,-72,205),(-9,-70,208),(-4,-66,209)],
    [(-16,-73,202),(-11,-72,206),(-7,-71,207)],
    [(-36,-67,174),(-32,-70,178),(-27,-69,181),(-22,-65,183)],
    [(-35,-69,174),(-31,-71,177),(-27,-71,181),(-23,-67,182)],
    [(-46,-64,152),(-42,-66,155),(-37,-65,158),(-33,-61,158)],
    [(-45,-66,151),(-41,-67,155),(-37,-66,157)],
    [(34,-57,142),(39,-59,140),(45,-58,140),(50,-56,143)],
    [(35,-57,140),(40,-58,137),(46,-57,137),(52,-54,139)],
    [(48,-61,153),(54,-57,156),(59,-51,159)],
    [(50,-60,152),(56,-56,155),(60,-50,158)],
    [(28,-46,127),(36,-51,122),(41,-50,118),(47,-46,114)],
    [(25,-45,124),(32,-47,119),(40,-48,114),(44,-43,110)],
    [(28,-51,130),(36,-50,126),(42,-52,125),(50,-51,127)],
    [(15,-54,207),(20,-58,205),(26,-60,206),(33,-59,209)],
    [(17,-56,207),(23,-58,204),(29,-58,207)]
],None)
secondary=paths('Accessory folds',[
    [(-22,-66,198),(-18,-69,201),(-14,-72,204),(-9,-71,208),(-3,-67,208)],
    [(-22,-64,196),(-19,-69,199),(-16,-70,202),(-11,-69,206),(-5,-65,209)],
    [(-20,-61,202),(-17,-64,204),(-14,-65,207),(-10,-64,209)],
    [(-34,-66,173),(-31,-70,176),(-27,-71,180),(-21,-67,182)],
    [(-37,-63,170),(-35,-66,174),(-32,-66,178),(-27,-64,182),(-24,-61,183)],
    [(-46,-62,148),(-44,-65,152),(-40,-66,155),(-37,-63,156)],
    [(-45,-61,150),(-41,-62,154),(-38,-60,157),(-33,-57,156)],
    [(10,-53,217),(15,-57,220),(20,-56,224),(24,-53,225)],
    [(-33,-48,194),(-29,-51,198),(-24,-50,202),(-20,-47,204)],
    [(-31,-49,190),(-29,-53,197),(-25,-52,201),(-19,-51,203)],
    [(-49,-49,169),(-46,-52,174),(-42,-53,178),(-37,-52,180)],
    [(-48,-51,168),(-45,-54,174),(-41,-55,178),(-38,-54,181)],
    [(-54,-54,144),(-51,-56,151),(-46,-56,155),(-42,-54,155)],
    [(-12,-18,165),(-9,-18,162),(-3,-17,161),(3,-17,162),(8,-15,165)],
    [(31,-54,151),(33,-60,147),(39,-63,144),(45,-61,144),(51,-57,147)],
    [(30,-54,153),(34,-60,149),(40,-63,146),(45,-61,146)],
    [(32,-50,137),(39,-56,133),(46,-56,132),(53,-51,135)],
    [(29,-51,136),(37,-54,132),(45,-55,130),(51,-53,132)],
    [(30,-46,118),(35,-49,115),(40,-46,110)],
    [(4,-39,101),(11,-41,105),(19,-43,111),(27,-42,114)],

    [(3,-37,110),(11,-40,116),(20,-42,119),(27,-43,120)],

    [(-48,-39,122),(-41,-40,124),(-32,-38,127),(-24,-37,134)],
    [(-45,-37,116),(-41,-39,118),(-36,-40,119),(-32,-37,121)]
],None)
active(body)
g=b.data.node_groups.new('Skin relief and palmar depth','GeometryNodeTree')
for d in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=d,socket_type='NodeSocketGeometry')

def node(t,x,y):
    n=g.nodes.new(t);n.location=x,y;return n
link=g.links.new
a=node('NodeGroupInput',-400,350)
e=node('NodeGroupOutput',1000,350)
tr=node('GeometryNodeTransform',750,350)
tr.inputs['Scale'].default_value=(1,.91,1.0160675)
link(tr.outputs[0],e.inputs[0])

def relief(guides):
    total=None
    for i,(guide,width,depth) in enumerate(guides):
        y=-330*i
        inf=node('GeometryNodeObjectInfo',-1100,y);inf.inputs['Object'].default_value=guide
        near=node('GeometryNodeProximity',-890,y);near.target_element='EDGES'
        link(inf.outputs['Geometry'],near.inputs[0])
        fall=node('ShaderNodeMapRange',-660,y);fall.interpolation_type='SMOOTHSTEP'
        link(near.outputs['Distance'],fall.inputs[0])
        fall.inputs[2].default_value=width;fall.inputs[3].default_value=depth;fall.inputs[4].default_value=0
        amount=fall.outputs[0]
        if guide!=rim:
            ends=node('GeometryNodeSeparateGeometry',-1650,y)
            ends.domain='POINT'
            link(inf.outputs['Geometry'],ends.inputs[0])
            degree=node('GeometryNodeInputMeshVertexNeighbors',-2090,y)
            test=node('ShaderNodeMath',-1890,y);test.operation='LESS_THAN';test.inputs[1].default_value=1.5
            link(degree.outputs[0],test.inputs[0]);link(test.outputs[0],ends.inputs[1])
            dist=node('GeometryNodeProximity',-1450,y);dist.target_element='POINTS'
            link(ends.outputs[0],dist.inputs[0])
            fade=node('ShaderNodeMapRange',-1250,y);fade.inputs[2].default_value=width*3.8
            link(dist.outputs['Distance'],fade.inputs[0])
            mult=node('ShaderNodeMath',-460,y);mult.operation='MULTIPLY'
            link(amount,mult.inputs[0]);link(fade.outputs[0],mult.inputs[1])
            amount=mult.outputs[0]
        if total:
            add=node('ShaderNodeMath',-420+140*i,y+140);add.operation='ADD'
            link(amount,add.inputs[0]);link(total,add.inputs[1]);amount=add.outputs[0]
        total=amount
    vec=node('ShaderNodeVectorMath',315,20);vec.operation='SCALE'
    link(node('GeometryNodeInputNormal',100,80).outputs[0],vec.inputs[0]);link(total,vec.inputs['Scale'])
    move=node('GeometryNodeSetPosition',520,350)
    link(a.outputs[0],move.inputs[0]);link(vec.outputs[0],move.inputs['Offset']);link(move.outputs[0],tr.inputs[0])
relief([
    (fold,1.17,-.31),
    (back,6.5,1.32),
    (wrist,4.9,1.28),
    (rim,1.02,-.27),
    (joints,1.17,-.29),
    (dorsal,1.21,-.28),
    (minor,1.1,-.125),
    (tips,1.2,-.21),
    (secondary,1.1,-.135),
    (fold,6.8,-.8),
    (joints,4.8,-.46)
])
mod(body,'NODES',node_group=g)
mod(body,'DECIMATE',ratio=.48)

def taper(o):
    mod(o,'SIMPLE_DEFORM',deform_method='TAPER',deform_axis='Z',factor=.075,lock_y=True)
taper(body)
for o,height in plates:
    o.scale=(1,.91,1.0160675)
    # match expansion at digit height
    o.scale.x=1+.075*height/226
body.location.z=-.01
active(body)

# Open on the palmar side in orthographic view.
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=5000
            space.overlay.show_overlays=False
            region=space.region_3d
            region.view_location=(1,-22,115)
            region.view_distance=390
            region.view_perspective='ORTHO'
            region.view_rotation=Euler((rad(84),0,rad(4))).to_quaternion()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
