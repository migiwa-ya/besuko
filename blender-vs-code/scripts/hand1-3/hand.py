import bpy, os
if not bpy.app.background: import sculptkit as sk
from math import radians
from mathutils import Vector, Euler
O=bpy.ops.object
M=bpy.ops.mesh
T=bpy.ops.transform
C=bpy.context
if not bpy.app.background:
    body=C.object
else:
    O.select_all(action='SELECT')
    O.delete()
C.preferences.edit.use_global_undo=False
C.scene.tool_settings.transform_pivot_point='MEDIAN_POINT'
C.scene.tool_settings.use_transform_correct_face_attributes=False
def apply(o,kind,**settings):
    m=o.modifiers.new(kind,kind)
    for k,v in settings.items():setattr(m,k,v)
    O.modifier_apply(modifier=m.name)
def loft(name,rings):
    M.primitive_circle_add(vertices=24,fill_type='NGON',enter_editmode=True)
    o=C.object;o.name=name
    pos=Vector();a=b=0;w=h=1
    for i,(x,y,z,u,v,*angles) in enumerate(rings):
        p,q=angles or (0,0)
        if i:M.extrude_region_move()
        if b:T.rotate(value=radians(-b),orient_axis='Z',orient_type='GLOBAL')
        if a:T.rotate(value=radians(-a),orient_axis='X',orient_type='GLOBAL')
        T.resize(value=(u/w,v/h,1),orient_type='GLOBAL')
        if p:T.rotate(value=radians(p),orient_axis='X',orient_type='GLOBAL')
        if q:T.rotate(value=radians(q),orient_axis='Z',orient_type='GLOBAL')
        new=Vector((x,y,z))
        T.translate(value=new-pos)
        pos=new;a=p;b=q;w=u;h=v
    M.select_all(action='SELECT');M.normals_make_consistent()
    O.mode_set(mode='OBJECT')
    apply(o,'SUBSURF',levels=2)
    return o
def oval(loc,size,rot=(0,0,0)):
    M.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc,rotation=tuple(map(radians,rot)))
    o=C.object;o.scale=size
    return o
