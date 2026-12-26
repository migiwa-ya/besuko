import bpy, math, sculptkit as sk
from mathutils import Vector, Quaternion, Matrix
from math import radians as rad
B=bpy.ops; O=B.object; M=B.mesh; T=B.transform; C=bpy.context
O.select_all(action='SELECT');O.delete()
C.scene.unit_settings.system='METRIC'
C.scene.unit_settings.scale_length=.001
C.scene.unit_settings.length_unit='MILLIMETERS'
def active():return C.object
def apply(o,kind,**kw):
 m=o.modifiers.new(kind,kind)
 for k,v in kw.items():setattr(m,k,v)
 O.modifier_apply(modifier=m.name)
def ball(p,s,angle=0,tilt=0):
 M.primitive_uv_sphere_add(segments=32,ring_count=20,location=p,rotation=(rad(tilt),rad(angle),0))
 active().scale=s
 O.transform_apply(location=True,rotation=True,scale=True)
def rot(q):
 for axis,a in zip('XYZ',q.to_euler()):
  if abs(a)>1e-6:T.rotate(value=a,orient_axis=axis)
# Each row gives the center, two radii and tilt angles of an extruded face.
def tube(rows,spin=0):
 M.primitive_circle_add(vertices=32,fill_type='NGON',enter_editmode=True)
 last=Vector((0,0,0)); prev=None
 for x,y,z,w,h,a,b in rows:
  pos=Vector((x,y,z))
  q=Quaternion((0,0,1),rad(spin)) @ Quaternion((1,0,0),rad(a)) @ Quaternion((0,1,0),rad(b))
  if prev:
   M.extrude_region_move()
   rot(prev.inverted())
   T.resize(value=(1/ww,1/hh,1))
  T.resize(value=(w,h,1))
  rot(q)
  T.translate(value=pos-last)
  prev=q;last=pos;ww=w;hh=h
 M.select_all(action='SELECT');M.normals_make_consistent(inside=False)
 O.mode_set(mode='OBJECT')
 apply(active(),'SUBSURF',levels=2)
def body():
 tube([(x,y,z,w,h,0,0) for z,x,y,w,h in [
 (-6,0,0,35,30),(-2,.3,0,35.4,30),(18,0,0,32.8,28),(45,0,0,29.7,26),(60,0,0,31.5,26),(69,-1,0,31.7,26),(77,-4,1,34,25),(95,-7,2,40,24),(115,-13,3,44.6,22),(130,-17,3,41,21),(143,-19,3,37,20),(153,-20,3,33,19),(163,-15,2,26,18),(168,-10,1,20,14),(171,-8,1,16,9),(172,-7,1,13,5)]])
 ball((-29.5,-7,102),(18.7,14,42),-30)
 ball((22,-10,100),(23.7,17,37),31)
 ball((31,-10,107),(16,16,27),45)
 ball((26,-7,128),(10.5,11,24),-53)
 ball((-23,13,65),(7,5,11))
 # thumb
 tube([(23, -8, 94, 15, 13, 20, 40), (40, -15, 114, 16, 15, 22, 38), (49, -21, 126, 13, 13, 25, 23), (52, -26, 138, 13.1, 12, 38, 10), (57, -30, 150, 14.4, 13, 55, -10), (54, -35, 156, 13, 12, 58, -23), (49, -42, 161, 12, 11, 52, -31), (48, -47, 166, 11.2, 10.4, 49, -29), (45, -50, 170, 10.15, 9.4, 48, -25), (45, -53, 174, 8.45, 7.4, 48, -25), (44, -55, 176, 5.45, 5.4, 48, -25), (44, -56, 177, 2.45, 2.4, 48, -25)])
