import bpy,numpy as np
from math import *
A=lambda *p:np.array(p,float)
X,Y,Z=np.eye(3)
def unit(v):return v/np.linalg.norm(v)
def angles(n):return np.arange(n)*2*pi/n
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
V=[];F=[];flat=[]
def finish(name):
 m=bpy.data.meshes.new(name);m.from_pydata(V,[],F);m.update()
 m.polygons.foreach_set('use_smooth',np.logical_not(flat))
 sc.collection.objects.link(bpy.data.objects.new(name,m))
 V.clear();F.clear();flat.clear()
def face(ids,s=False):F.append(ids);flat.append(s)
def skin(loops,closed=False,caps=True):
 # Each loop follows the same winding. Connect successive rings by quads.
 n=len(loops[0]);k=len(V);l=len(loops)
 V.extend(np.array(loops).reshape(-1,3).tolist())
 for i in range(l-1+closed):
  a=k+i*n;b=k+(i+1)%l*n
  for j in range(n):
   h=(j+1)%n;face((a+j,a+h,b+h,b+j))
 if caps and not closed:
  face(tuple(range(k+n-1,k-1,-1)),True);face(tuple(range(k+n*(l-1),k+n*l)),True)
def basis(d):
 u=unit(np.cross(d,Z if abs(d[2])<.9 else Y));return u,np.cross(d,u)
def revolve(c,d,prof,n=24,closed=False):
 d=unit(d);u,v=basis(d);t=angles(n)[:,None];ring=np.cos(t)*u+np.sin(t)*v
 skin([c+d*a+ring*r for a,r in prof],closed)
def rod(a,b,r,n=20,e=0,R=None):
 d=b-a;l=np.linalg.norm(d);R=r if R==None else R
 e=min(e,l*.45,r*.9,R*.9)
 p=[(0,r),(l,R)] if not e else [(0,r-e),(.3*e,r-.3*e),(e,r),(l-e,R),(l-.3*e,R-.3*e),(l,R-e)]
 revolve(a,d,p,n)
def pin(c,d,l,r,n=20,e=1):rod(c-d*l/2,c+d*l/2,r,n,e)
def ball(c,r,n=16):
 revolve(c,Z,[(sin(t)*r,cos(t)*r) for t in np.linspace(-1.51,1.51,n//2+1)],n)
def spline(p,k=6):
 p=np.array(p);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
 return np.array([b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d))) for a,b,c,d in zip(q,q[1:],q[2:],q[3:]) for t in np.arange(k)/k]+[p[-1]])
def tube(p,r,n=14,k=5,ref=None):
 # Transport a transverse axis to avoid a twist through vertical tangents.
 p=spline(p,k);t=angles(n)[:,None];loops=[]
 for i,a in enumerate(p):
  d=unit(p[min(i+1,len(p)-1)]-p[max(i-1,0)])
  if ref is None:ref=basis(d)[0]
  ref=unit(ref-d*(ref@d));v=np.cross(d,ref)
  radius=r if np.isscalar(r) else np.interp(i/k,np.arange(len(r)),r)
  loops.append(a+radius*(np.cos(t)*ref+np.sin(t)*v))
 skin(loops)
def hoop(c,d,r,w,n=32,m=8):
 revolve(c,d,[(w*sin(t),r+w*cos(t)) for t in angles(m)],n,True)