if bpy.app.background:
    body=loft('Hand',[(-5,0,-6,35.6,31.6),(-5,0,0,35,31),(-2,0,34,32,27.8),(0,1,53,30,25),(1,1,65,30,24),(0,1,76,34,25),(-1,1,91,40,24),(-1,2,112,45,22),(-4,4,128,44,19),(-5,5,141,38,17),(-5,6,152,34,14),(-3,6,157,28,11),(-2,6,161,18,6)])
    oval((-22,-8,102),(17,16,40),(2,-20,0))
    oval((-8,-10,86),(25,15,25))
    oval((25,-13,100),(26,18,39),(-16,30,2))
    oval((28,-11,108),(24,17,28),(0,24,0))
    oval((41,-12,117),(18,16,25),(-24,31,0))
    # digits, cross sections from metacarpal to tip
    # x, y, z, width radius, depth radius, bend, turn
    loft('Index',[
        (11, 6, 141, 13, 13, 14, 3),
        (10, 6, 157, 13, 15, 23, 5),
        (10, 1, 166, 12.5, 14, 31, 6),
        (14, -10, 183, 11.8, 11.7, 34, 7),
        (18, -17, 195, 12.7, 11.6, 43, 12),
        (21, -22, 201, 12.4, 11, 57, 19),
        (26, -32, 210, 10.9, 10.4, 66, 29),
        (32, -43, 217, 10.5, 10.2, 68, 31),
        (35, -48, 219, 10.6, 9.7, 70, 33),
        (41, -56, 220.5, 9.7, 9.1, 79, 33),
        (47, -62, 222, 8.6, 8, 82, 33),
        (50, -65, 223, 5, 5, 82, 33),
        (51, -66, 223, 1, 1, 82, 33),
    ])
    loft('Middle',[
        (-3, 7, 140, 14, 14, 10, 0),
        (-4, 6, 159, 13.6, 15, 20, 0),
        (-9, 0, 170, 11.2, 12.6, 31, 0),
        (-11, -12, 190, 11.2, 11.8, 33, 0),
        (-12, -18, 197, 12.9, 12.2, 45, 7),
        (-12, -23, 201, 12.5, 11.6, 72, 15),
        (-8, -32, 205, 11, 10.5, 90, 21),
        (0, -46, 209, 11.3, 11, 94, 25),
        (4, -51, 208, 11.3, 10.6, 108, 30),
        (9, -58, 202, 10, 9.6, 121, 33),
        (15, -67, 195, 9, 8.5, 124, 30),
        (18, -71, 192, 5.3, 5, 124, 30),
        (19, -72, 191, 1, 1, 124, 30),
    ])
    loft('Ring',[
        (-23, 5, 130, 13, 13, 10, 0),
        (-23, 4, 147, 12.5, 14, 22, -3),
        (-29, -4, 158, 10.3, 11.5, 34, -5),
        (-32, -20, 177, 10.8, 11.5, 42, -4),
        (-32, -25, 182, 11.9, 11, 64, 6),
        (-29, -32, 184, 10.9, 10.1, 89, 18),
        (-21, -47, 185, 10.4, 10.1, 93, 23),
        (-17, -52, 184, 10, 9.2, 113, 27),
        (-11, -60, 176, 9.3, 8.8, 130, 31),
        (-6, -68, 168, 8.4, 7.9, 132, 31),
        (-4, -71, 165, 5, 5, 132, 31),
        (-3, -72, 164, 1, 1, 132, 31),
    ])
    loft('Little',[
        (-37, 1, 118, 11, 12, 14, 0),
        (-38, -1, 132, 10.6, 12, 28, -4),
        (-41, -9, 139, 9.4, 10, 41, -6),
        (-43, -22, 152, 9.6, 9.5, 49, -4),
        (-43, -27, 156, 9.8, 9, 74, 8),
        (-40, -34, 158, 8.9, 8.6, 90, 19),
        (-36, -44, 159, 9, 8.6, 99, 26),
        (-34, -48, 158, 8.7, 8.1, 113, 33),
        (-30, -55, 152, 8, 7.5, 128, 39),
        (-25, -61, 146, 7, 6.9, 129, 39),
        (-23, -63, 144, 4, 4, 129, 39),
        (-22, -64, 143, 1, 1, 129, 39),
    ])
    loft('Thumb',[
        (38, -8, 106, 17, 16, 34, 40),
        (49, -16, 120, 16, 15, 42, 33),
        (56, -23, 135, 12, 14, 36, 19),
        (59, -30, 148, 15, 14.9, 43, 0),
        (58, -35, 154, 13.6, 13.5, 49, -17),
        (52, -43, 162, 12.1, 12.1, 48, -26),
        (48, -49, 170, 11.6, 11.6, 48, -36),
        (45, -53, 176, 9.3, 9, 48, -36),
        (43, -55, 179, 4, 4, 48, -36),
        (42, -56, 180, 1, 1, 48, -36),
    ])
    O.select_all(action='SELECT');C.view_layer.objects.active=body;O.join()
    body.data.remesh_voxel_size=.65
    O.voxel_remesh()
    # Keep the continuous skin, discard isolated remeshing fragments.
    O.mode_set(mode="EDIT")
    M.select_all(action="SELECT")
    M.separate(type="LOOSE")
    O.mode_set(mode="OBJECT")
    body=max(C.selected_objects,key=lambda ob:len(ob.data.polygons))
    body.select_set(False)
    O.delete()
    body.select_set(True)
    C.view_layer.objects.active=body
    apply(body,'SMOOTH',factor=.84,iterations=21)
    body.data.use_mirror_x=False
    C.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["HAND_BASE"])