def fingers():
 tube([(-2, 1, 145, 14, 16, 14, 3), (-2, -1, 163, 12.9, 15, 24, 5), (2, -6, 175, 12.7, 12, 30, 7), (7, -15, 191, 12.2, 11.8, 38, 12), (11, -21, 201, 12, 12, 51, 22), (16, -28, 205, 11, 11, 64, 27), (23, -39, 210, 10, 10, 71, 29), (27, -46, 212.7, 10, 9.7, 73, 26), (31, -53, 214, 9.8, 9.3, 78, 23), (38, -63, 216, 9.1, 8.5, 69, 22), (44, -68, 218, 7.5, 7.3, 57, 22), (46, -71, 221, 5, 5, 55, 22), (47, -73, 222, 2, 2, 51, 22)])
 tube([(-13, 1, 144, 14, 17, 10, -5), (-15, -1, 160, 13, 15, 21, -12), (-19, -6, 173, 12, 12, 28, -14), (-24, -15, 185, 11, 11, 44, -7), (-24, -21, 190, 12, 12, 62, 10), (-21, -27, 194, 11.5, 11.5, 77, 28), (-12, -39, 197, 10, 10, 78, 33), (-5, -47, 200.3, 11.25, 10.6, 91, 30), (-1, -52, 199.4, 11.05, 11.0, 108, 32), (6.5, -61, 195, 10.45, 10.1, 117, 36), (11.5, -66, 192, 9.45, 8.9, 119, 36), (14, -69, 189, 6.45, 6.4, 119, 36), (16, -71, 188, 2.45, 2.4, 119, 36)])
 tube([(-33, 1, 132, 13, 16, 13, -6), (-35, -2, 148, 12, 14, 23, -10), (-38, -9, 162, 11, 11, 35, -11), (-40, -18, 171, 11.3, 11.4, 55, -4), (-38, -24, 172, 11.4, 11, 77, 18), (-29, -38, 172, 9.55, 9.55, 84, 28), (-24, -46, 173, 10.6, 10.4, 98, 31), (-19, -50, 171, 10.45, 10.4, 118, 36), (-11, -59, 165, 9.85, 9.5, 129, 38), (-7, -62, 162, 8.45, 8.4, 129, 38), (-5, -64, 160, 5.45, 5.4, 129, 38), (-3, -65, 159, 2.45, 2.4, 129, 38)])
 tube([(-46, 0, 116, 11, 13, 14, -7), (-48, -6, 133, 10, 12, 22, -8), (-49, -14, 139, 9.2, 9.5, 41, -5), (-48.5, -21, 144, 9.6, 9.6, 64, 8), (-46, -25, 145, 9.5, 9.2, 85, 21), (-38, -33, 148, 8, 8.1, 88, 30), (-34, -38, 147, 9, 8.6, 101, 36), (-30, -43, 145, 8.95, 8.9, 126, 39), (-23, -49, 140, 8.45, 8.2, 133, 42), (-20, -52, 137, 6.95, 6.9, 133, 42), (-18, -53, 136, 4.45, 4.4, 133, 42), (-17, -54, 135, 1.45, 1.4, 133, 42)])
 for x,y,z in [(-2,8,160),(-14,12,160),(-33,9,149),(-45,6,134)]:
  ball((x,y,z),(11,8,16))
  ball((x,-9,z-6),(12,9,16))
body();fingers()
O.select_all(action='SELECT');O.join()
o=active();o.name='Right hand'
o.data.remesh_voxel_size=.64
O.voxel_remesh()
def soften(n,f=.7):apply(o,'SMOOTH',iterations=n,factor=f)
soften(38)
o.data.use_mirror_x=False

# Sample the brush trajectory between landmarks for continuous strokes.
def stroke(path,r,s,view=(0,-1,0),brush='Draw'):
 u=C.tool_settings.sculpt.unified_paint_settings;u.size=int(r*4.7)
 pts=[Vector(path[0])]
 for end in path[1:]:
  start=pts[-1]
  n=max(1,math.ceil((Vector(end)-start).length/(r*.45)))
  pts.extend(start.lerp(Vector(end),i/n) for i in range(1,n+1))
 path=pts
 print(sk.stroke(o,path,view=view,brush=brush,radius=r,strength=abs(s),invert=s<0))
stroke([(9,-25,79),(14,-28,87),(20,-29,96),(25,-29,105),(30,-28,114)],25,.24)
stroke([(-18,-22,76),(-24,-24,82),(-30,-24,90),(-36,-23,98),(-40,-22,107)],21,.22)
back=(0,1,0)
for path in [
 [(5,24,77),(6,25,99),(7,23,121),(8,21,144),(7,20,162)],
 [(-5,26,76),(-9,26,97),(-12,24,124),(-15,22,146),(-16,21,161)],
 [(-11,25,75),(-19,25,98),(-26,23,120),(-32,21,143),(-34,18,151)],
 [(-18,23,75),(-30,21,103),(-41,19,125),(-48,15,139)]]:
 stroke(path,8,.29,back)
