import bpy as b
from math import *
from mathutils import Vector as V
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit='MILLIMETERS'
def mod(o,k,**args):
 m=o.modifiers.new(k,k)
 for a,v in args.items():setattr(m,a,v)
 return m
def obj(n,d):
 o=b.data.objects.new(n,d);scene.collection.objects.link(o);return o
cache={}
def prim(k,n,p,s,name):
 if (k,n) not in cache:
  if k=='c':b.ops.mesh.primitive_cylinder_add(vertices=n)
  elif k=='s':b.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2)
  else:b.ops.mesh.primitive_cube_add()
  o=b.context.object;cache[k,n]=o.data
  for f in o.data.polygons:f.use_smooth=k=='s' or (k=='c' and len(f.vertices)==4)
 else:o=obj(name,cache[k,n])
 o.name=name;o.location=p;o.scale=s;return o
def roundedge(o,w,seg=3):
 if w:mod(o,'BEVEL',width=w,segments=seg,harden_normals=True)
 return o
def box(p,s,w=0,name='Block',seg=3):
 o=prim('b',0,p,V(s)/2,name)
 if w:
  o.data=o.data.copy()
  with b.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]):
   b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return roundedge(o,w,seg)
def ball(p,s,n=24,name='Cap'):return prim('s',n,p,(s,s,s) if type(s) in (int,float) else s,name)
def rod(a,c,r,n=24,w=0,name='Tube'):
 d=V(c)-V(a);o=prim('c',n,(V(a)+V(c))/2,(r,r,d.length/2),name)
 o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
 return roundedge(o,w)
def axle(x,z,y,t,r,n=32,w=.09,name='Axle'):return rod((x,y-t/2,z),(x,y+t/2,z),r,n,w,name)
def path(ps,r,name='Pipe',res=8,bev=3,cyc=False,rad=None,poly=False):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=res;d.bevel_depth=r;d.bevel_resolution=bev;d.use_fill_caps=True
 s=d.splines.new('POLY' if poly else 'BEZIER')
 pts=s.points if poly else s.bezier_points
 pts.add(len(ps)-1);s.use_cyclic_u=cyc
 for i,(p,q) in enumerate(zip(pts,ps)):
  if poly:p.co=(*q,1)
  else:p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
  if rad:p.radius=rad[i]
 return obj(name,d)
def ring(x,z,y,R,r,name='Ring',scale=1,res=40,bv=4):
 b.ops.curve.primitive_bezier_circle_add(radius=R,location=(x,y,z),rotation=(pi/2,0,0))
 o=b.context.object;o.name=name;o.data.resolution_u=res;o.data.bevel_depth=r;o.data.bevel_resolution=bv;o.scale.z=scale
 return o