if not bpy.app.background:
    # Snap the brush to the skin with Blender's ray cast.
    def stroke(points,r,s,view=(0,-1,0),brush='Draw',start=12):
        u=C.tool_settings.sculpt.unified_paint_settings
        u.size=round(3.4*r)
        u.strength=abs(s)
        path=[]
        v=Vector(view).normalized()
        for a,b in zip(points,points[1:]):
            a,b=Vector(a),Vector(b)
            n=max(1,round((b-a).length/(r*.32)))
            for j in range(n):
                hit,p,normal,index=body.ray_cast(a.lerp(b,j/n)+v*start,-v,distance=start*2.5)
                if hit:path.append(tuple(p))
        if len(path)>=3:sk.stroke(body,path,view=view,radius=r,strength=abs(s),invert=s<0,brush=brush)
    def paint(path,r,s,side=-1,depth=21):
        stroke([(x,side*depth,z) for x,z in path],r,s,(0,side,0),start=17)
    # Broad pads and hollows
    paint([(8,83),(17,96),(24,108),(28,119)],20,.23,depth=26)
    paint([(-13,73),(-21,92),(-30,115)],18,.245)
    paint([(-7,101),(-7,115),(0,134)],17,-.23,depth=16)
    paint([(-10,6),(-11,30),(-9,52),(-10,71)],17,.235,depth=25)
    paint([(7,5),(9,28),(11,51),(12,75)],16,.23,1,depth=26)
    paint([(-15,7),(-12,30),(-14,58),(-13,83)],17,.23,1,depth=23)
    paint([(22,6),(22,30),(21,54),(23,76)],14,.22,depth=17)
    paint([(-27,5),(-25,28),(-24,55),(-25,75)],14,.22,depth=16)
    paint([(5,75),(6,98),(3,126),(2,151)],21,.21,1)
    paint([(-20,83),(-21,103),(-24,131)],17,.22,1)
    for side in [-1,1]:
        stroke([(side*32,0,4),(side*32,1,35),(side*31,2,60),(side*32,0,78)],19,.255,(side,0,0))
        stroke([(side*28,13,3),(side*25,14,32),(side*25,14,69)],16,.235,(side,.55,0))
    paint([(20,72),(27,88),(36,102),(43,117)],18,.27,depth=24)
    paint([(-34,107),(-23,116),(-10,130),(6,143)],13,.265)
    paint([(-19,73),(-7,70),(2,72),(11,77)],12,.28)
    paint([(-5,44),(-4,63),(-6,88),(-4,114)],12,.25,1)
    apply(body,'SMOOTH',factor=.7,iterations=5)
    for x,z in [(12,157),(-6,158),(-24,147),(-38,134)]:
        paint([(x*.23,61),(x*.37,91),(x*.67,118),(x*.86,z-12),(x*.95,z)],5.6,.345,1,depth=21 if x>-30 else 15)
        paint([(x,z-9),(x,z),(x,z+8)],11,.36,1,depth=18 if x>-30 else 12)
    paint([(-2,19),(-1,43),(1,67)],5,.33,depth=26)
    paint([(17,26),(14,46),(13,69)],4,.32,depth=24)
    paint([(14,75),(25,96),(37,111),(47,124)],7,.32,1,depth=1)
    apply(body,'SMOOTH',factor=.86,iterations=10)
    # Thenar and hypothenar pads, interossei, heel
    paint([(10,83),(13,94),(14,105),(16,116),(22,125)],15,.35,depth=26)
    paint([(19,83),(26,87),(33,95),(39,106),(42,113)],18,.33,depth=25)
    paint([(-8,68),(-17,78),(-23,89),(-26,98)],16,.28)
    paint([(-34,105),(-24,111),(-14,119),(-5,130),(7,140)],7,.3)
    paint([(-30,116),(-18,124),(-10,132),(0,142)],9,.29)
    paint([(5,128),(1,114),(0,102),(2,93),(6,86)],8,-.34)
    paint([(20,87),(26,103),(26,118),(23,139)],12,.25,1,depth=14)
    paint([(-27,68),(-27,78),(-25,92)],10,.26,1,depth=16)
    paint([(-23,139),(-16,134),(-11,135),(-4,144)],6,-.23,1)
    paint([(7,62),(7,46),(4,28)],7,.23,1,depth=25)
    paint([(-7,63),(-7,43),(-8,23)],6,.23,1,depth=25)
    paint([(-23,79),(-14,74),(-6,72),(3,73),(11,77)],6,.32)
    apply(body,'SMOOTH',factor=.8,iterations=6)
    paint([(40,116),(46,123),(50,134)],9,.28,depth=32)
    paint([(-36,99),(-32,117),(-29,130)],11,.23)
    paint([(-17,82),(-9,87),(-6,97),(-6,109)],11,.26)
    paint([(5,68),(7,78),(5,91)],10,.23)
    paint([(2,60),(1,49),(1,41)],5,.28,depth=26)
    paint([(14,67),(15,59),(16,45)],4,.25,depth=24)
    paint([(10,154),(9,149),(9,141)],11,.3,depth=10)
    paint([(0,159),(7,153),(16,154),(21,156)],5,.29,depth=10)
    apply(body,'SMOOTH',factor=.85,iterations=7)
    # Round the outside margin of the palm and blend the wrist tendons.
    stroke([(-39,-5,95),(-43,-6,105),(-45,-6,117),(-46,-6,127)],13,.31,(-1,-.2,0))
    stroke([(45,-9,102),(52,-11,111),(58,-16,122)],12,.30,(1,-.25,0))
    stroke([(67,-28,144),(70,-31,148),(67,-34,154)],8,.36,(1,-.1,0))
    paint([(22,126),(26,121),(33,116),(42,115)],10,.28,depth=24)
    paint([(-17,56),(-13,60),(-4,63),(5,64)],10,.22,1,depth=23)
    paint([(-30,101),(-26,110),(-23,123),(-19,132)],10,.25,1,depth=18)
    apply(body,'SMOOTH',factor=.75,iterations=4)
    # Palmar folds
    paint([(16,139),(7,131),(2,122),(-1,110),(0,98),(4,86),(9,80),(15,76)],2.8,-.47)
    paint([(-36,104),(-24,111),(-13,122),(0,138),(10,146)],1.95,-.42)
    paint([(-30,91),(-19,102),(-8,119),(6,135),(16,143)],1.75,-.4)
    paint([(-26,67),(-19,65),(-11,64),(-4,65),(5,68),(12,70),(23,72)],2.2,-.41)
    paint([(-22,60),(-11,58),(1,60),(13,65)],1.6,-.31)
    paint([(29,133),(34,128),(43,122),(51,116)],2.2,-.38,depth=28)
    paint([(33,135),(41,130),(52,125)],1.6,-.34,depth=29)
    paint([(0,159),(11,157),(22,157)],2.1,-.49,depth=8)
    # Dorsal digital creases
    for x,y,z in [(4,-50,208),(-17,-51,184),(-34,-47,158)]:
        for delta in [-2,1]:
            stroke([(x-7,y-4+delta,z),(x-3,y-1+delta,z+3),(x+3,y+2+delta,z+3),(x+7,y+4+delta,z)],1.8,-.38,(0,-.36,1))
    for x,y,z in [(-12,-21,200),(-32,-23,182),(-41,-26,155),(21,-21,198)]:
        for delta in [-2,1]:
            stroke([(x-8,y+delta,z-2),(x-4,y+delta,z),(x+3,y+delta,z),(x+8,y+delta,z-2)],1.8,-.4,(0,.6,1))
    stroke([(44,-37,148),(50,-37,143),(57,-37,141),(65,-37,145)],2.4,-.45,(0,-1,-.4))
    # Joint pads and compression folds
    for x,y,z in [(-12,-20,200),(-32,-22,182),(-42,-25,154),(21,-21,198)]:
        stroke([(x-7,y,z),(x,y-1,z-1),(x+7,y,z)],6,.36,(0,-.75,-.66),start=15)
        for dy in [-2,1]:
            stroke([(x-7,y+dy,z+1),(x,y+dy,z-1),(x+7,y+dy,z+1)],2,-.39,(0,-.75,-.66),start=14)
    paint([(39,141),(46,137),(54,134),(61,135)],2.1,-.46,depth=33)
    paint([(36,139),(44,134),(50,132),(60,131)],1.7,-.34,depth=33)
    paint([(-32,124),(-20,133),(-10,144),(-5,148)],1.7,-.31)
    paint([(-21,117),(-14,128),(-6,138),(3,145)],1.5,-.32)
    paint([(-10,82),(-9,95),(-11,109),(-9,119)],1.6,-.29)
    apply(body,'SMOOTH',factor=.65,iterations=2)
    for x,y,z in [(4,-50,208),(-17,-51,184),(-34,-47,158),(34,-48,218)]:
        stroke([(x-7,y-3,z),(x-3,y-2,z-2),(x+3,y+1,z-2),(x+7,y+3,z)],6,.39,(0,-.2,-1),start=14)
        for dy in [-1,1.6]:
            stroke([(x-7,y-3+dy,z),(x-2,y-2+dy,z-2),(x+4,y+dy,z-2),(x+8,y+3+dy,z)],1.85,-.48,(0,-.3,-1),start=14)
    paint([(38,121),(44,114),(48,106)],2,-.38,depth=20)
    for i in range(4):
        paint([(12+i*4,89+i*6),(17+i*5,83+i*5),(24+i*5,81+i*5)],1.85,-.335,depth=27)
    paint([(-29,69),(-21,68),(-11,68),(-1,69)],1.7,-.38)
    paint([(-31,76),(-25,75),(-15,77),(-4,84)],1.8,-.33)
    paint([(-39,112),(-33,116),(-25,119)],2,-.4)
    paint([(-42,119),(-37,121),(-30,123)],1.7,-.38)
    paint([(-14,141),(-10,135),(-5,129),(-1,123)],1.6,-.33)
    paint([(4,161),(11,159),(19,159),(24,160)],1.7,-.41,depth=10)
    paint([(6,156),(14,155),(22,156)],1.7,-.36,depth=10)
    # Smaller creases around the joints, thumb and palm
    for x,y,z in [(4,-50,208),(-17,-51,184),(-34,-47,158)]:
        stroke([(x-9,y-6,z),(x-7,y-4,z+4),(x-3,y-2,z+8),(x+1,y+1,z+9)],1.5,-.41,(-.6,-.36,.8),start=7)
        stroke([(x-9,y-3,z-2),(x-7,y-1,z+4),(x-3,y+1,z+8),(x+1,y+4,z+9)],1.6,-.38,(-.6,-.36,.8),start=7)
        stroke([(x-9,y-5,z-6),(x-8,y-6,z-1),(x-7,y-6,z+3)],5,.29,(-.7,-.7,0),start=6)
    paint([(46,152),(52,149),(60,146),(66,147)],2.5,-.42,depth=41)
    paint([(47,149),(53,146),(60,144)],1.65,-.38,depth=41)
    paint([(32,127),(39,120),(46,116),(51,115)],1.9,-.39,depth=26)
    paint([(30,122),(37,116),(45,113)],1.7,-.34,depth=27)
    paint([(2,95),(0,109),(4,124),(10,132)],1.6,-.33)
    paint([(-26,84),(-20,90),(-16,98),(-7,110)],1.55,-.29)
    paint([(-17,56),(-7,55),(5,57)],1.55,-.29)
    apply(body,'SMOOTH',factor=.58,iterations=2)
    paint([(-31,100),(-17,110),(-7,123),(6,140)],1.45,-.3)
    paint([(-16,74),(-12,83),(-10,91),(-11,101)],1.5,-.28)
    paint([(8,87),(12,84),(18,84),(26,87)],1.7,-.31,depth=28)
    paint([(19,120),(26,114),(35,111),(43,111)],1.65,-.29,depth=28)
    paint([(16,118),(23,112),(30,109),(36,108)],1.55,-.28,depth=28)
    paint([(40,140),(48,137),(54,137),(60,140)],1.7,-.33,depth=35)
    for x,y,z in [(4,-50,208),(-17,-51,184),(-34,-47,158)]:
        stroke([(x-8,y-4,z+1),(x-6,y-4,z+5),(x-2,y-2,z+9),(x+3,y+1,z+9)],1.7,-.4,(-.45,-.4,.8),start=7)
    # finish
    O.select_all(action='DESELECT');body.select_set(True);C.view_layer.objects.active=body
    O.mode_set(mode='EDIT');M.select_all(action='SELECT')
    M.bisect(plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,use_fill=True)
    O.mode_set(mode='OBJECT')
    O.shade_smooth()
    def nail(loc,ang,turn,twist,w,h,length):
        o=loft('Nail',[(0,h-3.03,-length,1,2),(0,h-3.03,-length*.92,w*.77,2.6),(0,h-2.85,-length*.6,w,3.3),(0,h-3.25,0,w,3.4),(0,h-4.6,length*.78,w*.98,3.2),(0,h-5.65,length*.98,w*.65,3),(0,h-5.5,length,w*.35,2.8)])
        o.rotation_euler=(Euler((radians(ang),0,radians(turn))).to_matrix()@Euler((0,0,radians(twist))).to_matrix()).to_euler()
        o.location=loc
        O.shade_smooth()
        mat=o.rotation_euler.to_matrix()
        rim=[(-.88,.65),(-.94,.2),(-.92,-.45),(-.82,-.73),(-.58,-.9),(0,-.98),(.58,-.9),(.82,-.73),(.92,-.45),(.94,.2),(.88,.65)]
        stroke([o.location+mat@Vector((w*x,h,length*z)) for x,z in rim],1.9,-.48,mat@Vector((0,1,0)),start=5)
    nail((43.8,-58,221.6),86,37,4,7.1,8.65,8.35)
    nail((12,-63,198),124,30,-6,7.1,9.5,7.8)
    nail((-9,-64,172),132,31,-5,6.6,9.1,7.2)
    nail((-28,-58,149),129,39,-6,5.6,7.85,6.1)
    nail((47.8,-49.5,171.4),43,-32,-106,8.35,11.18,9.35)
    O.select_all(action='SELECT')
    C.view_layer.objects.active=body
    O.transform_apply(location=True,rotation=True,scale=True)
    C.view_layer.update()
    height=max(o.dimensions.z if o==body else max(p[2] for p in o.bound_box) for o in C.selected_objects)
    C.scene.tool_settings.transform_pivot_point='CURSOR'
    T.resize(value=(1,1,230/height),orient_type='GLOBAL')
    O.transform_apply(location=False,rotation=False,scale=True)
    C.scene.tool_settings.transform_pivot_point='MEDIAN_POINT'
    C.scene.unit_settings.system='METRIC'
    C.scene.unit_settings.scale_length=.001
    C.scene.unit_settings.length_unit='MILLIMETERS'
    print('dims'  ,body.dimensions[:],len(body.data.polygons),flush=True)
    C.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