def radial(t):return X*cos(t)+Z*sin(t)
W=1142
rear=350*Z;front=rear+W*X
B=A(523,0,285);S=A(297,0,770);H=A(979,0,797)
sd=unit(S-B);hd=unit(A(-.235,0,1));L=H-82*hd
for c in [rear,front]:
 revolve(c,Y,[(24*sin(t),325+25*cos(t)) for t in angles(28)],144,True)
 for s in [-1,1]:hoop(c+s*4*Y,Y,349.2,.8,144,6)
 revolve(c,Y,[(-16,305),(-16,300),(-15,292),(-13,289),(-10,287),(10,287),(13,289),(15,292),(16,300),(16,305)][::-1],144,True)
 for s in [-1,1]:
  hoop(c+s*16*Y,Y,305,1.2,144,8)
  hoop(c+s*14.65*Y,Y,292.5,.94,144,8)
  hoop(c+s*20*Y,Y,339,.7,144,8)
 finish('Tyre and rim')
 pin(c,Y,169 if c is rear else 144,6)
 pin(c,Y,78,15,32,2)
 for s in [-1,1]:
  D=s*Y
  pin(c+D*32,Y,5,32,40)
  pin(c+D*38,Y,16,19,28,2)
  hoop(c+D*34,Y,31,1.5,40)
  pin(c+D*49,Y,10,13,12,1)
  pin(c+D*54,Y,5,17,24,1)
  for i in range(16):
   t=(i*2+(s==1)+(.49 if c is rear else .03))*pi/16
   a=c+D*34+27*radial(t+(-1)**i*.88);b=c+radial(t)*288+D*3
   rod(a,b,1.25,8);ball(a,2.5,8)
   rod(b-12*unit(b-a),b,2.5,10,.6)
  offset=13 if c is rear else 0
  pin(c+D*(62+offset),Y,5,15)
  pin(c+D*(69+offset),Y,10,12,6)
  pin(c+D*(76+offset),Y,6,8)
  hoop(c+D*(74+offset),Y,9,.9,20)
 finish('Hub and laced spokes')
 # mudguard
 lo,hi=(radians(-13),radians(176)) if c is rear else (radians(75),radians(194))
 profile=[(a,368-10*(abs(a)/33)**2) for a in range(-33,34,3)]
 profile+= [(34,355),(32,354)]+[(a,363-10*(abs(a)/33)**2) for a in range(30,-31,-3)]+[(-32,354),(-34,355)]
 # Round the leading and trailing corners in the developed guard surface.
 def guard(a,r,t):
  corner=max(0,abs(a)-20)
  inset=(14-sqrt(max(0,196-corner**2)))/365
  t+=inset*(max(0,1-(t-lo)/.14)**2-max(0,1-(hi-t)/.14)**2)
  return c+a*.91*Y+(r-7*max(0,-cos(t))**4)*radial(t)
 ts=np.linspace(lo,hi,116)
 skin([[guard(a,r,t) for a,r in profile] for t in ts])
 for s in [-1,1]:
  tube([guard(32*s,355,t) for t in ts],1.8,9,1)
 t=radians(158 if c is rear else 181)
 for s in [-1,1]:
  a=c+(68 if c is rear else 55)*s*Y;b=c+32*s*Y+radial(t)*355
  rod(a,b,4.2,12);ball(b,5,12)
  rod(a,a+unit(b-a)*29,6,16,1)
  pin(b,Y,9,6,16)
  pin(b+s*5*Y,Y,4,4,6)
  if s==1:
   tube([b,b-7*Y+radial(t)*5,b-32*Y+radial(t)*8,b-57*Y+radial(t)*5,b-64*Y],4,14,4)
 finish('Mudguard and stays')
rod(B,S+24*sd,18,32)
rod(S,H,16,32)
rod(B,H-48*hd,18.5,32)
rod(L,H+47*hd,23,32)
pin(B,Y,82,26,32,2)
for a,r,w in [(-84,27,10),(-92,24,6),(49,27,10),(58,23,6),(68,21,9)]:
 pin(H+a*hd,hd,w,r,32,2)
for s in [-1,1]:
 D=s*Y
 a=rear+D*68
 tube([a,a+X*125-Z*16-D*7,B-X*156+D*47+19*Z,B+D*24], [11,12,13,13],20)
 tube([a,a+X*88+Z*134-D*12,a+X*207+Z*306-D*24,S+D*10-Z*10],[10,11,11,12],20)
 pin(a,Y,9,21,28,2)
 a=front+D*55
 tube([a,a-X*36+Z*59-D*6,a-X*81+Z*169-D*9,L-67*hd+D*48,L-28*hd+D*44,L-13*hd+D*24,L-13*hd],[10,13,15.8,17,17,17,17],24)
 pin(a,Y,9,18,24,2)
