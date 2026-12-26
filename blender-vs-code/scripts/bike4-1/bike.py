import numpy as np
from math import *
V=[]; F=[]
A=np.array
X,Y,Z=np.eye(3)
def norm(v):return v/np.linalg.norm(v)
def circles(n):return np.arange(n)*2*pi/n
def mesh(p,loop=False,caps=True):
 p=A(p); l,n,_=p.shape
 k=len(V)+1; V.extend(p.reshape(-1,3).tolist())
 for i in range(l if loop else l-1):
  a=k+n*i;b=k+n*((i+1)%l)
  for j in range(n):
   h=(j+1)%n;F.append((a+j,a+h,b+h,b+j))
 if caps and not loop:
  for j in range(1,n-1):
   F.append((k,k+j+1,k+j));a=k+n*(l-1);F.append((a,a+j,a+j+1))
def basis(d):
 u=norm(np.cross(d,X if abs(d[0])<.8 else Y));return u,np.cross(d,u)
def lat(c,d,prof,n=32,loop=False):
 d=norm(d);u,v=basis(d);t=circles(n)[:,None]; ring=np.cos(t)*u+np.sin(t)*v
 mesh([A(c)+d*h+ring*r for h,r in prof],loop)
def rod(a,b,r,s=None,n=20,e=0):
 d=A(b)-a;l=np.linalg.norm(d);e=min(e,l*.42);s=r if s==None else s
 lat(a,d,[(0,r-e),(e,r),(l-e,s),(l,s-e)] if e else [(0,r),(l,s)],n)