stroke([(-12,26,24),(-9,26,44),(-6,27,61),(-5,26,82)],15,.25,back)
stroke([(6,-28,30),(6,-26,39),(6,-26,54),(8,-26,64)],8,.26)
stroke([(15,-24,33),(16,-22,41),(18,-22,55),(20,-20,68)],7,.22)
stroke([(-16,21,12),(-14,24,35),(-16,22,55),(-19,20,70)],19,.22,back)
stroke([(16,23,9),(12,25,31),(10,25,54),(8,24,76)],18,.23,back)
stroke([(-6,26,64),(-9,26,79),(-11,26,105),(-11,24,133),(-11,20,151)],27,.2,back)
stroke([(-17,-24,13),(-15,-24,34),(-13,-25,48),(-10,-25,61)],17,.21)
stroke([(-15,-22,70),(-6,-26,75),(3,-26,76),(9,-26,79)],12,.3)
stroke([(-40,-20,113),(-31,-21,119),(-22,-19,130),(-10,-19,146)],13,.26)
stroke([(29,-25,90),(34,-28,104),(42,-29,118),(48,-33,126)],13,.26)
soften(10)
# Project hand-drawn guides to the skin. Proximity gives a soft edge to the folds.
def folds(paths,width,depth,palm=False):
 data=bpy.data.curves.new('Fold guides','CURVE')
 data.dimensions='3D'
 data.resolution_u=18
 for path in paths:
  sp=data.splines.new('NURBS')
  sp.points.add(len(path)-1)
  for pt,p in zip(sp.points,path):
   pt.co=(*p,1)
  sp.order_u=min(4,len(path));sp.use_endpoint_u=True
 g=bpy.data.objects.new('Guides',data)
 C.collection.objects.link(g)
 O.select_all(action='DESELECT');g.select_set(True);C.view_layer.objects.active=g
 O.convert(target='MESH')
 if palm:apply(g,'SHRINKWRAP',target=o,wrap_method='PROJECT',use_project_y=True,use_positive_direction=True,use_negative_direction=False)
 else:apply(g,'SHRINKWRAP',target=o,wrap_method='NEAREST_SURFACEPOINT')
 press(g,width,depth)
def press(g,width,depth):
 O.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
 group=o.vertex_groups.new(name='Fold')
 O.mode_set(mode='EDIT');M.select_all(action='SELECT');O.vertex_group_assign();O.mode_set(mode='OBJECT')
 apply(o,'VERTEX_WEIGHT_PROXIMITY',vertex_group='Fold',target=g,proximity_mode='GEOMETRY',proximity_geometry={'EDGE'},min_dist=width,max_dist=0)
 apply(o,'DISPLACE',vertex_group='Fold',direction='NORMAL',strength=depth,mid_level=0)
 o.vertex_groups.remove(o.vertex_groups['Fold'])
 bpy.data.objects.remove(g,do_unlink=True)
def lines(paths,w,d):
 folds([[(x,-37,z) for x,z in path] for path in paths],w,d,True)
main=[
 [(-48,105),(-36,110),(-24,117),(-18,126),(-11,136),(-3,146),(6,151)],
 [(-36,92),(-26,103),(-19,114),(-12,127),(0,140),(9,148)],
 [(16,76),(5,82),(-2,93),(-4,111),(-4,130),(5,141),(13,145)],
 [(-24,69),(-16,63),(-4,62),(8,67),(17,70),(24,73)],
 [(-51,124),(-44,125),(-37,129),(-36,132)],
 [(-9,168),(-3,166),(5,165),(12,166)],
 [(32,129),(36,124),(42,119),(47,114)]]
# Pads and extensor apparatus
pads=[
 [(-32,-34,186),(-29,-38,190),(-24,-41,192)],
 [(-16,-45,190),(-11,-47,190),(-6,-51,190)],
 [(-38,-32,162),(-32,-37,163),(-27,-40,163)],
 [(-47,-28,139),(-44,-32,139),(-39,-35,139)],
 [(9,-18,175),(9,-22,183),(10,-24,190)],
 [(15,-34,197),(20,-39,201),(24,-44,202)],
 [(28,-52,204),(32,-57,205),(38,-64,207)],
 [(41,-36,132),(44,-37,136),(47,-39,141)]]
