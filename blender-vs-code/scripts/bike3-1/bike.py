import bpy, numpy as np
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True)
units=bpy.context.scene.unit_settings
units.system='METRIC'
units.scale_length=.001
units.length_unit='MILLIMETERS' 
X,Y,Z=np.eye(3)
A=np.asarray
tau=2*pi
def unit(v):return v/np.linalg.norm(v)
def mesh(name,v,f,s=True):
 m=bpy.data.meshes.new(name)
 m.from_pydata(np.reshape(v,(-1,3)).tolist(),[],f)
 if s:m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 return m
def loft(name,r,loop=False,cap=True,reverse=False):
 k,n=len(r),len(r[0]); f=[]
 for j in range(k if loop else k-1):
  a=j*n;b=(j+1)%k*n
  for i in range(n):
   h=(i+1)%n;f.append((a+i,a+h,b+h,b+i))
 if not loop and cap:f.extend([tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))])
 if reverse:f=[q[::-1] for q in f]
 m=mesh(name,r,f)
 if not loop and cap:
  for i in [-1,-2]:m.polygons[i].use_smooth=False
 return m
def basis(d):
 u=unit(np.cross(d,Z if abs(d[2])<.9 else Y));return u,np.cross(d,u)
def circle(n):
 t=np.arange(n)*tau/n
 return np.cos(t)[:,None],np.sin(t)[:,None]
def turn(name,p,d,profile,n=32,loop=False):
 d=unit(A(d));u,v=basis(d);a,b=circle(n);q=a*u+b*v
 return loft(name,[A(p)+d*x+r*q for x,r in profile],loop)
def rod(p,q,r,e=0,n=20,r2=None,name='Tube'):
 p=A(p);d=A(q)-p;L=np.linalg.norm(d);t=r if r2==None else r2
 e=min(e,L*.47,r*.9,t*.9)
 pr=[(0,r),(L,t)] if not e else [(0,r-e),(.293*e,r-.293*e),(e,r),(L-e,t),(L-.293*e,t-.293*e),(L,t-e)]
 turn(name,p,d,pr,n)