def ball(c,r,n=16):
 t=circles(n)[:,None]
 mesh([A(c)+A(r)*(cos(h)*(np.cos(t)*X+np.sin(t)*Y)+sin(h)*Z) for h in np.linspace(-1.56,1.56,n//2+1)])
def smooth(points,m=5):
 p=A(points,float);q=np.gradient(p,axis=0)
 return A([p[i]+t*(q[i]+t*(3*(p[i+1]-p[i])-2*q[i]-q[i+1]+t*(2*(p[i]-p[i+1])+q[i]+q[i+1]))) for i in range(len(p)-1) for t in np.arange(m)/m]+[p[-1]])
def tube(points,r,n=16,m=5):
 p=smooth(points,m);rs=smooth(r,m) if np.ndim(r) else [r]*len(p)
 u=basis(norm(p[1]-p[0]))[0];t=circles(n)[:,None];rings=[]
 for a,d,w in zip(p,np.gradient(p,axis=0),rs):
  d=norm(d);v=norm(np.cross(d,u));u=np.cross(v,d)
  rings.append(a+w*(np.cos(t)*u+np.sin(t)*v))
 mesh(rings)
def rect(w,h,r,m=4):
 return A([(i*(w-r)+r*cos(t),j*(h-r)+r*sin(t)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(k*pi/2,(k+1)*pi/2,m)])
def box(c,size,e=1,u=X,v=Y):
 w,h,l=A(size)/2;d=np.cross(u,v);e=min(e,w*.98,h*.98,l*.98)
 mesh([A(c)+d*z+rect(w-b,h-b,e-b)@A([u,v]) for z,b in [(-l,.8*e),(-l+e,0),(l-e,0),(l,.8*e)]])
def bolt(c,d,r=7):
 lat(c,d,[(0,r),(2,r),(2.5,.86*r)],20)
 rod(c+2*d,c+6*d,.76*r,n=6,e=.6)
 rod(c+6*d,c+6.6*d,.44*r,n=16)
L=1180
R=A([0.,0,350]);W=R+L*X
B=A([519.,0,283]);S=A([288.,0,769]);H=A([1003.,0,797])
sd=norm(S-B);hd=norm(Z-.245*X)
sides=[-1,1]
for C in [R,W]:
 lat(C,Y,[(20.5*sin(t),333+17*cos(t)) for t in circles(40)],192,True)
 lat(C,Y,[(-13,320),(-14.6,320),(-15,319),(-15,317),(-14,316),(-13,306),(-12,304),(-9,302),(-6,301.5),(6,301.5),(9,302),(12,304),(13,306),(14,316),(15,317),(15,319),(14.6,320),(13,320),(10,318),(-10,318)][::-1],192,True)
 rod(C-77*Y,C+77*Y,6)
 rod(C-39*Y,C+39*Y,15,e=2)
 for s in sides:
  d=s*Y
  lat(C,d,[(22,15),(28,18),(29,28),(30,30),(34,30),(35,28),(35,19),(45,17),(47,12),(55,12)],32)
  bolt(C+62*d,d,12)
 for i,t in enumerate(circles(36)+.079):
  d=Y*(-1 if i%2 else 1);a=t+(.34 if i%4<2 else -.34)
  p=C+33*d+26*(X*cos(a)+Z*sin(a));q=C+305*(X*cos(t)+Z*sin(t))+3*d
  rod(p,q,1.18,n=8);rod(q-11*norm(q-p),q,2.4,n=8);ball(p,2.2,8)
 # formed mudguard
 front=C[0]>0
 profile=[(-26,353),(-27,355),(-26,358),(-19,361),(-10,363),(0,364),(10,363),(19,361),(26,358),(27,355),(26,353),(23,352),(20,356),(10,359),(0,360),(-10,359),(-20,356),(-23,352)]
 k=len(V)+1
 mesh([[C+y*Y+r*(cos(t)*X+sin(t)*Z) for y,r in profile] for t in np.linspace(*np.radians([76,194] if front else [-12,177]),136)],caps=False)
 # bridge the two faces of the rolled lip across the ends
 for face in [(0,1,17),(1,2,17),(8,9,11),(9,10,11)]+[(i,i+1,18-i,19-i) for i in range(2,8)]:
  F.append(tuple(k+i for i in face[::-1]))
  F.append(tuple(k+135*18+i for i in face))
 t=radians(180 if front else 159);D=X*cos(t)+Z*sin(t)
 for s in sides:
  d=Y*s
  tube([C+57*d,C+45*D+54*d,C+175*D+45*d,C+324*D+32*d,C+355*D+29*d,C+365*D+23*d,C+366*D-1*d],3.6)
  rod(C+54*d,C+60*d,14,e=1)
  rod(C+359*D+21*d,C+359*D+33*d,5,e=1)
rod(B,S+26*sd,16.8,n=32)
rod(S,H,15,n=32)
rod(B,H-49*hd,17,n=32)
lat(H,hd,[(-104,21),(44,21)],40)
for h in [-103,47]:
 lat(H+h*hd,hd,[(-9,21),(-6,23),(-4,23),(-3,25),(4,25),(7,22),(10,20)],36)
rod(H+54*hd,H+70*hd,19,e=1)
rod(B-45*Y,B+45*Y,24,e=2)
rod(B-67*Y,B+67*Y,12)
for s in sides:
 d=Y*s
 tube([R+59*d,R+160*X+58*d-19*Z,B-160*X+46*d+14*Z,B-114*X+32*d+10*Z,B+28*d],[10,11,11,10,12])
 tube([R+59*d,R+110*X+53*d+166*Z,S-51*X+38*d-78*Z,S+10*d],[8,10,10,10])
 rod(R+53*d,R+65*d,19,e=2)
 f=H-115*hd
 tube([f,f+34*d-10*Z,f+39*d+21*X-87*Z,W-92*X+48*d+170*Z,W-36*X+52*d+57*Z,W+53*d],[19,19,17,14,11,8],24)
 rod(W+47*d,W+57*d,16,e=2)
 for hub in [W,R]:
  lat(hub,d,[(54,10),(57,14),(61,14),(62,11),(65,11),(66,9)],32)
  rod(hub+67*d,hub+74*d,10,n=6,e=1)
  rod(hub+73*d,hub+78*d,7,e=1)
  for t in circles(18):
   ball(hub+34*d+25*(X*cos(t)+Z*sin(t)),2.4,10)
 tube([R+59*d+28*Z+19*X,R+60*d+12*Z+20*X,R+60*d+4*Z+27*X,R+59*d-4*Z+40*X],8)

rod(H-101*hd,H-135*hd,20,e=2)
# saddle
P=S+132*sd-5*X
rod(S,P+5*X,14)
rod(S+16*sd,S+35*sd,22,e=2)
box(S+25*sd-18*X,[16,30,16],3,norm(X+.43*Z),Y)
bolt(S+25*sd-21*X-15*Y,-Y,8)
rod(P-17*sd,P+2*sd,24,e=2)
box(P+8*Z,[40,60,18],4)
for s in sides:
 bolt(P+8*Z+s*30*Y,s*Y)
 tube([P+x*X+y*s*Y+z*Z for x,y,z in [(-125,63,53),(-83,33,12),(-55,23,6),(38,23,8),(89,20,36),(130,16,55)]],4.6)
seat=[(-155,3,72,3),(-150,42,74,15),(-135,82,75,26),(-108,101,70,32),(-70,105,61,35),(-35,93,55,39),(6,69,55,37),(43,49,62,29),(93,38,75,24),(140,34,77,23),(161,24,74,19),(171,3,71,4)]
def power(t):return copysign(abs(t)**.79,t)
mesh([[P+x*X+w*power(cos(t))*Y+(z+h*power(sin(t)))*Z for t in circles(40)] for x,w,z,h in smooth(seat,4)])
for s in sides:
 for x,y,z in [(-126,89,73),(-67,105,56),(124,35,71)]:
  a=P+[x,s*y,z];d=norm(s*Y+(-.65 if x<-100 else .08)*X)
  lat(a,d,[(-7,6),(-1,8.6),(1,8.6),(1.2,7.5),(2.2,7.3),(3.2,6),(4,3),(4.1,1)],24)
# bars
T=H+183*hd+68*X
tube([H+61*hd,H+132*hd,H+153*hd+16*X,T-20*X-11*Z,T],15)
rod(T-16*Y,T+16*Y,25,e=3)
for s in sides:
 d=s*Y
 tube([T+x*X+y*d+z*Z for x,y,z in [(0,0,0),(0,83,0),(-10,124,10),(-37,206,48),(-70,277,55),(-117,412,55)]],14.5,24)
 a=T-70*X+277*d+55*Z;g=norm(d-.29*X)
 lat(a,g,[(-25,16),(-23,18),(-3,18),(0,16),(1,19),(12,19),(13,18),(15,19),(130,19),(131,18),(133,19),(136,18),(139,13),(140,5)])
 b=a-13*g
 tube([b,b+12*X-32*Z,b+31*X-51*Z],11)
 bolt(b+10*X-26*Z+10*d,d)
 box(b+16*X-34*Z,[23,21,43],4,norm(X+.45*Z),Y)
 rod(b-14*g,b+11*g,20,e=1)
 tube([b+30*X-51*Z,b+35*X+38*d-49*Z,b+28*X+109*d-63*Z,b+9*X+151*d-79*Z],[10,8,6,5])
 ball(b+9*X+151*d-79*Z,7)
# transmission, pitch circles and tooth flanks
G=B-51*Y;Q=R-48*Y
def radial(t):return cos(t)*X+sin(t)*Z
def gear(c,N,r,hole):
 vals=[(t+u*2*pi/N,r+w) for t in circles(N) for u,w in [(0,-4),(.18,-3),(.36,3.5),(.47,4.5),(.55,4.5),(.66,3.5),(.82,-3)]]
 mesh([[c+y*Y+(a-b if outside else hole+b)*radial(t) for t,a in vals] for y,b,outside in [(2,0,1),(1.3,-.7,1),(-1.3,-.7,1),(-2,0,1),(-2,0,0),(2,0,0)]],True)
gear(G,40,98,82)
gear(Q,16,39.2,19)
lat(Q,Y,[(-7,14),(-6,24),(-4,28),(4,28),(7,21),(7,16)],48)
lat(G,Y,[(-5,81),(-4,88),(4,88),(5,81),(4,77),(-4,77)],112,True)
rod(G-10*Y,G+12*Y,25,e=3)
for t in circles(5)+pi/2:
 d=radial(t);u=np.cross(d,Y)
 mesh([G+a*d+rect(w,h,3)@A([Y,u]) for a,w,h in [(10,6,18),(24,6,16),(33,5.7,12),(49,5.3,10.5),(60,5,11.4),(67,5,14),(72,4.8,18),(76,4.5,25),(80,4,32)]])
 lat(G+73*d,-Y,[(4,7.5),(6,7.5),(7,6.5),(7.4,5.5),(8,5.5),(8.7,4.5)],24)
 rod(G+73*d-8*Y,G+73*d-9*Y,3.1,n=6)
for s in sides:
 d=s*Y;u=norm(-.71*X+Z)*s;v=np.cross(u,d)
 C=B+68*d;E=C+185*u+8*d
 mesh([C+a*u+b*d+rect(w,h,4,6)@A([d,v]) for a,b,w,h in [(-21,0,6,5),(-17,0,9,14),(-8,0,10,20),(6,0,10,20),(25,1,9,15),(140,8,8,14),(181,9,8,15),(191,9,7,11),(196,9,5,4.3)]])
 rod(C-12*d,C+13*d,18,e=2);rod(C+11*d,C+16*d,10.8,e=1.5)
 rod(E-11*d,E+106*d,8,e=1)
 D=E+54*d
 rod(D-51*d,D+51*d,11,e=2)
 lat(D,d,[(49,10),(51.5,10),(52,8),(54,8),(55,6)],24)
 rod(D-50*d,D-56*d,9.6,e=1)
 # cast pedal cage, through windows
 for z in sides:
  mesh([D+z*Z*10.1+Z*h+rect(w+5,l,r,7)@A([X,Y]) for h,w,l,r in [(-3,44,48,10),(-2,46,50,12),(2,46,50,12),(3,44,48,10),(3,36,40,6),(2,34,38,4),(-2,34,38,4),(-3,36,40,6)]],True)
  for j in sides:
   for k in sides:
    for x,y in [(36,44),(45,33),(45,0)]:
     if y or k>0:
      p=D+x*j*X+y*k*Y+12*z*Z
      rod(p,p+3*z*Z,3.8,n=10,e=.5)
 for j in sides:
  box(D+44*j*Y,[17,11,23],2)
  for k in sides:
   box(D+43*j*X+42*k*Y,[15,15,24],3.9)
# closed chain path
theta=atan2(*(G-Q)[[2,0]]);alpha=acos((39.2-98)/np.linalg.norm((G-Q)[[0,2]]))
a=theta+alpha;b=theta-alpha
path=[Q+39.2*radial(a)]+[G+98*radial(t) for t in np.linspace(a,b,300)]+[Q+39.2*radial(t) for t in np.linspace(b,a-2*pi,150)]
length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
pins=A([np.interp(np.arange(96)*length[-1]/96,length,p) for p in A(path).T]).T
for i,p in enumerate(pins):
 q=pins[(i+1)%len(pins)];u=norm(q-p);v=np.cross(Y,u)
 rod(p-7.55*Y,p+7.55*Y,3.15,n=12,e=.5)
 rod(p+3.6*Y,p-3.6*Y,4.5,n=14)
 for s in sides:
  d=s*Y
  rod(p+7.4*d,p+8*d,1.65,n=10)
  mesh([(p+q)/2+(4.35+1.92*(i%2))*d+x*u+rect(w,h,.49,3)@A([v,Y]) for x,w,h in [(-13.35,1,.55),(-12,3.4,.75),(-10,5.2,.8),(-7,5.8,.8),(-4,5,.8),(0,4,.8),(4,5,.8),(7,5.8,.8),(10,5.2,.8),(12,3.4,.75),(13.35,1,.55)]])
# kickstand folded along left stay
K=B-104*X+48*Y+5*Z
box(K,[49,32,31],5)
rod(K-17*Y,K+29*Y,13,e=2)
bolt(K+29*Y,Y,10)
tube([K+18*Y,K+32*Y-36*Z,K+32*Y-66*X-58*Z,K+21*Y-352*X-19*Z],[12,13,10,8])
rod(K+22*Y-344*X-20*Z,K+21*Y-368*X-17*Z,11,e=3)
# caliper projection axes
def bez(a,b,c,d):
 return [(1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d for t in np.arange(24)/24]
for front in [0,1]:
 C=W if front else R
 d=norm(Z-.23*X if front else Z+.42*X)
 u=np.cross(Y,d)
 def at(h,y,x=0):return C+h*d+y*Y+x*u
 x=-74 if front else 70
 rod(at(378,0,x),at(378,0,12),7)
 if not front:
  rod(at(378,-47,x),at(378,47,x),10,e=2)
 rod(at(378,0,-17),at(378,0,18),12,e=2)
 bolt(at(378,0,17),u,8)
 for s in sides:
  v=Y*s
  # shoe, holder, washer
  box(at(312,s*18),[50,12,13],3,u,Y)
  box(at(312,s*26),[52,6,16],2,u,Y)
  rod(at(312,s*24),at(312,s*54),7)
  lat(at(312,s*45),v,[(0,10),(6,10),(7,9),(7.5,8),(9,8),(10,6)],24)
  bolt(at(312,s*54),v,8)
  tube([at(h,s*y,7*s) for h,y in [(310,40),(327,39),(351,35),(374,27),(382,8),(378,-6)]],[13,8,7,8,8,9],18)
  rod(at(357,s*35,-9),at(357,s*35,9),8,e=1)
  bolt(at(357,s*35,9),u,6)
  tube([at(357,s*35),at(376,s*30),at(386,s*17),at(394,0)],5)
 rod(at(389,0),at(404,0),10,e=1)
 rod(at(402,0),at(417,0),6,e=1)
 rod(at(400,0),at(406,0),10,n=6,e=.8)
 side=1 if front else -1
 b=T-70*X+side*277*Y+55*Z-13*norm(side*Y-.29*X)
 start=b+31*X-51*Z
 rod(start,start-28*side*Y,8,e=1)
 rod(start-27*side*Y,start-36*side*Y,6,e=1)
 end=at(414,0)
 if front:
  route=bez(start,start-90*Y+25*Z,end+145*d-12*X,end)
 else:
  axis=norm(H-S)
  for f in [.74,.19]:
   c=S*(1-f)+H*f
   rod(c-7*axis,c+7*axis,17.5,e=1)
   box(c-16*Y-4*Z,[14,10,12],2)
  top=S-20*Y-4*Z
  finish=top+.74*(H-S)
  mid=start+120*Y+29*X-100*Z
  tangent=42*Y-61*Z-32*X
  route=bez(start,start+75*Y,mid-tangent,mid)+bez(mid,mid+tangent,finish+88*axis,finish)
  route+=[finish,top]+bez(top-1*axis,top-70*axis,end+36*d,end)
 tube(route+[end],3.3,16,1)
# underside bead and compression springs
for s in sides:
 tube([P+x*X+s*.77*w*Y+(z-.80*h)*Z for x,w,z,h in seat[1:-1]],1.9,12,6)
 for x,y,z in [(-83,34,12),(-42,25,6)]:
  O=P+x*X+y*s*Y+z*Z
  height=24 if x<-60 else 16
  tube([O+10*cos(t)*X+10*sin(t)*Y+t/(5*pi)*height*Z for t in np.linspace(0,5*pi,65)],2.4,10,1)
  for h in [1,height]:rod(O+(h-2)*Z,O+(h+2)*Z,12,e=1)
bolt(T+15*X-14*Z,norm(X-Z),6)
with open('/work/out/model.obj','w') as file:
 file.writelines('v %.4f %.4f %.4f\n'%tuple(v) for v in V)
 file.writelines(('f %d %d %d\n' if len(f)==3 else 'f %d %d %d %d\n')%f for f in F)
