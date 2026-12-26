import bpy as b
from math import *
from mathutils import Vector as V
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
def group(n):
 global col
 col=b.data.collections.new(n); sc.collection.children.link(col)
group('Workshop')
cache={}
def obj(name,data,p):
 o=b.data.objects.new(name,data);col.objects.link(o);o.location=p;return o
def mod(o,t,**kw):
 m=o.modifiers.new(t,t)
 for k,v in kw.items():setattr(m,k,v)
 return m
def prim(t,p,size,n=16,axis=None,be=0):
 key=t,n
 if key not in cache:
  if t=='tube': b.ops.mesh.primitive_cylinder_add(vertices=n)
  elif t=='cap': b.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2)
  else:b.ops.mesh.primitive_cube_add()
  q=b.context.object
  for f in q.data.polygons:f.use_smooth=t=='cap' or t=='tube' and len(f.vertices)==4
  cache[key]=q.data;b.data.objects.remove(q,do_unlink=True)
 o=obj(t,cache[key],p);o.scale=size
 if axis is not None:o.rotation_euler=V(axis).to_track_quat('Z','Y').to_euler()
 if be:mod(o,'BEVEL',width=be,segments=3,harden_normals=True)
 return o
def rod(a,d,r,n=20,be=0):
 a=V(a);d=V(d);return prim('tube',(a+d)/2,(r,r,(a-d).length/2),n,d-a,be)
def ax(x,y,z,r,w,n=32,be=.1):return rod((x,y-w/2,z),(x,y+w/2,z),r,n,be)
def ball(p,r,n=16):return prim('cap',p,(r,r,r) if isinstance(r,(int,float)) else r,n)
def box(p,size,be=.22):return prim('block',p,V(size)/2,be=be)
def path(pts,r=0,loop=False,poly=False,res=8,bv=3,name='Bend'):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=res;c.bevel_depth=r;c.bevel_resolution=bv;c.use_fill_caps=True
 s=c.splines.new('POLY' if poly else 'BEZIER');s.use_cyclic_u=loop
 if poly:
  s.points.add(len(pts)-1)
  for q,p in zip(s.points,pts):q.co=(*p,1)
 else:
  s.bezier_points.add(len(pts)-1)
  for q,p in zip(s.bezier_points,pts):
   q.co=p[:3];q.handle_left_type=q.handle_right_type='AUTO'
   if len(p)>3:q.radius=p[3]
 return obj(name,c,(0,0,0))
def spin(x,y,z,profile,start=0,arc=360,n=144,name='Rim'):
 o=path([(r,w,0) for r,w in profile],0,arc==360,True,name=name);o.location=x,y,z;o.rotation_euler.y=-radians(start)
 mod(o,'SCREW',axis='Y',angle=-radians(arc),steps=n,render_steps=n,use_merge_vertices=True,use_smooth_shade=True)
 return o
def ring(x,y,z,r,h,w,**kw):
 return spin(x,y,z,[(r-h,-w),(r+h,-w),(r+h,w),(r-h,w)],**kw)
R=-601;F=590;B=-74;Z=290
S=(-312,0,795);H=(399,0,819);L=(413,0,774);C=(425,0,731)
for x in [R,F]:
 group('Front wheel' if x==F else 'Rear wheel')
 spin(x,0,350,[(306,-13),(309,-18),(315,-21),(322,-22),(331,-21.8),(338,-20),(344,-16),(348,-10),(350,-4),(350,4),(348,10),(344,16),(338,20),(331,21.8),(322,22),(315,21),(309,18),(306,13)],name='Tyre')
 spin(x,0,350,[(290,-5),(292,-10),(293,-14),(305,-14),(306,-16),(308,-16),(309,-13),(309,13),(308,16),(306,16),(305,14),(293,14),(292,10),(290,5)])
 ax(x,0,350,14,102)
 ax(x,0,350,8,121 if x==F else 156)
 for s in [-1,1]:
  y=s*(35 if x==F else 36)
  ax(x,y,350,31,5);ax(x,y,350,20,14);ax(x,s*47,350,15,9)
  e=65 if x==F else 80
  ax(x,s*(e-5),350,14,4);ax(x,s*e,350,11,9,6);ax(x,s*(e+5),350,7,5)
 for i in range(36):
  a=radians(i*10+3);s=(-1)**i;d=a+radians((23 if x==F else 11)*(1 if i%4<2 else -1))
  u=V((x+26*cos(d),s*36,350+26*sin(d)));v=V((x+292*cos(a),0,350+292*sin(a)))
  rod(u,v,1.36,8);rod(v+(u-v).normalized()*11,v,2.45,8);ball(u+V((0,s*2,0)),3,8)
 start,arc=(-12,187) if x==R else (77,116)
 guard=spin(x,0,350,[(349,-32),(356,-31),(362,-25),(370,-16),(372,0),(370,16),(362,25),(356,31),(349,32)],start,arc,96,'Mudguard')
 mod(guard,'SOLIDIFY',thickness=4,offset=0)
 mod(guard,'BEVEL',width=1.35,segments=3)
 a=radians(155 if x==R else 180)
 def stay(r,y):return (x+r*cos(a),y,350+r*sin(a))
 path([stay(362,-34),stay(372,-25),stay(376,0),stay(372,25),stay(362,34)],4)
 for s in [-1,1]:
  rod(stay(363,s*34),(x,s*(58 if x==F else 71),350),4)