def ball(p,r,n=16,scale=(1,1,1)):
 a,b=circle(n)
 loft('Dome',[A(p)+(cos(t)*(a*X+b*Y)+sin(t)*Z)*r*A(scale) for t in np.linspace(-1.54,1.54,n//2+1)])
def spline(points,m=5):
 p=A(points,float);v=np.gradient(p,axis=0)
 return np.array([a+(b-a)*t*t*(3-2*t)+t*(1-t)*((1-t)*c-t*d) for a,b,c,d in zip(p,p[1:],v,v[1:]) for t in np.arange(m)/m]+[p[-1]])
def pipe(points,r,n=16,m=5,u=None,name='Bent tube'):
 p=spline(points,m);ds=np.gradient(p,axis=0)
 if u is None:u=basis(unit(ds[0]))[0]
 a,b=circle(n);rings=[]
 for i,(x,d) in enumerate(zip(p,ds)):
  d=unit(d);v=unit(np.cross(d,u));u=np.cross(v,d)
  R=r if np.isscalar(r) else np.interp(i/m,np.arange(len(r)),r)
  rings.append(x+R*(a*u+b*v))
 loft(name,rings)
W=1222
B=A([550.,0,281])
S=A([317.,0,775])
H=A([1036.,0,800])
F=A([1062.,0,715])
D=unit(H-F);T=unit(S-B)
for x in [0,W]:
 c=x*X+350*Z
 def ring(prof,name):turn(name,c,Y,prof,160,True)
 ring([(21*cos(t),331+19*sin(t)) for t in -np.arange(28)*tau/28],'Tyre')
 ring([(-13,311),(-13,300),(-11,298),(-6,296),(6,296),(11,298),(13,300),(13,311),(12,314),(-12,314)][::-1],'Rim')
 rod(c-42*Y,c+42*Y,17,3,36)
 rod(c-78*Y,c+76*Y,6,1)
 for s in [-1,1]:
  rod(c+27*s*Y,c+34*s*Y,32,2,36)
  for j in range(16):
   a=(2*j+(s>0)+(.59 if x else .58))*tau/32
   b=a+(-1)**j*tau*2/32
   p=c+30*s*Y+27*(X*cos(b)+Z*sin(b));q=c+299*(X*cos(a)+Z*sin(a))
   rod(p,q,1.14,n=8,name='Spoke');rod(q+unit(p-q)*14,q,2.6,n=10)
  if not x and s<0:continue
  for y,l,r in [(55,8,15),(63,9,11),(72,7,8)]:rod(c+s*y*Y,c+s*(y+l)*Y,r,1,20 if y!=63 else 6)
 # mudguard
 angles=np.linspace(*((76,194) if x else (-11,178)),96)*pi/180
 profile=[(29*sin(t),346+24*cos(t)) for t in np.linspace(-1.33,1.33,15)]+[(25*sin(t),346+20*cos(t)) for t in np.linspace(1.33,-1.33,15)]
 def guard(a,y,r):
  t=(a-angles[0])/(angles[-1]-angles[0])
  a+=.023*(y/29)**4*((1-t)**18-t**18)
  return c+Y*y+r*(X*cos(a)+Z*sin(a))
 loft('Mudguard',[[guard(a,y,r) for y,r in profile] for a in angles])
 for y,r in [profile[0],profile[14]]:
  pipe([guard(a,y,r) for a in angles],2.6,10,1)
 for s in [-1,1]:
  a=radians(181 if x else 159)
  rod(c+Y*s*(54 if x else 64),c+Y*s*25+359*(X*cos(a)+Z*sin(a)),3.8,1)
rod(B,S+T*24,18,1,32)
rod(B,H-D*53,18,1,32)
rod(S,H,15.5,1,32)
rod(F,H+D*48,23,2,36)
rod(B-45*Y,B+45*Y,28,3,32)
rod(S,S+T*136,15,1,28)
rod(S+T*15,S+T*33,22,2,28)
for s in [-1,1]:
 p=350*Z+s*(72 if s<0 else 53)*Y
 rod(p,p+X*43-Z*12,16,5,24,10)
 pipe([p+X*25-Z*11,p+X*130-Z*23-Y*s*13,B-X*115+Y*s*36+Z*9,B+Y*s*31], [9,10,13,13])
 pipe([p+X*6,p+X*66+Z*91-Y*s*8,S-X*72+Y*s*28-Z*101,S+Y*s*14-Z*8],[8,8.5,11,12],20)
 rod(p-Y*5,p+Y*5,19,3,24)
 q=X*W+350*Z+Y*s*51
 pipe([F-D*22+Y*s*21,F-D*46+Y*s*34,[1137,s*40,503],[1175,s*46,418],q],[20,18,15,13,10],24)
 rod(q-Y*6,q+Y*6,17,3,24)
for p in [H+D*44,F]:
 rod(p-D*11,p+D*8,27,3,32)
rod(F-D*38,F,24,4,32)
K=H+D*159+X*74
pipe([H+D*45,H+D*87,H+D*117,H+D*133+X*5,H+D*153+X*28,H+D*168+X*50,K+Z*25],16,24)
M=K+Z*25
def grip(s):return M+s*Y*332+Z*62-X*16
for s in [-1,1]:
 p=grip(s);d=unit(s*Y-X*.27-Z*.050)
 pipe([M,M+s*Y*87,M+s*Y*158+Z*15,M+s*Y*240+Z*58,p,p+d*70,p+d*195],15,24)
 rod(p+d*60,p+d*199,20,4,32)
 rod(p+d*44,p+d*60,19,2,28)
 rod(p+d*197,p+d*202,19,2,28)
# saddle
C=A([249.,0,909])
sections=spline([[-161,4,74,55],[-151,55,86,41],[-116,91,88,25],[-65,97,83,8],[-8,77,77,3],[56,47,76,22],[127,37,79,33],[156,24,71,38],[166,3,56,50]],5)
a,b=circle(36)
loft('Saddle',[C+x*X+w*np.sign(a)*abs(a)**.82*Y+((h+l)/2+(h-l)/2*np.sign(b)*abs(b)**.78)*Z for x,w,h,l in sections])