pin(L-hd*14,hd,21,20,32,2)
finish('Frame and fork')
rod(S+sd*20,S+sd*125,14,28)
pin(S+sd*25,sd,17,22,32,2)
pin(S+sd*25-X*19,Y,38,8,20)
pin(S+sd*25-X*19,Y,44,5,6)
C=S+sd*125+X*8+3*Z
pin(C,sd,25,27,28,5)
pin(C+Z*10,Y,64,13)
for s in [-1,1]:
 D=s*Y
 tube([C-X*128+D*70+Z*62,C-X*89+D*43+Z*13,C+D*25+Z*10,C+46*X+D*23+Z*17,C+110*X+D*17+Z*55],5,14)
 pin(C+D*32+Z*10,Y,9,10,6)
# saddle loft
profile=[(-176,6,71,8),(-169,65,76,22),(-143,98,75,32),(-103,107,70,36),(-65,96,65,39),(-15,66,61,38),(39,45,66,31),(105,38,74,27),(144,32,75,22),(160,16,74,14),(164,4,73,4)]
def powr(a):return copysign(abs(a)**.77,a)
skin([[C+A(x*.91,w*powr(cos(t)),z+h*powr(sin(t))) for t in angles(48)] for x,w,z,h in spline(profile,5)])
for s in [-1,1]:
 for x,w,z in [(-128,103,73),(-70,98,53),(135,34,74)]:
  pin(C+A(x*.91,s*(w-2),z),Y,12,8,24,3)
for s in [-1,1]:
 o=C-60*X+s*38*Y+12*Z
 tube([o+A(9*cos(t),9*sin(t),1.27*t) for t in np.linspace(0,6*pi,72)],2.1,10,1)
 pin(o+Z*24,Z,5,14)
 pin(o,Z,4,13)
 pin(C+Z*10+s*38*Y,Y,7,6,16,1)
finish('Saddle')
T=H+hd*132+X*54+Z*46
tube([H+hd*67,H+hd*110,H+hd*132+X*8,T],16,28)
pin(T,Y,31,25,32,3)
pin(T-Z*19,X,43,7)
pin(T-Z*19+X*23,X,5,5,6)
pin(T+22*Z,Z,7,7,6)
for s in [-1,1]:
 D=s*Y
 a=T+D*332-X*68+Z*67
 g=unit(D-.021*X-.078*Z)
 tube([T,T+D*93,T+D*143-X*4+Z*10,T+D*235-X*32+Z*56,T+D*282-X*53+Z*66,a,a+g*222],15,24)
 pin(a+g*139,g,164,20,32,4)
 pin(a+g*52,g,12,20,28)
 pin(a+g*28,g,22,19,28)
 b=a+g*25+X*40-Z*53
 tube([a+g*28,a+g*28+X*12-Z*33,b],[15,13,12],18)
 pin(a+g*28+X*12-Z*19,D,34,7,16)
 tube([b,b+62*g+X*6+Z*4,b+130*g+X*11-Z*2,b+168*g+X*6-Z*12,b+172*g+X*5-Z*19],[10,9,7,6,7],16)
 ball(b+172*g+X*5-Z*19,7)
 rod(b,b-g*34,8,16,1)
 pin(b-g*36,g,10,6,18)
 pin(b-g*31,g,4,9,6)
 pin(a+g*28+X*12-Z*19,D,37,4.8,6)
 pin(a+g*28+X*12-Z*19,X,32,7,18)
 pin(a+g*28+X*29-Z*19,X,6,5,6)
 hoop(a+g*214,g,19.8,.9,36)
 hoop(a+g*60,g,19.8,.9,36)
 pin(a+g*221,g,4,18,32,1.7)
 if s==-1:backwire=b-g*34
 else:frontwire=b-g*34
finish('Handlebars')
# Drive: tooth valleys phased to match the first rollers at the upper tangent
chainY=-51*Y
J=B+chainY;K=rear+chainY
t0=atan2(*(B-rear)[[2,0]])
length=np.linalg.norm(B-rear)
def dimensions(p):
 R=p*40/(2*pi);r=p*16/(2*pi)
 alpha=acos((r-R)/length)
 return R,r,alpha,2*length*sin(alpha)+2*alpha*R+2*(pi-alpha)*r