group('Diamond')
bb=(B,0,Z)
for a,d,r in [(bb,S,18),(S,H,16),(bb,L,19),((386,0,879),C,21)]:rod(a,d,r,40)
ax(B,0,Z,28,104)
for s in [-1,1]:
 rear=(R,64*s,350)
 ax(R,s*64,350,21,12)
 path([rear,(-520,61*s,340),(-260,48*s,311),(-175,31*s,301),(B,s*30,Z)],12)
 path([rear,(-490,s*50,505),(-370,s*30,710),(-312,s*9,795)],10)
 path([(425,s*9,720,1.25),(443,s*42,699,1.18),(484,s*47,587,1),(536,s*50,450,.78),(590,s*52,350,.56)],16)
 ax(F,s*53,350,17,12)
ball((436,0,705),(25,53,23),28)
def along(p,d,t):return V(p)+V(d).normalized()*t
for p,d,r,parts in [(S,(-.425,0,1),15,[(0,26,18),(17,36,23),(30,124,15),(116,132,27)]),((386,0,879),(-.29,0,1),15,[(-8,6,25),(6,17,20),(16,90,15),(-163,-148,25)])]:
 for a,h,w in parts:rod(along(p,d,a),along(p,d,h),w,32,.13)
ax(-342,0,819,8,46)
group('Cockpit')
path([(368,0,937),(364,0,961),(423,0,1009)],16)
ax(423,0,1009,25,37)
for s in [-1,1]:
 path([(423,0,1009),(419,s*142,1009),(392,s*296,1063),(380,s*397,1069),(340,s*558,1060)],15)
 rod((381,s*396,1069),(340,s*564,1060),20,32,.09)
 rod((387,s*370,1069),(381,s*396,1069),21,32,.09)
 path([(384,s*383,1069),(395,s*383,1041),(417,s*383,1016)],12)
 path([(417,s*383,1016,1.35),(435,s*449,1016),(437,s*522,1001),(410,s*584,981,.74)],8)
 ball((410,s*584,981),7)
 rod((417,s*388,1016),(417,s*358,1016),8)
 rod((382,s*383,1038),(409,s*383,1038),6)
group('Saddle')
# transverse sections lofted with edit bridge
b.ops.object.select_all(action='DESELECT')
loops=[]
for x,w,h,z in [(-533,8,6,1017),(-526,67,24,1021),(-500,98,33,1021),(-448,110,42,1010),(-401,96,48,1002),(-351,59,32,1011),(-306,45,27,1019),(-228,39,26,1021),(-201,30,21,1020),(-193,9,7,1018)]:
 b.ops.mesh.primitive_circle_add(vertices=16,location=(x,0,z),rotation=(0,pi/2,0))
 q=b.context.object;q.scale=h,w,1;loops.append(q)
for q in loops:q.select_set(True)
b.ops.object.join();b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.bridge_edge_loops();b.ops.mesh.select_all(action='SELECT');b.ops.mesh.fill_holes(sides=20);b.ops.mesh.select_all(action='SELECT');b.ops.mesh.normals_make_consistent();b.ops.object.mode_set(mode='OBJECT')
mod(b.context.object,'SUBSURF',levels=2,render_levels=2)
ax(-362,0,945,15,65)
for s in [-1,1]:
 path([(-498,62*s,1017),(-448,45*s,958),(-405,s*28,946),(-318,s*28,950),(-247,s*22,1009)],5)
 for x,y,z in [(-500,94,1016),(-448,100,993),(-232,34,1008)]:ball((x,y*s,z),8)
b.context.object.name='Leather shell'
for o in [*col.objects,b.context.object]:
 o.location+=V((0,0,-27))
group('Transmission')
Y=-54
def plate(x,y,z,out,holes,depth,edge,name,res=5):
 o=path([(u,v,0) for u,v in out],edge,True,res=res,bv=2,name=name)
 c=o.data;c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth
 for hole in holes:
  sp=c.splines.new('BEZIER');sp.bezier_points.add(len(hole)-1);sp.use_cyclic_u=True
  for q,p in zip(sp.bezier_points,hole):
   q.co=(*p,0);q.handle_left_type=q.handle_right_type='AUTO'
 o.rotation_euler.x=pi/2;o.location=x,y,z
 return o