folds(pads,8,.66)
knuckles=[
 [(-11,-47,209),(-7,-47,212),(-4,-47,212),(-1,-46,209)],
 [(-28,-46,181),(-24,-46,184),(-21,-45,184),(-18,-43,181)],
 [(-37,-39,155),(-34,-38,157),(-31,-37,156),(-29,-35,153)],
 [(21,-46,220),(25,-46,222),(29,-44,222),(32,-43,219)],
 [(-31,-18,200),(-26,-17,203),(-21,-17,202)],
 [(-46,-20,179),(-42,-18,181),(-37,-17,181)],
 [(-53,-18,152),(-49,-16,154),(-44,-16,154)],
 [(6,-16,209),(10,-14,212),(16,-13,211)],
 [(58,-36,164),(62,-33,161),(65,-31,156)],
 [(0,18,153),(1,18,159),(0,17,165)],
 [(-17,20,154),(-15,21,160),(-16,18,165)],
 [(-35,17,144),(-34,18,150),(-35,16,156)],
 [(-46,15,130),(-45,15,135),(-46,13,140)]]
folds(knuckles,8.1,1.12)
folds([
 [(4,25,75),(1,25,94),(-1,24,122),(0,22,143),(0,19,157)],
 [(-7,28,84),(-11,27,114),(-14,24,140),(-15,21,159)],
 [(-12,28,86),(-18,26,109),(-29,22,131),(-34,19,148)],
 [(-17,26,83),(-24,23,108),(-40,20,121),(-46,15,134)],
 [(14,21,78),(21,14,89),(32,7,103),(44,-1,116),(49,-7,121)],
 [(4,-28,36),(4,-28,49),(6,-28,60)],
 [(15,-23,40),(17,-23,54),(20,-22,65)]
 ],4.6,.62)
lines([
 [(-43,101),(-34,105),(-26,111),(-22,116)],
 [(-20,68),(-10,67),(2,69),(10,71)],
 [(14,83),(6,89),(2,99),(1,110),(1,123),(7,135)],
 [(19,87),(28,94),(35,105),(38,113)],
 [(-10,159),(-4,157),(2,158),(10,161)],
 [(-49,130),(-43,131),(-38,134)]],6,1.19)
soften(13)
lines(main,5,-.39)
lines(main,1.1,-.47)
lines([
 [(-19,59),(-12,57),(-2,58),(8,62),(15,65)],
 [(-27,77),(-20,73),(-11,72),(-2,75)],
 [(-11,77),(-8,89),(-14,110),(-14,120),(-9,132)],
 [(-32,84),(-25,90),(-22,98),(-21,103)],
 [(6,86),(13,78),(22,75)],
 [(12,82),(18,83),(22,86),(25,90)],
 [(28,126),(36,118),(41,110)],
 [(-8,170),(-2,168),(5,167),(11,168)],
 [(-30,154),(-24,151),(-15,152),(-11,155)],
 [(-43,141),(-37,139),(-32,140)],
 [(-52,120),(-43,122),(-40,124)]],1,-.28)
# dorsal and flexion folds at the joints
joints=[
 [(-13,-51,207),(-10,-51,211),(-5,-48,212),(1,-45,210),(4,-42,205)],
 [(-30,-50,179),(-27,-49,183),(-24,-47,185),(-18,-43,182),(-16,-42,178)],
 [(-40,-42,152),(-36,-41,156),(-32,-38,157),(-28,-35,155)],
 [(18,-49,219),(22,-48,223),(26,-46,224),(31,-43,222),(34,-41,218)],
 [(-32,-19,196),(-29,-18,201),(-23,-16,203),(-17,-15,201),(-14,-15,198)],
 [(-48,-19,173),(-43,-18,178),(-38,-16,180),(-32,-15,177)],
 [(-55,-20,148),(-51,-17,153),(-46,-16,155),(-42,-15,153)],
 [(3,-17,207),(7,-16,211),(13,-14,212),(19,-13,209)],
 [(52,-45,164),(57,-40,164),(62,-35,161),(65,-29,155)],
 [(39,-37,150),(42,-42,146),(48,-44,143),(55,-42,144),(60,-39,148)],
 [(16,-49,209),(21,-50,205),(26,-48,203),(32,-44,205)],
 [(0,-26,196),(6,-29,192),(12,-31,191),(18,-29,195)],
 [(-32,-26,187),(-26,-28,182),(-21,-30,181),(-14,-28,183)],
 [(-47,-23,163),(-40,-26,159),(-33,-27,160)]]