# Solve the two tangent lengths and two wrap angles for 96 links.
pitch=15.5
for i in range(12):pitch=dimensions(pitch)[3]/96
R,r,alpha,total=dimensions(pitch)
upper=t0+alpha;lower=t0-alpha
run=length*sin(alpha)
def linkpoint(s):
 if s<2*alpha*R:return J+R*radial(upper-s/R)
 s-=2*alpha*R
 if s<run:return J+R*radial(lower)-s*radial(lower+pi/2)
 s-=run
 if s<2*r*(pi-alpha):return K+r*radial(lower-s/r)
 return K+r*radial(upper)+(s-2*r*(pi-alpha))*radial(upper-pi/2)
def gear(c,n,rad,phase,hole):
 outline=np.array([radial(phase+(i+a)*2*pi/n) for i in range(n) for a in [0,.16,.28,.4,.6,.72,.84]])
 tip=np.tile([-4,-3,0,4,4,0,-3],n)[:,None]+rad
 skin([c+outline*q-d*Y for d,q in [(-2.7,hole),(-2.7,tip-1),(-2,tip),(2,tip),(2.7,tip-1),(2.7,hole)]],True)
gear(J,40,R,upper,R-11)
gear(K,16,r,upper-run/r,16)
pin(K,Y,14,22,28)
# sculpted five arm spider
pin(J,Y,13,26,40,3)
revolve(J,Y,[(-6,R-18),(-6,R-10),(-5,R-8),(4,R-8),(6,R-11),(6,R-18),(4,R-20),(-4,R-20)],80,True)
for i in range(5):
 u=radial(pi*.5+i*2*pi/5);v=np.cross(u,Y)
 skin([[J+u*x+v*w*powr(sin(t))+Y*h*powr(cos(t)) for t in angles(20)] for x,w,h in spline([(12,23,6),(25,18,6),(40,12,6),(55,11,6),(65,13,6),(73,19,5.9),(76,26,5.5),(81,27,4.5)],3)])
 c=J+u*73
 pin(c,Y,16,8,18);pin(c-9*Y,Y,4,6,18);pin(c-11*Y,Y,1,3,6,.2);hoop(c-9*Y,Y,6,1,20)
finish('Sprockets')
for i in range(96):
 a=linkpoint(i*pitch);b=linkpoint((i+1)*pitch)
 u=unit(b-a);v=np.cross(Y,u)
 pin(a,Y,9,4.15,12,.4)
 pin(a,Y,18,2.7,16,.5)
 for t in [-1,1]:pin(a+t*Y*9,Y,1.5,1.8,10,.3)
 for s in [-1,1]:
  c=(a+b)/2+s*(5.1+2*(i%2))*Y
  q=np.linalg.norm(b-a)/2
  pts=[(0,-4)]+[(q+6*cos(t),6*sin(t)) for t in np.linspace(-1.83,1.83,9)]+[(0,4)]+[(-q-6*cos(t),-6*sin(t)) for t in np.linspace(-1.83,1.83,9)]
  skin([[c+Y*z+(u*x+v*y)*scale for x,y in pts] for z,scale in [(-1,.94),(-.6,1),(.6,1),(1,.94)]])
