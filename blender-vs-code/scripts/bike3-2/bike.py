import bpy, numpy as np
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
A=np.array
X,Y,Z=np.eye(3)
def unit(a):return a/np.linalg.norm(a)
V=[];F=[];flat=[]
def finish(name):
 m=bpy.data.meshes.new(name);m.from_pydata(V,[],F);m.update()
 m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
 for i in flat:m.polygons[i].use_smooth=False
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
 V.clear();F.clear();flat.clear()
def grid(rows,loop=False,cap=True,rev=False):
 p=len(V);h,n=len(rows),len(rows[0])
 V.extend(A(rows).reshape(-1,3).tolist())
 for j in range(h-1+loop):
  a=p+j*n;b=p+(j+1)%h*n
  for i in range(n):
   k=(i+1)%n;f=(a+i,a+k,b+k,b+i)
   F.append(f[::-1] if rev else f)
 if cap and not loop:
  flat.extend([len(F),len(F)+1]);F.extend([tuple(range(p,p+n))[::-1],tuple(range(p+(h-1)*n,p+h*n))])
def basis(d):
 u=unit(np.cross(d,Z if abs(d[2])<.9 else X));return u,np.cross(d,u)
def circle(n):
 t=np.arange(n)*2*pi/n
 return np.cos(t)[:,None],np.sin(t)[:,None]
def lat(c,d,profile,n=24,loop=False):
 d=unit(A(d));u,v=basis(d);a,b=circle(n);r=a*u+b*v
 grid([A(c)+d*l+s*r for l,s in profile],loop)
def rod(a,b,r,n=20,e=0):
 a=A(a);d=A(b)-a;l=np.linalg.norm(d)
 lat(a,d,[(0,r-e),(.3*e,r-.3*e),(e,r),(l-e,r),(l-.3*e,r-.3*e),(l,r-e)] if e else [(0,r),(l,r)],n)
def cyl(c,d,l,r,n=24,e=0):
 rod(A(c)-d*l/2,A(c)+d*l/2,r,n,e)
def ball(c,r,n=16,s=8):
 lat(c,Z,[(r*sin(t),r*cos(t)) for t in np.linspace(-1.55,1.55,s+1)],n)
def spline(p,N=6):
 p=A(p);q=np.vstack((2*p[0]-p[1],p,2*p[-1]-p[-2]))
 return A([b+t*.5*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))) for a,b,c,d in zip(q,q[1:],q[2:],q[3:]) for t in np.arange(N)/N]+[p[-1]])
def tube(p,r,n=16,N=0,u=None):
 p=A(p,dtype=float)
 if N:p=spline(p,N)
 a,b=circle(n);rows=[]
 for i,d in enumerate(np.gradient(p,axis=0)):
  d=unit(d)
  if u is None:u=basis(d)[0]
  u=unit(u-d*(d@u));v=np.cross(d,u)
  R=r if np.isscalar(r) else np.interp(i*(len(r)-1)/(len(p)-1),np.arange(len(r)),r)
  rows.append(p[i]+R*(a*u+b*v))
 grid(rows)