def rotate(u,v,a):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
holes=[]
for i in range(5):
 a=pi/2+i*tau/5
 holes.append([rotate(u,v,a+pi/5) for u,v in [(28,0),(40,-16),(67,-34),(77,-27),(82,0),(77,27),(67,34),(40,16)]])
 u,v=rotate(71,0,a)
 ax(B+u,Y-5,Z+v,7,6,20);ax(B+u,Y-8,Z+v,4,3,6)
plate(B,Y,Z,[(90,0),(0,90),(-90,0),(0,-90)],holes,2.5,1.6,'Spider',10)
ax(R,Y,350,33,7,40)
ax(B,0,Z,20,146)
for x,z,r,n in [(B,Z,94,38),(R,350,37,15)]:
 for i in range(n):
  a=(i+.5)*tau/n+(1.56 if x==B else -1.79)
  o=plate(x+r*cos(a),Y,z+r*sin(a),[(-6,-3.9),(0,-3.1),(4,-2),(5,0),(4,2),(0,3.1),(-6,3.9)],[],1.9,.8,'Tooth',4)
  o.rotation_euler.y=-a
group('Roller chain')
D=hypot(B-R,Z-350)
alpha=atan2(Z-350,B-R)
beta=asin((97-38)/D)
top=alpha+pi/2+beta
bottom=alpha-pi/2-beta
run=D*cos(beta)
span=97*(pi+2*beta)
length=2*run+span+38*(pi-2*beta)
def chain(t):
 if t<run:return R+38*cos(top)+t*sin(top),350+38*sin(top)-t*cos(top)
 t-=run
 if t<span:return B+97*cos(top-t/97),Z+97*sin(top-t/97)
 t-=span
 if t<run:return B+97*cos(bottom)+t*sin(bottom),Z+97*sin(bottom)-t*cos(bottom)
 a=bottom-(t-run)/38
 return R+38*cos(a),350+38*sin(a)
N=92
for i in range(N):
 x,z=chain(i*length/N);u,v=chain((i+1)*length/N)
 ax(x,Y,z,4,9,12,0)
 ax(x,Y,z,2.75,20,12,.06)
 for s in [-1,1]:
  pos=((x+u)/2,Y+s*(5+2*i%4),(z+v)/2)
  if not i and s==-1:
   link=plate(*pos,[(-13,0),(-9,-5),(0,-3.7),(9,-5),(13,0),(9,5),(0,3.7),(-9,5)],[],.64,.38,'Link',3)
   piece=link
  else:piece=obj('Link',link.data,pos)
  piece.rotation_euler=(pi/2,-atan2(v-z,u-x),0)
group('Pedals')
for s in [-1,1]:
 x=B-125*s;z=Z+153*s;y=s*78
 ax(B,y,Z,22,19);ax(B,y+s*11,Z,12,6);ax(B,y+s*15,Z,9,4)
 path([(B,y,Z,1.45),(B-22*s,y,Z+28*s,1.06),(x+18*s,y,z-22*s,.92),(x,y,z,.94)],14,res=5,bv=5)
 ax(x,y,z,15,19);ax(x,y-s*10,z,8,4)
 ax(x,124*s,z,8,92)
 ax(x,139*s,z,12,64)
 y=s*144
 # pierced top and bottom decks
 for j in [-1,1]:
  deck=plate(x,y,z+10*j,[(-47,-27),(-44,-37),(-34,-40),(34,-40),(44,-37),(47,-27),(47,27),(44,37),(34,40),(-34,40),(-44,37),(-47,27)],
   [[(-36,-21),(-31,-29),(31,-29),(36,-21),(36,21),(31,29),(-31,29),(-36,21)]],2,1.5,'Pedal frame',4)
  deck.rotation_euler.x=0
 for h in [-1,1]:
  for k in [-1,1]:
   box((x+40*h,y+32*k,z),(14,14,22),.45)
   rod((x+40*h,y+32*k,z-11),(x+40*h,y+32*k,z+11),7,16)
   for j in [-1,1]:
    rod((x+38*h,y+30*k,z+j*12),(x+38*h,y+30*k,z+j*16),4,8,.18)
  for j in [-1,1]:
   rod((x+42*h,y,z+j*11),(x+42*h,y,z+j*15),3,8)
  box((x,y+34*h,z),(21,14,24))
 ax(x,185*s,z,10,5)
 ax(x,188*s,z,7,3)