finish('Chain plates rollers and rivets')
def rect(c,u,v,w,h,d,e):
 path=[(i*(w/2-e)+e*cos(t),j*(h/2-e)+e*sin(t)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(k*pi/2,(k+1)*pi/2,5)]
 skin([[c+u*x*f+v*y*f+np.cross(u,v)*z for x,y in path] for z,f in [(-d/2,.96),(-d/2+1,1),(d/2-1,1),(d/2,.96)]])
def pedal(c):
 # Rounded top and bottom cages with open reflector slots
 pin(c,Y,103,10,28,2)
 for s in [-1,1]:
  o=c+9*s*Z
  loops=[]
  for r,z in [(5,-3.5),(15,-3.5),(16.5,-2),(16.5,2),(15,3.5),(5,3.5),(4,2),(4,-2)]:
   loops.append([o+A(i*32+r*cos(t),j*32+r*sin(t),z) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(k*pi/2,(k+1)*pi/2,9)])
  skin(loops,True)
  rect(c+41*s*Y,X,Y,22,13,20,5)
  pin(c+50*s*Y,Y,6,9,24,1.5)
  for x in [-1,1]:
   rect(c+x*39*X+s*39*Y,X,Y,16,16,20,7.8)
   for z in [-1,1]:
    a=c+x*37*X+s*37*Y+z*12.6*Z
    pin(a,Z,3,4.2,16,.5);pin(a+1.6*z*Z,Z,2,3,6,.2)
  for z in [-1,1]:
   for y in [-14,14]:
    pin(c+s*43*X+y*Y+z*13*Z,Z,3,3,10,.5)
pin(B,Y,147,15,24)
for s in [-1,1]:
 D=-s*Y
 p=B+D*70;q=p+s*A(96,0,-146)
 pin(p,Y,26,22,32,4);pin(p+D*14,Y,6,12,24,2);pin(p+D*18,Y,4,9,20,2)
 u=unit(q-p);v=np.cross(u,Y)
 skin([[p+u*x+v*w*powr(sin(t))+Y*h*powr(cos(t)) for t in angles(24)] for x,w,h in spline([(0,21,12),(28,17,11),(111,15,11),(165,15,11),(174,14,10)],5)])
 hoop(p+D*16,Y,11,1,28)
 pin(q,Y,30,16,24,3)
 pin(q+D*33,Y,100,8)
 pedal(q+D*62)
finish('Cranks and pedals')
def caliper(c,theta):
 u=radial(radians(theta));v=np.cross(Y,u)
 hub=c+375*u
 for s in [-1,1]:
  D=s*Y
  a=c+296*u
  rect(a+23*D,v,u,47,13,13,4)
  rect(a+32*D,v,u,49,16,7,5)
  pin(a+44*D,Y,25,7)
  pin(a+55*D,Y,10,10)
  pin(a+61*D,Y,6,7,6)
  hoop(a+57*D,Y,8,1.25,18)
  pin(a+65*D,Y,4,4,16)
  pin(hub-u*14+D*36-v*5,v,20,4,16)
  tube([a+D*47,a+u*15+D*47,a+u*44+D*41-v*7,hub-u*14+D*36-v*5,hub+D*19,hub-D*6],[12,9,7,9,10,9],18)
 pin(hub,v,30,12)
 pin(hub-v*15,v,6,8,20)
 pin(hub-v*19,v,6,5,6)
 pin(hub+v*16,v,6,7,6)
 j=hub-26*Y
 rod(j,j+32*u,6)
 pin(j+25*u,u,10,10,12)
 pin(j+36*u,u,10,7)
 return j+40*u
ra=caliper(rear,62.5)
fa=caliper(front,102)
rod(rear+375*radial(radians(62.5)),A(218,0,666),9)
pin(A(218,0,666),Y,90,10)
rod(front+375*radial(radians(102)),L-13*hd,10)
a=S+(H-S)*.17-18*Y-6*Z
b=S+(H-S)*.74-18*Y-6*Z
for c in [a,b]:
 pin(c+18*Y+6*Z,unit(H-S),15,18.5,28)
 pin(c,unit(H-S),17,5)
def bez(p,q,r,s,n=32):
 return [(1-t)**3*p+3*t*(1-t)**2*q+3*t*t*(1-t)*r+t**3*s for t in np.linspace(0,1,n)]
tube(bez(ra,ra+X*34+Z*56,S-X*7-Y*18-Z*9,a)+[b],3.4,14,1)
tube(bez(backwire,backwire+Y*203+X*35,b+X*186-Y*14,b),3.4,14,1)
tube(bez(frontwire,frontwire-Y*91+X*21,fa+Y*78-X*53+Z*133,fa),3.4,14,1)
finish('Rim brakes and cables')
# folded kickstand
a=B-129*X+Y*55-45*Z
d=unit(A(-1,.055,.073))
pin(a,Y,48,16,26,2)
pin(a+27*Y,Y,12,10,6)
rod(a,a+128*d,14,22,2,10)
rod(a+105*d,a+325*d,8,20)
pin(a+324*d,d,26,11,20,3)
rod(a,B-129*X+Y*46+17*Z,14)
pin(B-129*X+Y*46+15*Z,X,30,16,24,2)
pin(a+20*Y,Y,12,13,16,2)
finish('Stand')
assert not V and not F
assert all(obj.type=='MESH' and not obj.data.materials for obj in sc.objects)
assert sum(len(f.vertices)-2 for obj in sc.objects for f in obj.data.polygons)<=500000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')