folds(joints[:9],1.42,-.56)
folds(joints[9:-1],2.8,-.65)
folds(joints[9:-1],1,-.36)
folds([[(x,y+2,z+.25) for x,y,z in p] for p in joints[:9]],1,-.35)
lines([
 [(31,127),(32,123),(37,119),(43,114)],
 [(34,132),(40,125),(46,121),(50,117)],
 [(40,134),(47,130),(54,128),(59,129)],
 [(41,138),(48,134),(53,132),(59,133)],
 [(-43,108),(-32,114),(-28,118)],
 [(-22,62),(-16,61),(-7,60),(-3,61)],
 [(-11,164),(-6,163),(1,162),(9,164)],
 [(6,85),(0,90),(-6,99),(-10,110)],
 [(-14,66),(-6,65),(4,68),(13,73)]],1.12,-.30)
folds([
 [(-11,-54,206),(-7,-54,209),(-2,-52,211),(3,-48,208)],
 [(-29,-52,177),(-25,-52,182),(-21,-49,183),(-16,-44,179)],
 [(-38,-45,151),(-34,-44,155),(-29,-40,155),(-26,-37,152)],
 [(21,-53,219),(25,-52,222),(30,-48,222),(34,-45,219)],
 [(53,-45,164),(60,-41,163),(64,-36,158)],
 [(42,-40,147),(48,-44,144),(55,-42,146),(60,-38,150)]
 ],1.1,-.35)
soften(3,.49)
# Project a rounded plate onto the fingertip and indent its perimeter.
def nail(center,direction,normal,w,l):
 z=Vector(normal).normalized()
 x=Vector(direction).cross(z).normalized()
 y=z.cross(x)
 q=Matrix((x,y,z)).transposed().to_quaternion()
 M.primitive_plane_add(size=2,location=Vector(center)+z*14,rotation=q.to_euler(),enter_editmode=True)
 T.resize(value=(w*.57,l*.57,1),orient_type='LOCAL')
 O.mode_set(mode='OBJECT')
 apply(active(),'SUBSURF',levels=4,boundary_smooth='ALL')
 a=active();a.name='Nail'
 apply(a,'SHRINKWRAP',target=o,wrap_method='PROJECT',use_project_z=True,use_positive_direction=False,use_negative_direction=True,offset=.34)
 apply(a,'SMOOTH',iterations=3,factor=.55)
 O.duplicate()
 rim=active()
 O.mode_set(mode='EDIT')
 M.select_all(action='SELECT');M.region_to_loop();M.select_mode(type='VERT');M.select_all(action='INVERT');M.delete(type='VERT')
 O.mode_set(mode='OBJECT')
 press(rim,1.48,-.34)
 O.select_all(action='DESELECT');a.select_set(True);C.view_layer.objects.active=a
 apply(a,'SOLIDIFY',thickness=1.4,offset=-1)
 apply(a,'BEVEL',width=.22,segments=2,angle_limit=.8,limit_method="ANGLE")
 O.shade_smooth()
nail((39.5,-65.5,217),(.57,-.81,.39),(-.04,-.29,.96),11,13.5)
nail((9,-64,194),(.64,-.67,-.39),(-.19,-.66,.73),12.5,15)
nail((-10,-60,164),(.65,-.63,-.54),(-.2,-.76,.62),11.5,14)
nail((-22,-50,139),(.68,-.58,-.51),(-.19,-.75,.63),9.7,12)
nail((49,-50,169),(-.4,-.67,.63),(.87,-.5,.18),11.8,16)
O.select_all(action='SELECT')
C.view_layer.objects.active=o
O.join()
def finish():
 O.mode_set(mode='EDIT');M.select_all(action='SELECT')
 M.bisect(plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,use_fill=True)
 O.mode_set(mode='OBJECT')
 O.shade_smooth()
 bpy.context.view_layer.update()
 o.scale.z=230/o.dimensions.z
 O.transform_apply(location=False,rotation=False,scale=True)
 C.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
finish()
