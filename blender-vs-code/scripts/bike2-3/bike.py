import bpy as b
from mathutils import Vector as V
from math import *
b.ops.wm.read_factory_settings(use_empty=True)
C=b.context
C.scene.unit_settings.system='METRIC'
C.scene.unit_settings.scale_length=.001
C.scene.unit_settings.length_unit='MILLIMETERS'
def place(o,p,q=None):
 o.location=p
 if q is not None:o.rotation_euler=q.to_euler()
 return o
def smooth(o):
 for f in o.data.polygons:f.use_smooth=True
 return o
def bevel(o,w,n=3):
 if w:
  m=o.modifiers.new('Fillet','BEVEL');m.width=w;m.segments=n
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
cache={}
def part(k,op,**args):
 if k in cache:
  o=cache[k].copy();C.collection.objects.link(o)
 else:
  op(**args);o=C.object;cache[k]=o
 return o
def rod(a,d,r,w=0,n=20,name='Axle'):
 a,d=V(a),V(d);v=d-a
 o=part(('c',n),b.ops.mesh.primitive_cylinder_add,vertices=n)
 o.name=name;o.scale=(r,r,v.length/2)
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4 and n>8
 return place(o,(a+d)/2,v.to_track_quat('Z','Y'))
def ball(p,s,n=20):
 o=part(('s',n),b.ops.mesh.primitive_uv_sphere_add,segments=n,ring_count=n//2)
 o.scale=s if type(s)==tuple else (s,s,s)
 return place(smooth(o),p)
def box(p,s,w=0,rot=0):
 k=('b',s,w)
 new=k not in cache
 o=part(k,b.ops.mesh.primitive_cube_add,size=1)
 if new:
  o.dimensions=s;b.ops.object.transform_apply(location=False,rotation=False,scale=True);bevel(o,w)
 o.rotation_euler[1]=rot
 return place(o,p)
def tube(r,*pts,loop=False,res=6,br=3,name='Tube',poly=False):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=res;c.bevel_depth=r;c.bevel_resolution=br;c.use_fill_caps=True
 s=c.splines.new('POLY' if poly else 'BEZIER')
 ps=s.points if poly else s.bezier_points;ps.add(len(pts)-1)
 for i,(p,t) in enumerate(zip(ps,pts)):
  p.co=(*t[:3],1) if poly else t[:3]
  if not poly:p.handle_left_type=p.handle_right_type='AUTO'
  if len(t)>3:p.radius=t[3]
 s.use_cyclic_u=loop
 o=b.data.objects.new(name,c);C.collection.objects.link(o);return o
def lathe(x,profile,start=0,end=360,name='Rim'):
 o=tube(0,*[(a,y,0) for a,y in profile],loop=end==360,poly=True,name=name)
 b.ops.object.select_all(action="DESELECT");C.view_layer.objects.active=o;o.select_set(True);b.ops.object.convert(target='MESH')
 m=o.modifiers.new('Revolve','SCREW');m.axis='Y';m.angle=-radians(end-start);m.steps=m.render_steps=round((end-start)*.6);m.use_merge_vertices=True;m.use_smooth_shade=True
 if end!=360:
  solid=o.modifiers.new("Rolled steel","SOLIDIFY");solid.thickness=4;solid.offset=0
  bevel(o,1.4,3)
 o.location=(x,0,350);o.rotation_euler.y=-radians(start)
 return o
def tire(x):
 b.ops.mesh.primitive_circle_add(vertices=32,radius=20)
 o=C.object;o.name='Tyre'
 b.ops.object.mode_set(mode='EDIT');b.ops.transform.resize(value=(1,1.12,1));b.ops.transform.translate(value=(330,0,0));b.ops.object.mode_set(mode='OBJECT')
 m=o.modifiers.new('Revolve','SCREW');m.axis='Y';m.angle=-2*pi;m.steps=m.render_steps=256;m.use_merge_vertices=True
 o.location=(x,0,350)
R=-621;F=601;B=-99;Z=279;S=-320;H=404
for x in [R,F]:
 tire(x)
 lathe(x,[(294,-10),(295,-14),(300,-15),(311,-15),(313,-14),(314,-11),(314,11),(313,14),(311,15),(300,15),(295,14),(294,10)])
 guard=lathe(x,[(348,-28),(351,-26),(358,-21),(364,-12),(366,0),(364,12),(358,21),(351,26),(348,28)],* ((-9,177) if x==R else (76,195)),name='Mudguard')
 guard.location.z+=5 if x==R else 6
 guard.location.x+=2 if x==R else 3
 for side in [-1,1]:
  lathe(x,[(310,side*14),(311,side*17),(313,side*17),(314,side*14)])
 rod((x,-63,350),(x,63,350),10)
 rod((x,-34,350),(x,34,350),16)
 for i in [-1,1]:
  rod((x,i*29,350),(x,i*34,350),33,n=40)
  rod((x,i*34,350),(x,i*58,350),20)
  rod((x,i*65,350),(x,i*78,350),13,n=6)
  rod((x,i*77,350),(x,i*82,350),8,n=24)
  rod((x,i*81,350),(x,i*84,350),6,n=20)
  rod((x,i*64,350),(x,i*68,350),15,n=32)
  rod((x,i*66,350),(x,i*70,350),14,n=32)
  for j in range(9):
   t=j*2*pi/9
   ball((x+29*cos(t),i*34,350+29*sin(t)),2.5,10)
  a=radians(159 if x==R else 182)
  tube(4,(x,i*62,350),(guard.location.x+358*cos(a),i*27,guard.location.z+358*sin(a)),(guard.location.x+366*cos(a),0,guard.location.z+366*sin(a)),br=2)
 spokes=32 if x==R else 34
 for j in range(spokes):
  a=(j+(.67 if x==R else .85))*2*pi/spokes;h=a+(.78 if j%4<2 else -.78)
  p=V((x+28*cos(h),(-1)**j*32,350+28*sin(h)));q=V((x+298*cos(a),0,350+298*sin(a)))
  ball(p,2.4,10);rod(p,q,1.28,n=8,name='Spoke');rod(q,q+(p-q).normalized()*12,2.6,n=8)
seat=(S,0,780);bb=(B,0,Z)
tube(17,bb,seat,(-325,0,808))
tube(15,seat,(H,0,811))
tube(18,bb,(411,0,767))
def head(z):return (H-(z-811)*.248,0,z)
tube(22,head(711),head(864))
for z,r,l in [(711,26,12),(863,25,10),(878,21,10)]:
 rod(head(z-l/2),head(z+l/2),r,n=40)
tube(16,head(862),head(945),(429,0,994))
for z,r,l in [(870,22,9),(701,23,9),(856,24,5),(720,23,5)]:
 rod(head(z-l/2),head(z+l/2),r,n=40)
ball((432,0,693),(23,51,22))

rod((B,-51,Z),(B,51,Z),30)
for i in [-1,1]:
 tube(13,(B,i*19,Z),(-290,i*31,295),(R,i*60,350,.75))
 tube(10,(S,0,782),(S-66,i*32,695),(R,i*60,350,.78))
 tube(19,(431,0,704),(448,i*38,682),(488,i*47,555,.94),(549,i*48,421,.74),(F,i*48,350,.48))
 for x in (R,F):
  rod((x,i*50,350),(x,i*65,350),18)
  tube(13,(x,i*59,350,1.28),(x+(34 if x==R else -18),i*54,350+(-5 if x==R else 24),.81))
 tube(11,(R,i*58,350),(R+15,i*57,371,.74))
tube(14,(-320,0,795),(-371,0,912))
def collar(p,vec,r,length,n=32):
 d=V(vec).normalized()*length/2
 return rod(V(p)-d,V(p)+d,r,n=n)
collar((-325,0,806),(-.44,0,1),21,17)
collar((-345,0,800),(0,1,0),8,34)
collar((-370,0,903),(-.44,0,1),26,16)
box((-385,0,916),(40,76,18),5)
ball((-377,0,904),(30,29,14))
collar((-379,0,916),(0,1,0),8,84)
# Saddle formed by successive face extrusions
b.ops.mesh.primitive_cube_add(size=2,location=(-549,0,984))
o=C.object;o.name='Leather saddle'
b.ops.object.mode_set(mode='EDIT')
b.ops.transform.resize(value=(5,37,13))
b.ops.mesh.select_all(action='DESELECT');b.ops.object.mode_set(mode='OBJECT')
for f in o.data.polygons:f.select=f.normal.x>.9
C.tool_settings.mesh_select_mode=(False,False,True)
b.ops.object.mode_set(mode='EDIT')
last=(-544,37,13,984)
for x,y,h,z in [(-529,80,27,980),(-493,103,39,973),(-430,102,49,960),(-372,66,40,958),(-306,39,27,974),(-223,37,25,977),(-214,25,20,972),(-211,10,9,971)]:
 X,Y,L,T=last
 b.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value':(x-X,0,z-T)})
 b.ops.transform.resize(value=(1,y/Y,h/L));last=(x,y,h,z)
b.ops.object.mode_set(mode='OBJECT');smooth(o)
m=o.modifiers.new('Padding','SUBSURF');m.levels=m.render_levels=3
for i in [-1,1]:
 tube(5,(-522,i*66,966),(-460,i*44,911),(-424,i*32,908),(-342,i*31,914),(-299,i*23,952))
 for x,y,z in [(-505,87,975),(-447,95,957),(-243,35,968)]:ball((x,i*y,z),(8,4,8))
 collar((-385,i*39,916),(0,1,0),7,7,6)
 collar((-345,i*18,800),(0,1,0),5,5,6)
 # Small saddle support coils
 b.ops.mesh.primitive_circle_add(vertices=12,radius=2.3)
 spring=C.object;spring.name="Coil"
 b.ops.object.mode_set(mode='EDIT')
 b.ops.transform.rotate(value=pi/2,orient_axis='X')
 b.ops.transform.translate(value=(11,0,0))
 b.ops.object.mode_set(mode='OBJECT')
 spring.location=(-469,i*46,917)
 m=spring.modifiers.new('Pitch','SCREW');m.steps=m.render_steps=32;m.iterations=3;m.screw_offset=6
 b.ops.object.modifier_apply(modifier=m.name)
 b.ops.object.mode_set(mode='EDIT')
 b.ops.mesh.select_all(action='SELECT')
 b.ops.mesh.fill_holes(sides=12)
 b.ops.mesh.normals_make_consistent(inside=False)
 b.ops.object.mode_set(mode='OBJECT')
 for z in [917,935]:collar((-469,i*46,z),(0,0,1),14,5)
tube(15,*[(x,y*i,z) for i in [-1,1] for x,y,z in ([(356,531,1045),(382,308,1051),(402,179,1038),(429,88,994)] if i==-1 else [(429,88,994),(402,179,1038),(382,308,1051),(356,531,1045)])])
collar((429,0,994),(0,1,0),25,38)
for i in [-1,1]:
 rod((354,535*i,1045),(377,365*i,1049),21,n=36)
 collar((379,354*i,1049),(-.12,i,0),22,19)
# planar castings
def plate(name,p,paths,t,w,res=3):
 o=tube(w,*paths[0],loop=True,name=name,res=res,br=2)
 c=o.data;c.dimensions='2D';c.fill_mode='BOTH';c.extrude=t/2
 for path in paths[1:]:
  s=c.splines.new('BEZIER');s.bezier_points.add(len(path)-1);s.use_cyclic_u=True
  for pt,co in zip(s.bezier_points,path):
   pt.co=co;pt.handle_left_type=pt.handle_right_type='AUTO'
 o.location=p;o.rotation_euler.x=pi/2
 return o
def rot(a,x,z):return (x*cos(a)-z*sin(a),x*sin(a)+z*cos(a),0)
def circle(r):return [rot(i*pi/6,r,0) for i in range(12)]
Y=-44
holes=[]
for j in range(5):
 a=radians(-24+j*72)
 holes.append([rot(a,x,z) for x,z in [(34,0),(44,-15),(73,-30),(83,-23),(87,0),(83,23),(73,30),(44,15)]])
 x,z,_=rot(a+pi/5,75,0)
 collar((B+x,Y-8,Z+z),(0,1,0),7,5)
 collar((B+x,Y-11,Z+z),(0,1,0),4.8,3,6)
plate('Spider',(B,Y,Z),[circle(96)]+holes,8,2,6)
plate('Inner lip',(B,Y-6,Z),[circle(94),circle(90)],1,1,5)
collar((R,Y,350),(0,1,0),36,7,48)
for x,z,r,count in [(B,Z,101,42),(R,350,39,16)]:
 for j in range(count):
  a=2*pi*j/count
  box((x+(r-2)*cos(a),Y,z+(r-2)*sin(a)),(11,6,6),1.7,-a)
# Chain, external tangents and wrap
A=atan2(Z-350,B-R);delta=acos(-62/hypot(Z-350,B-R))
top=A+delta;bottom=A-delta
def linkpoint(x,z,r,a):return V((x+r*cos(a),Y,z+r*sin(a)))
pins=[]
for x,z,r,st,en,n in [(B,Z,101,top,bottom,23),(R,350,39,bottom,top-2*pi,7)]:
 for j in range(n):pins.append(linkpoint(x,z,r,st+(en-st)*j/n))
 p=linkpoint(x,z,r,en);q=linkpoint(R if x==B else B,350 if x==B else Z,39 if x==B else 101,en)
 for j in range(34):pins.append(p.lerp(q,j/34))
shape=[(x,z,0) for x,z in [(-13,0),(-10,5),(-6,5.5),(0,4),(6,5.5),(10,5),(13,0),(10,-5),(6,-5.5),(0,-4),(-6,-5.5),(-10,-5)]]
master=plate('Side plate',(0,0,0),[shape],1.6,.5,2)
for j,p in enumerate(pins):
 q=pins[(j+1)%len(pins)]
 for i in [-1,1]:
  o=master.copy();C.collection.objects.link(o);o.location=(p+q)/2+V((0,i*(5 if j%2 else 7.6),0))
  o.rotation_euler.y=-atan2(q.z-p.z,q.x-p.x)
 collar(p,(0,1,0),4,9,12);collar(p,(0,1,0),2.7,20,12);collar(p,(0,1,0),1.45,22,10)
b.data.objects.remove(master,do_unlink=True)
for i in [-1,1]:
 x=B+(132 if i==1 else -106);z=Z-(149 if i==1 else -169)
 collar((B,-55*i,Z),(0,1,0),16,25)
 collar((B,-61*i,Z),(0,1,0),22,15)
 tube(16,(B,-64*i,Z,1.22),(B+(x-B)*.26,-64*i,Z+(z-Z)*.26,.92),(x,-64*i,z,.88))
 collar((x,-64*i,z),(0,1,0),15,24)
 collar((B,-79*i,Z),(0,1,0),13,7)
 collar((B,-84*i,Z),(0,1,0),9,4,8)
 collar((B,-71*i,Z),(0,1,0),11,24)

 y=-125*i+10
 for side in [-1,1]:
  for level in [-10,10]:
   box((x+side*41,y,z+level),(12,80,7),2)
   box((x,y+side*41,z+level),(79,12,7),2)
  for d in [-1,1]:
   box((x+side*39,y+d*39,z),(18,18,26),5)
   for l in [-1,1]:
    collar((x+side*37,y+d*37,z+l*14),(0,0,1),4,3,8)
  box((x,y+side*41,z),(18,12,25),4)
  for l in [-1,1]:
   collar((x+side*41,y,z+14*l),(0,0,1),4,3,8)
 rod((x,-64*i,z),(x,y,z),10)
 collar((x,y,z),(0,1,0),12,96)
 collar((x,y-49*i,z),(0,1,0),8,6)
# Seat bridge and brake arches
tube(9,(-405,-35,663),(-399,0,665),(-405,35,663))
for front in [True,False]:
 cx=F if front else R
 a=radians(104 if front else 58)
 def local(u,y,h,*r):return (cx+h*cos(a)+u*sin(a),y,350+h*sin(a)-u*cos(a),*r)
 u=0 if front else -26
 if front:
  rod(local(-67,0,389),local(12,0,389),8)
  front_end=local(u,-27,421)
 else:
  rod(local(-40,0,389),local(24,0,389),8)
  rear_end=local(u,-27,421)
 collar(local(u,0,389),(sin(a),0,-cos(a)),11,23)
 for i in [-1,1]:
  ball(local(u,i*46,303),13)
  tube(9,local(u,i*46,302,1.45),local(u,i*50,336,.8),local(u,i*38,375),local(u,0,388),local(u,-i*26,380))
  rod(local(u,i*26,305),local(u,i*59,305),10)
  rod(local(u,i*55,305),local(u,i*65,305),7,n=6)
  collar(local(u,i*60,305),(0,1,0),8,4)
  collar(local(u,i*66,305),(0,1,0),4,3)
  shoe=box(local(u,i*22,305),(49,13,17),4,pi/2-a)
  collar(local(u,i*43,361),(0,1,0),7,20)
  collar(local(u,i*54,361),(0,1,0),4,4,6)
 rod(local(u,-27,378),local(u,-27,422),6)
 rod(local(u,-27,399),local(u,-27,410),10,n=8)
 rod(local(u,-27,411),local(u,-27,419),7,n=16)
# brake levers
for i in [-1,1]:
 collar((380,341*i,1049),(-.12,i,0),20,9)
 collar((354,535*i,1045),(-.12,i,0),19.8,4)
 ball((354,535*i,1045),(19,5,19),32).rotation_euler.z=i*.12
 collar((378,367*i,1049),(-.12,i,0),21.6,3)
 tube(14,(386,i*354,1045),(399,i*350,1030,.84),(417,i*333,1002,1.05))
 collar((399,i*350,1030),(1,0,0),7,31,8)
 collar((415,i*350,1030),(1,0,0),4.5,4,12)
 tube(9,(423,i*305,1004),(409,i*365,1000),(414,i*414,1001,.9),(415,i*489,992,.69),(406,i*536,972,.68))
 ball((406,i*536,972),(7,7,10))
 collar((423,i*309,1004),(0,1,0),9,15,10)
collar((451,0,983),(1,0,0),6,13,6)
# housings
tube(3.4,(423,-305,1004),(471,-265,977),(454,-198,904),(371,-105,839),(217,-19,802),(44,-19,795),(-185,-19,782),(-360,-27,766),rear_end,res=16)
tube(3.4,(423,305,1004),(409,226,960),(423,94,859),(462,0,806),front_end,res=16)
for x in [-184,219]:
 z=780+(x-S)*31/(H-S)
 collar((x,0,z),(1,0,.043),18,15)
 collar((x,-19,z-7),(1,0,.043),5,17)
# retracted kickstand
box((-194,30,267),(61,65,30),6)
collar((-213,61,253),(0,1,0),16,36)
tube(10,(-213,65,253),(-290,64,249),(-545,55,276))
rod((-526,56,274),(-558,54,277),12)
ball((-559,54,277),12)
# Hide selection outlines when opening the file
b.ops.object.select_all(action='DESELECT')
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.clip_end=25000
   space.region_3d.view_distance=1850
   space.region_3d.view_location=(0,0,527)
   space.region_3d.view_rotation=V((-.5,.86,-.16)).to_track_quat('-Z','Y')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