rear=-594;front=610;bx=-64;bz=278
def polar(x,r,a,y=0,z=350):return V((x+r*cos(radians(a)),y,z+r*sin(radians(a))))
for x in (rear,front):
 b.ops.curve.primitive_bezier_circle_add(radius=18,location=(x,0,350))
 tire=b.context.object;tire.name='Tire';tire.data.resolution_u=8
 b.ops.object.mode_set(mode='EDIT');b.ops.transform.translate(value=(332,0,0));b.ops.object.mode_set(mode='OBJECT')
 mod(tire,'SCREW',axis='Y',steps=192,render_steps=192)
 rim=path([(294,-9,0),(296,-13,0),(309,-14,0),(314,-13,0),(316,-10,0),(316,10,0),(314,13,0),(309,14,0),(296,13,0),(294,9,0)],0,'Rim',3,2,True)
 rim.location=(x,0,350)
 mod(rim,'SCREW',axis='Y',steps=192,render_steps=192)
 offset=13 if x==rear else 0
 for side in (-1,1):
  ring(x,350,side*13,313,1.65,'Bead',1,32,1)
  axle(x,350,side*34,6,31,48,.14,'Flange')
  axle(x,350,side*33,16,17)
  axle(x,350,side*48,16,12,6)
  axle(x,350,side*(68+offset),5,14)
  axle(x,350,side*(75+offset),10,11,6)
  axle(x,350,side*(81+offset),6,7.6,24,.17)
  ring(x,350,side*37,29,1.25,'Flange lip',1,16,2)
  ring(x,350,side*(69+offset),13,1.5,'Washer',1,12,2)
  axle(x,350,side*(84+offset),3,5,6,.12)
  axle(x,350,side*25,9,17,36,.14)
  axle(x,350,side*18,6,15,36,.14)
 axle(x,350,0,166+2*offset,6);axle(x,350,0,66,13)
 for i in range(32):
  side=(-1)**i;a=i*360/32+(8 if x==front else 2)
  p=polar(x,26,a+(-1)**(i//2)*43,side*37);q=polar(x,297,a);u=(p-q).normalized()
  rod(p,q,1.35,8);rod(q,q+u*14,2.5,8);ball(p,3,12)
 # curved guard
 low,high=(76,194) if x==front else (-19,178)
 guard=path([(353,-27,0),(358,-21,0),(363,-10,0),(364,0,0),(363,10,0),(358,21,0),(353,27,0)],0,'Mudguard',3)
 guard.location=(x,0,350);guard.rotation_euler.y=-radians(high)
 mod(guard,'SCREW',axis='Y',angle=radians(high-low),steps=96,render_steps=96)
 mod(guard,'SOLIDIFY',thickness=3,offset=0)
 roundedge(guard,1,2)
 for s in [-1,1]:
  path([polar(x,354,i,s*26) for i in [low+(high-low)*j/12 for j in range(13)]],2,'Rolled edge',8,2)
 for k in (low,high):
  path([polar(x,r,k,y) for r,y in [(353,-27),(358,-21),(363,-10),(364,0),(363,10),(358,21),(353,27)]],2,'Guard end',4,2)
 a=182 if x==front else 160
 path([(x,-58-offset,350),polar(x,350,a,-29),polar(x,359,a,-26),polar(x,366,a,0),polar(x,359,a,26),polar(x,350,a,29),(x,58+offset,350)],4,'Guard stay',6,2)
B=V((bx,0,bz));S=V((-286,0,762));H=V((425,0,787));seatbase=B-V((30,0,0));U=(S-seatbase).normalized();T=V((-.245,0,.9695)).normalized()
def seat(d):return S+U*d
def head(d):return H+T*d
rod(seatbase,seat(27),16.5,40);rod(S,H,15.5,40);rod(B+V((-8,0,5)),head(-46),17.5,40);rod(head(-95),head(45),21,40)
axle(bx,bz,0,94,29,48)
for s in (-1,1):
 A=V((rear,s*73,350))
 axle(rear,350,s*73,10,22)
 for X in (rear,front):
  plateend=box((X+(10 if X==rear else -5),s*(73 if X==rear else 60),359),(32,9,29),4,'Dropout')
  plateend.rotation_euler.y=(-.45 if X==rear else .45)
 path([A,(-552,s*72,403),(-456,s*48,517),(-323,s*30,709),(-287,s*10,762)],10,'Seat stay',10,4,rad=[.78,.84,.95,1,1])
 path([A,(-535,s*73,338),(-430,s*44,320),(-220,s*36,297),(bx,s*26,bz)],12,'Chain stay',10,4,rad=[.73,.82,.94,1,1])
 axle(front,350,s*60,12,19)
 path([(front,s*60,350),(552,s*55,451),(488,s*49,589),tuple(head(-130)+V((0,s*45,0)))],16,'Fork blade',12,5,rad=[.55,.78,.96,1.08])
 path([head(-133)+V((0,s*45,0)),head(-110)+V((0,s*36,0)),head(-106)],20,'Crown')
 rod(head(-136)+V((0,s*45,0)),head(-124)+V((0,s*45,0)),19,36,.14,'Blade collar')
for d,r,h in [(40,23,6),(47,25,9),(55,22,9),(64,20,9),(-82,22.5,6),(-90,25,10),(-99,22,8)]:
 rod(head(d-h/2),head(d+h/2),r,40,.13)
rod(seat(14),seat(135),14,32);rod(seat(16),seat(33),22,32,.13)
axle(-309,780,0,48,8);axle(-309,780,-25,6,6,6)
# handlebar
M=head(120)+V((50,0,62))
path([head(60),head(107),head(125)+V((5,0,5)),M],16,'Quill',10,5)
axle(M.x,M.z,0,39,24,40,.13)
bars=[]
for s in (-1,1):
 def bar(x,y,z):return M+V((x*1.06+max(0,y-235)*.105,(y+min(y/215,1)*130)*s,z*1.035-max(0,y-239)*.074))
 bars.append([M,bar(0,49,0),bar(-8,89,10),bar(-27,142,50),bar(-43,202,60),bar(-60,272,60),bar(-79,350,60)])
 rod(bar(-53,245,60),bar(-80,364,60),19,40,.16,'Grip')
 rod(bar(-49,227,60),bar(-54,247,60),20,32,.09)
 path([bar(-52,235,60),bar(-31,234,23),bar(-19,232,15)],12,'Lever perch')
 path([bar(-20,230,15),bar(-12,277,17),bar(-19,335,4),bar(-29,361,-14)],7,'Lever')
 ball(bar(-29,361,-14),8)
 for k in (-1,1):
  p=bar(-34,235+k*13,36)
  axle(p.x,p.z,p.y,5,7.5,24,.21)
  axle(p.x,p.z,p.y+3*k,4,4.7,6,.1)
 path([bar(-48,235,53),bar(-32,235,26),bar(-19,232,15)],13,'Lever housing',6,4)
 rod(bar(-78,353,60),bar(-80,356,60),19.35,36,.08,'End collar')
 axle(M.x-39,M.z+36,364*s,30,6)
path(bars[0][:0:-1]+bars[1],14,'Handlebar',10,5)
# saddle
C=seat(134)+V((-9,0,0))
axle(C.x,C.z,0,57,15)
ball(C+V((0,0,-6)),(31,23,14))
for s in (-1,1):
 path([C+V((x,s*y,z)) for x,y,z in [(-132,76,49),(-82,44,4),(-45,23,0),(29,23,1),(105,18,43)]],5,'Saddle rail')
# leather saddle over a rounded cage of cross sections
def saddle():
 sections=[(-166,22,8,68),(-159,62,22,67),(-142,101,36,63),(-98,114,45,53),(-54,105,45,51),(-17,81,39,54),(24,49,30,60),(86,39,26,65),(142,38,26,65),(163,26,20,60),(169,10,9,58)]
 x,y,h,z=sections[0]
 b.ops.mesh.primitive_circle_add(vertices=12,radius=1,fill_type='NGON',rotation=(0,pi/2,0),location=C+V((x,0,z)))
 o=b.context.object;o.name='Saddle'
 b.ops.object.transform_apply(location=False,rotation=True,scale=False)
 b.ops.object.mode_set(mode='EDIT')
 b.ops.transform.resize(value=(1,y,h))
 for X,Y,H,Z in sections[1:]:
  b.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value':(X-x,0,Z-z)})
  b.ops.transform.resize(value=(1,Y/y,H/h))
  x,y,h,z=X,Y,H,Z
 b.ops.mesh.select_all(action='SELECT');b.ops.mesh.normals_make_consistent()
 b.ops.object.mode_set(mode='OBJECT')
 mod(o,'SUBSURF',levels=2,render_levels=2)
 for f in o.data.polygons:f.use_smooth=True
saddle()
for s in [-1,1]:
 for x,y,z in [(-117,100,63),(-57,99,42),(126,35,59)]:
  ball(C+V((x,y*s,z)),(8.5,5.5,8.5))
 box(C+V((0,23*s,0)),(40,14,21),5,'Seat clamp')
 path([C+V((x,s*y,z)) for x,y,z in [(-150,62,47),(-110,77,26),(-67,71,22),(5,38,33),(100,24,43),(144,18,44)]],3,'Saddle edge')
# crankset and freewheel
def plate(name,outlines,depth,w):
 d=b.data.curves.new(name,'CURVE');d.dimensions='2D';d.fill_mode='BOTH';d.resolution_u=5;d.extrude=depth/2-w;d.bevel_depth=w;d.bevel_resolution=2
 for coords,straight in outlines:
  s=d.splines.new('BEZIER');s.bezier_points.add(len(coords)-1);s.use_cyclic_u=True
  for p,(x,y) in zip(s.bezier_points,coords):
   p.co=(x,y,0);p.handle_left_type=p.handle_right_type='VECTOR' if straight else 'AUTO'
 o=obj(name,d);o.rotation_euler.x=pi/2;return o
def spin(x,z,a):return (x*cos(a)-z*sin(a),x*sin(a)+z*cos(a))
gy=-54
L=hypot(bx-rear,bz-350)
# determine pitch for even link count
pitch=14.8
for _ in range(5):
 R=pitch*38/tau;r=pitch*16/tau
 alpha=asin((R-r)/L)
 line=L*cos(alpha)
 pitch=(2*line+pi*(R+r)+2*alpha*(R-r))/98
theta=atan2(bz-350,bx-rear)
top=theta+pi/2+alpha
bot=theta-pi/2-alpha
for x,z,N,rr in [(bx,bz,38,R),(rear,350,16,r)]:
 contours=[([spin(rr-4,0,i*tau/12) for i in range(12)],False)]
 if N==38:
  for i in range(5):
   contours.append(([spin(u,v,(i+.5)*tau/5+pi/2) for u,v in [(31,0),(46,-19),(65,-29),(76,-17),(77,15),(65,29),(46,19)]],False))
 disk=plate('Spider' if N==38 else 'Sprocket',contours,7,2.1);disk.location=(x,gy,z)
 for i in range(N):
  a=top+(i+.5+(line/pitch-round(line/pitch) if N==38 else 0))*tau/N
  o=plate('Tooth',[([(-8,-5),(-4,-4),(1,-2.4),(3,-1.6),(3,1.6),(1,2.4),(-4,4),(-8,5)],True)],4.8,.8)
  o.location=(x+rr*cos(a),gy,z+rr*sin(a));o.rotation_euler.y=-a
 if N==38:
  for i in range(5):
   a=pi/2+i*tau/5;xx=x+70*cos(a);zz=z+70*sin(a)
   axle(xx,zz,-58,4,7,32);axle(xx,zz,-61,3,4.6,6)
  ring(x,z,-57,83,2,'Chainring lip',1,28,2)
axle(bx,bz,0,151,13)
axle(rear,350,-44,12,23,32,.18,'Freewheel body')
ring(rear,350,-58,28,2,'Lock ring',1,16,2)
ring(bx,bz,-78,19.5,1.7,'Crank boss',1,18,2)
ring(bx,bz,-90,10.5,1.35,'Crank washer',1,14,2)
for s in (-1,1):
 x=bx-143*s;z=bz+146*s
 axle(bx,bz,s*68,19,23)
 axle(bx,bz,s*82,12,14,40,.24)
 axle(bx,bz,s*89,7,10,36,.2)
 ball((bx,s*92,bz),(8,2,8))
 path([(bx,s*70,bz),(bx-34*s,s*78,bz+34*s),(x,s*85,z)],16,'Crank',7,5,rad=[1.19,.97,.84])
 axle(x,z,s*91,14,11,28,.14)
 axle(x,z,s*86,18,15)
 axle(x,z,s*142,107,11)
 axle(x,z,s*197,6,9)
 axle(x,z,s*201,4,8,32,.2)
 # rounded platform with open windows
 for h in (-10,10):
  outer=[(-40,-44),(-47,-35),(-47,35),(-40,44),(40,44),(47,35),(47,-35),(40,-44)]
  inner=[(-32,-37),(-40,-30),(-40,30),(-32,37),(32,37),(40,30),(40,-30),(32,-37)]
  o=plate('Pedal cage',[(outer,True),(inner,True)],8,1.8)
  o.rotation_euler.x=0;o.location=(x,s*144,z+h)
 for i in (-1,1):
  box((x,s*144+41*i,z),(24,10,25),3,'Pedal bearing')
  for j in (-1,1):
   box((x+40*i,s*144+37*j,z),(14,15,27),4,'Pedal corner')
   for h in (-1,1):
    for dx,dy in [(40*i,35*j),(23*i,40*j),(44*i,12*j)]:
     rod((x+dx,s*144+dy,z+12*h),(x+dx,s*144+dy,z+16*h),3.6,8,.13,'Pedal pin')
# chain plates and rollers
def linkpoint(t):
 if t<line:return V((rear,gy,350))+V((cos(top),0,sin(top)))*r+V((sin(top),0,-cos(top)))*t
 t-=line
 if t<R*(pi+2*alpha):
  a=top-t/R;return V((bx+R*cos(a),gy,bz+R*sin(a)))
 t-=R*(pi+2*alpha)
 if t<line:return V((bx,gy,bz))+V((cos(bot),0,sin(bot)))*R+V((sin(bot),0,-cos(bot)))*t
 a=bot-(t-line)/r;return V((rear+r*cos(a),gy,350+r*sin(a)))
outline=[(-12.6,0),(-10,4.6),(-6,5),(0,3.6),(6,5),(10,4.6),(12.6,0),(10,-4.6),(6,-5),(0,-3.6),(-6,-5),(-10,-4.6)]
master=plate('Side plate',[(outline,False)],1.7,.35);master.data.resolution_u=3;master.data.bevel_resolution=1
for i in range(98):
 p=linkpoint(i*pitch);q=linkpoint((i+1)*pitch)
 axle(p.x,p.z,gy,11,3.9,12,0,'Roller');axle(p.x,p.z,gy,20,2.65,12,0,'Rivet')
 axle(p.x,p.z,gy-9,1.8,3.35,12,.18,'Rivet head')
 for s in (-1,1):
  o=master if i==0 and s<0 else obj('Side plate',master.data)
  o.location=(p+q)/2+V((0,s*(5.5+2.2*(i%2)),0));o.rotation_euler=(pi/2,-atan2(q.z-p.z,q.x-p.x),0)
# cable housings, frame bands
D=(H-S).normalized()
guides=[]
for t in [.17,.745]:
 p=S.lerp(H,t)
 rod(p-D*7,p+D*7,17.7,40,.12,'Cable clip')
 p+=V((0,-17,-4));guides.append(p)
 rod(p-D*8,p+D*8,5,20,.1)
def endcap(p,q):
 u=(q-p).normalized()
 rod(p-u,p+u*20,7.4,20,.14)
 rod(p+u*6,p+u*14,10,6,.08)
 rod(p+u*20,p+u*29,5.6,16,.12)
for side in [-1,1]:
 s=side
 start=bar(-19,227,15)
 endcap(start,bar(-19,180,15))
 rod(bar(-53,245,60),bar(-54,249,60),20,36,.06)
 rod(bar(-81,361,60),bar(-82,366,60),18,36,.15)
 if s==-1:
  housing=path([start,(440,-126,878),guides[1]],3.25,'Rear brake housing',24)
  a,bend,c=housing.data.splines[0].bezier_points
  for pt in (a,bend,c):pt.handle_left_type=pt.handle_right_type='FREE'
  a.handle_right=start+V((0,147,0))
  bend.handle_left=(471,-174,941)
  bend.handle_right=(409,-78,809)
  c.handle_left=guides[1]+D*82
  rod(guides[1],guides[0],3.2,16)
  path([guides[0],(-295,-17,761),(-381,-14,738),(-415,-10,705)],3.2,'Rear brake housing',12)
 else:
  path([start,bar(-19,198,12),bar(-4,110,-26),(479,48,859),(484,8,753),(491,0,727)],3.3,'Front brake housing',12)
# side pull brake arms
for x,a,tip in [(rear,64,V((-415,-10,705))),(front,103,V((491,0,727)))]:
 pivot=polar(x,371,a)
 u=V((cos(radians(a)),0,sin(radians(a))))
 v=V((-u.z,0,u.x))
 if x==rear:
  rod((-355,-44,651),(-355,44,651),9)
  rod(pivot,(-355,0,651),8)
 else:rod(pivot,head(-111),9)
 rod(pivot-v*14,pivot+v*14,10,24,.12)
 for s in (-1,1):
  def arm(r,y,off=0):return polar(x,r,a,s*y)+v*off
  mount=arm(307,36)
  path([mount,arm(331,39),arm(356,37),arm(369,27),pivot,arm(365,-18)],8.6,'Caliper arm',7,3,rad=[1.25,.82,.85,.99,1,.68])
  shoe=box(arm(305,21),(46,11,14),4,'Brake pad');shoe.rotation_euler.y=pi/2-radians(a)
  back=box(arm(305,28),(48,7,17),3,'Shoe holder');back.rotation_euler.y=pi/2-radians(a)
  for rad,yy in [(307,39),(360,35)]:
   p=arm(rad,yy)
   axle(p.x,p.z,s*yy,26,8,24)
   axle(p.x,p.z,s*(yy+12),5,9.5,24)
   axle(p.x,p.z,s*(yy+16),6,6.1,6)
  path([arm(347,36,5),arm(368,31,6),arm(377,13,6),tip-u*22],5.3,'Return arm')
 path([tip-u*31,tip-u*15,tip],6,'Adjuster')
 endcap(tip-u*10,tip+u*22)
 rod(tip-u*34,pivot,2)
# folded kickstand on left chain stay
rod((-205,-33,293),(-205,35,293),12)
box((-205,29,267),(45,32,47),6,'Stand bracket')
axle(-211,244,39,47,14)
rod((-211,50,244),(-550,65,273),9,24,.06,'Kickstand')
rod((-215,50,244.5),(-262,52,248),12,24,.08)
rod((-532,64,272),(-558,65,274),11,24,.21)
# hardware
for s in [-1,1]:
 axle(bx,bz,93*s,3,5.5,6)
 axle(M.x+4,M.z-14,21*s,8,6,6)
 axle(M.x+4,M.z-14,18*s,9,8)
 axle(C.x,C.z,32*s,7,7,6)
# short underseat compression springs
for s in (-1,1):
 p=C+V((-76,s*41,6))
 for j in range(3):
  path([p+V((u,v,j*5+h)) for u,v,h in [(11,0,0),(0,11,1.25),(-11,0,2.5),(0,-11,3.75),(11,0,5)]],2.3,'Spring',6,2)
 rod(p-V((0,0,3)),p+V((0,0,1)),13)
 rod(p+V((0,0,14)),p+V((0,0,23)),13)
# Save the complete editable model.
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=None
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