group('Side stand')
ax(-298,39,309,17,37)
path([(-298,39,309),(-348,65,254),(-456,76,265),(-575,82,276)],9)
rod((-575,82,276),(-545,81,273),12,16,.2)
rod((-360,65,255),(-318,53,283),13)
group('Calipers')
for x,deg,direction in [(R,63,-1),(F,103,1)]:
 a=radians(deg)
 def at(h,y,t=0):return (x+h*cos(a)+t*sin(a),y,350+h*sin(a)-t*cos(a))
 rod(at(392,0,-direction*57),at(392,0,15*direction),8)
 rod(at(392,0,-direction*47),at(372,0,-direction*47),7)
 rod(at(392,0,-direction*47),at(392,0,-direction*30),14)
 for s in [-1,1]:
  t=s*7
  path([at(299,46*s,0),at(330,s*43,t),at(373,s*38,t),at(392,0,t),at(379,-31*s,t)],8,bv=2)
  rod(at(299,17*s),at(299,54*s),7)
  rod(at(299,43*s),at(299,56*s),12,24,.2)
  rod(at(299,55*s),at(299,60*s),7,6,.15)
  rod(at(299,60*s),at(299,62*s),4)
  o=box(at(299,20*s),(46,14,15),.35);o.rotation_euler.y=pi/2-a
 rod(at(392,0,direction*12),at(392,0,direction*20),9,24,.2)
 rod(at(392,0,direction*19),at(392,0,direction*24),6,6)
 path([at(375,-38,-7),at(390,-35,-7),at(416,-28,-7)],6)
 rod(at(409,-28,-7),at(420,-28,-7),10,8,.15)
 rod(at(420,-28,-7),at(431,-28,-7),6)
group('Housing')
path([(417,-360,1016),(440,-298,1002),(438,-184,922),(365,-87,840),(234,-20,807)],3.6)
path([(234,-20,807),(-188,-20,793)],2.2,poly=True)
path([(-188,-20,793),(-316,-22,788),(-381,-26,760),(-412,-28,733)],3.6)
path([(417,360,1016),(429,292,1007),(430,158,952),(458,23,841),(486,-28,766)],3.5)
for x,z in [(234,813),(-188,799)]:
 rod((x-8,0,z),(x+8,0,z+.5),18.5,36,.12)
 rod((x-8,-18,z-6),(x+8,-18,z-6),5)
for s in [-1,1]:
 ax(417,356*s,1016,6,13,8)
 ax(423,s*18,1009,23,6)
 ax(-342,s*24,819,6,6,6)
 ax(-362,s*32,918,10,7,6)
 box((-362,s*27,918),(35,10,20))
 # double turn spring
 for j in range(2):
  path([(-463+15*cos(k*pi/4),s*49+15*sin(k*pi/4),933+j*12+k*1.5) for k in range(9)],2.6,res=4,bv=1)
 rod((-448,s*49,933),(-448,s*49,954),3)
 rod((384,383*s,1040),(406,383*s,1040),7,24,.15)
ax(423,0,990,6,45,6)
group('Hardware')
ax(-390,0,685,9,76)
rod((-390,0,685),(-379,0,676),10)
ax(-342,0,819,9,29)
for s in [-1,1]:
 rod((341,s*562,1060),(339,s*568,1059),19,32,.28)
 rod((379,s*401,1069),(378,s*406,1068),20.5,32,.13)
 rod((385,s*373,1058),(401,s*373,1025),7)
 rod((410,s*383,1038),(413,s*383,1038),4,6)
 ax(B,94*s,Z,10,4)
 ax(B,97*s,Z,8,4)
 ax(R,73*s,350,16,4)
 ax(F,59*s,350,15,3)
 ax(F,71*s,350,7,4)
 ax(-449,46*s,947,5,14)
ax(-361,0,916,13,53)
group('Trim')
for s in [-1,1]:
 path([(-519,49*s,978),(-467,71*s,958),(-402,68*s,946),(-348,43*s,959),(-300,32*s,974),(-226,28*s,977),(-203,12*s,981)],2.7)
 ax(-342,s*28,819,4,4)
 ax(-362,s*37,918,6,4)
 rod((417,s*383,1016),(420,s*383,1009),10)
 rod((397,s*373,1045),(408,s*369,1018),4)
 # bridge between the lever and adjuster
 ax(414,s*377,1018,11,26,24,.16)
 ax(423,s*22,990,5,5,6)
 ax(B,s*99,Z,9,3,24)
b.context.preferences.filepaths.save_version=0

# Reinforcement at the fork crown and the two blade sockets.
rod((430,0,713),(426,0,730),22,32,.12)
for s in [-1,1]:
 rod((441,40*s,706),(444,43*s,694),20,32,.13)
 rod((-448,49*s,957),(-448,49*s,986),3.4)
# Open at a useful scale in the standard modeling viewport.
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  space.clip_end=100000
  region=space.region_3d
  region.view_distance=2600
  region.view_location=(0,0,520)
  region.view_rotation=V((-.5,1,-.18)).to_track_quat('-Z','Y')
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