def P(x,z,y=0):return A([x,y,z],float)
R=P(-533,350);H=P(659,350);B=P(4,282);S=P(-216,766);T=P(487,791)
D=unit(S-B);L=unit(P(-.24,1))
for C in [R,H]:
 rear=C is R
 def wheel(profile,n=192):
  # contour in axial, radial coordinates
  lat(C,Y,profile,n,True)
 wheel([(23*sin(t),327+23*cos(t)) for t in np.arange(32)*pi/16])
 for s in [-1,1]:
  wheel([(s*22.6+1.05*sin(t),329+1.05*cos(t)) for t in np.arange(8)*pi/4])
 wheel([(-13,313),(-14,312),(-14,299),(-12,296),(-7,294),(7,294),(12,296),(14,299),(14,312),(13,313)][::-1])
 lat(C,Y,[(-48,12),(-39,14),(-34,19),(-30,19),(-24,14),(-18,12),(18,12),(24,14),(30,19),(34,19),(39,14),(48,12)],40)
 cyl(C,Y,175 if rear else 143,5)
 for s in [-1,1]:
  cyl(C+s*32*Y,Y,5,28,48,1)
  for y,l,r,n in [(46,7,15,24),(58,4,14,24),(64,9,11,6),(70,4,6,20)]:
   cyl(C+s*(y+(16 if rear and y>50 else 0))*Y,Y,l,r,n,1)
 finish('Rear wheel' if rear else 'Front wheel')
 for i in range(32):
  s=(-1)**i;t=2*pi*i/32+(-.035 if rear else .012)
  k=(-1)**(i//2)
  w=P(cos(t),sin(t));h=t+k*.73
  a=C+P(23*cos(h),23*sin(h),s*(32+3*k));b=C+296*w
  rod(a,b,1.26,8);rod(b,b-10*unit(b-a),2.25,10)
  cyl(a,Y,8,1.95,10);ball(a+s*k*3*Y,2.4,8,4)
 finish('Cross lacing')
 start,end=(-15,179) if rear else (74,194)
 rows=[]
 for t in np.linspace(radians(start),radians(end),120):
  w=P(cos(t),sin(t))
  rows.append([C+(334+r*cos(q))*w+r*sin(q)*Y for r,sign in [(32,1),(28.8,-1)] for q in np.linspace(-1.12*sign,1.12*sign,21)])
 grid(rows)
 for s in [-1,1]:
  def edge(t):return C+348*P(cos(t),sin(t),s*27/348)
  tube([edge(t) for t in np.linspace(radians(start),radians(end),100)],2.25,10)
  for tt in [radians(start),radians(end)]:ball(edge(tt),2.3,12,6)
  t=radians(155 if rear else 182)
  cyl(edge(t),Y,13,5,16,1)
  tube([C+s*(69 if rear else 54)*Y, C+s*53*Y+300*P(cos(t),sin(t)),edge(t)+5*s*Y,edge(t)],3.6,12,5)
 tube([C+367*P(cos(t),sin(t),y/367) for y in [-9,9]],3.7)
 tube([C+(335+32*cos(q))*P(cos(t),sin(t),0)+32*sin(q)*Y for q in np.linspace(-1.45,1.45,28)],4,12)
 finish('Mudguard and stays')
rod(B,S+32*D,17,36);rod(S,T,16,36);rod(B,T-47*L,18,36)
rod(T-90*L,T+48*L,22,40)
for l,r,h in [(49,26,13),(60,21,11),(67,20,7),(-87,26,14),(-97,22,7),(-110,21,24)]:
 cyl(T+l*L,L,h,r,40,2)
cyl(B,Y,86,26,48,2)
for s in [-1,1]:
 a=R+68*s*Y
 cyl(a,Y,9,21,32,2)
 tube([a,a+P(66,-20,-25*s),P(-235,304,s*34),B+30*s*Y],12,20,6)
 tube([a,a+P(60,78,-21*s),P(-264,702,24*s),S],10,20,6)
 a=H+52*s*Y
 cyl(a,Y,9,16,32,2)
 tube([a,a+P(-52,89,-4*s),P(547,569,40*s),P(520,668,34*s),P(515,694,23*s),T-102*L],[10,12,14,16,17,18],24,8)
rod(P(515,694,-36),P(515,694,36),17,28,3)
rod(S+19*D,S+127*D,14,30)
cyl(S+24*D,D,18,22,36,2)
cyl(S+24*D-18*X,Y,34,8,20,1)
cyl(S+24*D-18*X,Y,40,5,6)
finish('Frame and fork')
bpy.context.preferences.filepaths.save_version=0
def save():bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
# saddle
Q=S+113*D
cyl(Q,Y,74,14,32,3)
cyl(Q,Y,80,8,6,1)
cyl(Q,D,22,21,28,3)
for s in [-1,1]:
 tube([Q+P(-142,76,64*s),Q+P(-108,29,54*s),Q+P(-80,15,42*s),Q+P(12,15,30*s),Q+P(48,18,25*s),Q+P(107,64,16*s)],5,16,6)
 cyl(Q+P(0,11,s*31),Y,15,13,24,2)
 cyl(Q+P(0,11,s*31),Y,20,6,6)
profile=spline([(-178,2,86,2),(-173,41,87,15),(-149,83,85,23),(-117,101,73,31),(-78,96,65,37),(-28,71,64,35),(29,46,70,28),(103,34,79,24),(142,27,79,20),(157,2,77,2)],6)
rows=[]
for x,w,z,h in profile:
 def powr(t):return copysign(abs(t)**.81,t)
 rows.append([Q+P(x,z+h*powr(sin(t)),w*powr(cos(t))) for t in np.arange(48)*pi/24])
grid(rows)
for s in [-1,1]:
 tube([Q+P(x,z-h*.77,s*w*.69) for x,w,z,h in profile[3:-2]],2,10)
 for x,y,z in [(-145,83,86),(-71,95,67),(122,32,70)]:
  cyl(Q+P(x,z,s*y),Y,9,8,24,2)
 for x,y in [(-83,46)]:
  base=Q+P(x,16,s*y)
  tube([base+P(12*cos(t),t*.99,12*sin(t)) for t in np.linspace(0,9*pi,114)],2.35,10)
  for h in [1,27]:cyl(base+h*Z,Z,4,15,28,1)
  rod(base+25*Z,base+43*Z,7)
finish('Saddle and suspension rails')
M=P(508,970)
tube([T+54*L,T+124*L,P(458,930),M],16,32,8)
cyl(M,Y,31,25,36,4)
cyl(M-17*Z,Y,36,7,20,1)
cyl(M-17*Z,Y,40,4.5,6)
for s in [-1,1]:
 def bar(x,y,z):return P(x,z,s*y)
 a=bar(477+50*s,225,1029-5*s);d=unit(bar(-.24+.20*s,1,-.08-.075*s))
 tube([M,bar(508,67,970),bar(502+12*s,104,979),bar(484+39*s,164,1016-2*s),a,a+d*156],14,28,8)
 lat(a,d,[(23,17),(25,19),(38,19),(40,18),(42,19),(148,19),(151,18),(153,19),(156,18),(159,15),(161,9),(162,2)],36)
 cyl(a+9*d,d,23,20,32,2)
 pivot=a+P(12,-20,9*s)
 anchor=a+P(32,-48,4*s)
 tube([a+9*d,pivot,anchor],[14,12,11],20,5)
 cyl(pivot,Y,30,6,20,1)
 cyl(pivot,Y,34,4,6)
 cyl(anchor,Y,34,9,24,2)
 cyl(anchor-18*s*Y,Y,15,6,20,1)
 tip=a+P(19+9*s,-82-11*s,154*s)
 tube([anchor,anchor+P(-2,0,s*37),a+P(24+6*s,-58-6*s,104*s),tip],[8,7,6,5],16,6)
 ball(tip,7)
 if s<0:near=anchor+20*Y
 else:far=anchor-20*Y
finish('Steering and brake levers')
# Drive
def polar(t):return P(cos(t),sin(t))
def outline(c,u,v,path,h,e=0):
 # ccw
 d=np.cross(u,v);p=A(path)
 normals=[]
 for i,a in enumerate(p):
  j=unit(a-p[i-1]);k=unit(p[(i+1)%len(p)]-a)
  normals.append(A([-(j+k)[1],(j+k)[0]])/max(.05,1+j@k))
 rows=[]
 for z,b in ([(-h/2,e),(-h/2+e,0),(h/2-e,0),(h/2,e)] if e else [(-h/2,0),(h/2,0)]):
  rows.append([c+x*u+y*v+z*d for x,y in p+b*A(normals)])
 grid(rows)
def box(c,u,v,l,w,h,r=2,e=0):
 path=[]
 for i in range(4):
  for t in np.linspace(i*pi/2,(i+1)*pi/2,5):
   path.append(((l/2-r)*(1 if i in [0,3] else -1)+r*cos(t),(w/2-r)*(1 if i<2 else -1)+r*sin(t)))
 outline(c,u,v,path,h,e)
def ring(c,r,R,w,n=96):
 lat(c,Y,[(-w/2,r+1),(-w/2+1,r),(w/2-1,r),(w/2,r+1),(w/2,R-1),(w/2-1,R),(-w/2+1,R),(-w/2,R-1)][::-1],n,True)
G=B-55*Y;J=R-55*Y
cyl(B,Y,150,13,36)
for c,r,n in [(G,94,38),(J,39.58,16)]:
 rows=[]
 for i in range(n):
  for f,b in [(0,-4),(.19,-3),(.37,4),(.48,5),(.59,4),(.78,-3)]:
   d=polar((i+f+(.32 if n==38 else -.07))*2*pi/n)
   rows.append([c+y*Y+d*(r+a) for y,a in [(-2,-9),(-2,b-3),(-1,b),(1,b),(2,b-3),(2,-9)]])
 grid(rows,True)
 ring(c,79 if n==38 else 19,r-6,7)
cyl(G,Y,14,27,48,2)
cyl(J,Y,13,23,40,2)
for i in range(5):
 t=pi/2+2*pi*i/5
 d=polar(t);v=polar(t+pi/2)
 path=[(12,-20),(24,-15),(33,-11),(48,-9),(60,-10),(70,-15),(77,-23),(82,-23)]
 outline(G,d,v,path+[(x,-y) for x,y in path[::-1]],9,1.5)
 a=G+72*d
 cyl(a,Y,13,7.5,24,1);cyl(a,Y,16,4.6,16,1);cyl(a,Y,17,2.4,6)
finish('Chainwheel spider and sprockets')
# constant pitch sample along external tangents
l=np.linalg.norm(G-J);ang=atan2(-68,537);alpha=acos((39.58-94)/l)
a=ang+alpha;b=ang-alpha
j=J+39.58*polar(a);g=G+94*polar(a)
line=np.linalg.norm(g-j);arc=188*alpha;total=2*line+arc+39.58*(2*pi-2*alpha)
def linkpos(q):
 if q<line:return j+(g-j)*q/line
 q-=line
 if q<arc:return G+94*polar(a-q/94)
 q-=arc
 if q<line:return G+94*polar(b)+(J+39.58*polar(b)-G-94*polar(b))*q/line
 return J+39.58*polar(b-(q-line)/39.58)
count=2*round(total/31.1)
for i in range(count):
 p,q=[linkpos(k*total/count) for k in [i,i+1]]
 d=unit(q-p);v=np.cross(d,Y);w=np.linalg.norm(q-p)/2
 cyl(p,Y,9,4,12);cyl(p,Y,16,2.7,12,.5)
 path=[(w+6*cos(t),6*sin(t)) for t in np.linspace(-2,2,11)]+[(0,4.3)]
 path+= [(-x,-y) for x,y in path]
 for s in [-1,1]:
  outline((p+q)/2+s*Y*(4.4+1.65*(i%2)),d,v,path,1.55,.35)
  cyl(p+7.8*s*Y,Y,1,1.5,8)
finish('Roller chain')
for s in [-1,1]:
 d=unit(P(-.80,1))*s;v=np.cross(d,Y)
 a=B+73*s*Y;b=a+182*d
 path=[(17*cos(t),17*sin(t)) for t in np.linspace(-pi/2,pi/2,17)]
 path=[(182+x,y) for x,y in path]+[(60,15),(30,17)]+[(21*cos(t),21*sin(t)) for t in np.linspace(pi/2,1.5*pi,17)]+[(30,-17),(60,-15)]
 outline(a,d,v,path,20,5)
 cyl(a,Y,22,12,28,2);cyl(a,Y,25,9,24,2)
 cyl(b+53*s*Y,Y,130,8,24,1)
 c=b+53*s*Y
 cyl(c,Y,95,11,24,1)
 for k in [-1,1]:
  for z in [-1,1]:
   box(c+10*z*Z+41*k*X,X,Y,14,92,7,5,1)
   box(c+10*z*Z+40*k*Y,X,Y,95,14,7,5,1)
   for x in [-34,0,34]:
    cyl(c+x*X+38*k*Y+13*z*Z,Z,4,4,12,.8)
  for m in [-1,1]:
   box(c+39*k*X+39*m*Y,X,Y,17,17,26,5,1)
  box(c+41*k*X,X,Y,10,10,21,3,1)
 finish('Platform pedal and crank')
for rear in [False,True]:
 C=R if rear else H
 t=radians(60 if rear else 101)
 d=polar(t);v=polar(t-pi/2)
 def br(h,y=0,x=0):return C+d*h+y*Y+x*v
 for s in [-1,1]:
  box(br(302,s*21),v,d,48,13,12,5,1)
  box(br(302,s*29),v,d,44,17,6,5,1)
  cyl(br(303,39*s),Y,23,6,16)
  cyl(br(303,47*s),Y,12,14,32,2)
  cyl(br(303,55*s),Y,6,8,24,1)
  cyl(br(303,59*s),Y,5,5,6,.6)
  tube([br(302,s*46),br(325,s*44,-4),br(356,s*41,-4),br(371,s*30),br(377,s*11),br(377,-s*12)],[11,8,9,10,10,9],20,6)
  cyl(br(359,s*43,-4),Y,18,6,20,1)
  cyl(br(359,s*51,-4),Y,5,4,6)
 cyl(br(377,0,-31 if not rear else 32),v,77,7,20,1)
 cyl(br(377),v,24,11,24,1)
 cyl(br(377,0,14),v,6,6,6)
 tube([br(357,-40),br(372,-35),br(391,-30)],7,16,5)
 cyl(br(398,-30),d,26,6,20,1)
 cyl(br(397,-30),d,10,10,8,1)
 cyl(br(407,-30),d,6,7,24,1)
 if rear:
  cyl(br(369,0,60),v,24,12,24,2)
  rod(br(369,-37,60),br(369,37,60),9)
  end=br(410,-30)
 else:
  endf=br(410,-30)
 finish('Rim brake')
U=unit(T-S)
for l in [126,518]:
 a=S+l*U
 cyl(a,U,15,18.5,32,1)
 cyl(a-18*Y-4*Z,U,17,5.5,16,1)
def bez(a,b,c,d):
 return [(1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for t in np.arange(32)/32]
f=S+518*U-19*Y-4*Z
g=S-19*Y-4*Z
tube(bez(near,near+P(48,0,90),P(550,816,-55),f)+[f,S+126*U-19*Y-4*Z]+bez(g,g-78*X,end+P(25,46),end)+[end],3.4,16)
tube(bez(far,far+P(4,-4,-103),endf+P(-28,135,15),endf)+[endf],3.4,16)
finish('Cable housings')
K=P(-136,264,26);W=P(-500,269,66)
box(K+27*Z,X,Y,49,88,16,6,2)
cyl(K+14*Z,Z,36,11,24,2)
cyl(K,Y,42,17,28,2);cyl(K,Y,49,9,6,1)
tube([K,K+P(-38,-23,14),W+P(90,-19),W],10,18,6)
rod(W,W+P(38,-5),13,24,3)
cyl(W+P(9,0),Y,29,13,24,3)
rod(K+P(-32,-21,13),K+P(-92,-22,22),13,24,2)
finish('Folded kickstand')
save()
