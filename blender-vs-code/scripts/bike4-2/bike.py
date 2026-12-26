import numpy as np
from math import *
A=np.array
X,Y,Z=np.eye(3)
V=[]; F=[]
def unit(v):return v/np.linalg.norm(v)
def grid(g,loop=False):
 g=A(g);m,n,_=g.shape; h=len(V)+1; V.extend(g.reshape(-1,3))
 for i in range(m if loop else m-1):
  a=h+i*n;b=h+((i+1)%m)*n
  for j in range(n):
   k=(j+1)%n;F.append((a+j,a+k,b+k,b+j))
 if not loop and n==54:
  for i in range(26):
   for a,flip in [(h,True),(h+(m-1)*n,False)]:
    f=(a+i,a+i+1,a+n-2-i,a+n-1-i)
    F.append(f[::-1] if flip else f)
 elif not loop and n==20:
  for a,flip in [(h,True),(h+(m-1)*n,False)]:
   V.append(np.mean(V[a-1:a+n-1],axis=0))
   for i in range(n):
    f=(a+i,a+(i+1)%n,len(V))
    F.append(f[::-1] if flip else f)
 elif not loop:
  for i in range(1,n-1):
   F.append((h,h+i+1,h+i));b=h+(m-1)*n;F.append((b,b+i,b+i+1))
def sweep(p,r,n=16,axis=None,loop=False,section=None,ratio=1):
 p=A(p,float);d=np.roll(p,-1,0)-np.roll(p,1,0)
 if not loop:d[0]=p[1]-p[0];d[-1]=p[-1]-p[-2]
 d/=np.linalg.norm(d,axis=1)[:,None]
 if axis is None:axis=np.eye(3)[np.argmin(abs(d[0]))]
 v=np.cross(d,axis);v/=np.linalg.norm(v,axis=1)[:,None];u=np.cross(v,d)
 t=np.arange(n)*2*pi/n
 a,b=(np.cos(t),np.sin(t)) if section is None else A(section).T
 grid(p[:,None,:]+np.broadcast_to(r,len(p))[:,None,None]*(a[:,None]*u[:,None,:]+b[:,None]*v[:,None,:]*ratio),loop)
def rod(a,b,r,n=16):sweep([a,b],r,n)
def cyl(c,d,L,r,n=24,e=0):
 c=A(c);a=c-unit(d)*L/2;b=2*c-a
 if e:sweep([a,a+unit(d)*e,b-unit(d)*e,b],[r-e,r,r,r-e],n)
 else:rod(a,b,r,n)
def ball(c,r,n=16):
 t=np.linspace(-1.51,1.51,11);rx,ry,rz=np.broadcast_to(r,3)
 sweep(c+rz*np.sin(t)[:,None]*Z,rx*np.cos(t),n,X,ratio=ry/rx)
def smooth(p,k=6):
 p=A(p,float);q=np.vstack([p[0],p,p[-1]]);t=np.arange(k)[:,None]/k
 return np.vstack([a+t*.5*(b-o+t*(2*o-5*a+4*b-c+t*(3*(a-b)+c-o))) for o,a,b,c in zip(q,q[1:],q[2:],q[3:])]+[p[-1]])
def pipe(p,r,n=16,axis=Y,k=6):sweep(smooth(p,k),r,n,axis)
def arc(c,R,a,b,r,n=16,N=100,section=None):
 t=np.linspace(radians(a),radians(b),N,endpoint=b-a!=360)[:,None]
 sweep(c+R*(np.cos(t)*X+np.sin(t)*Z),r,n,Y,b-a==360,section)
def plate(c,u,v,outline,thick,e=0):
 u=unit(u);v=unit(v);d=np.cross(u,v);p=A(outline)
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,np.roll(p,-1,0)))<0:p=p[::-1]
 ring=p[:,0,None]*u+p[:,1,None]*v
 if e:
  mid=ring.mean(axis=0);small=ring+(mid-ring)*e
  grid([c+g+d*h for g,h in [(small,-thick/2),(ring,e*thick-thick/2),(ring,thick/2-e*thick),(small,thick/2)]])
 else:grid([c+ring-d*thick/2,c+ring+d*thick/2])
B=A([544.,0,282]);S=A([308.,0,775]);H=A([1005.,0,801]);foot=B-21*X;D=unit(S-foot);U=unit(A([-.26,0,1]))
W=1201
for x in [0,W]:
 C=A([x,0,350.])
 arc(C,329,0,360,21,40,224)
 for s in (-1,1):
  arc(C+s*13*Y,311,0,360,1.5,10,168)
  arc(C+s*13*Y,296,0,360,1.1,10,168)
  cyl(C+s*83*Y,Y,4,6,20,.6)
  cyl(C+s*21*Y,Y,13,18,30,2)
 arc(C,302,0,360,1,N=160,section=[(-12,-9),(12,-9),(14,-7),(14,7),(12,9),(-12,9),(-14,7),(-14,-7)])
 cyl(C,Y,163,6);cyl(C,Y,75,15,32,2)
 for s in [-1,1]:
  for y,w,r in [(29,5,31),(36,11,20),(48,15,12),(69,6,14),(77,10,10)]:
   cyl(C+s*y*Y,Y,w,r,6 if y==77 else 32,1)
 ns=36 if x else 32
 for j in range(ns):
  t=(j+(-.05 if x else .58))*2*pi/ns;s=(-1)**j;u=t+(-1)**(j//2)*.88
  a=C+Y*s*30+26*(X*cos(u)+Z*sin(u));b=C+294*(X*cos(t)+Z*sin(t))
  rod(a,b,1.21,10);rod(b,b+unit(a-b)*11,2.5,10);ball(a+s*2*Y,2.6,8)
 lo,hi=(76,194) if x else (-13,178)
 sec=[(y,-7+.015*y*y) for y in range(-26,27,2)]+[(y,-2+.015*y*y) for y in range(26,-27,-2)]
 arc(C,359,lo,hi,1,N=114,section=sec)
 t=radians(181.5 if x else 159);P=C+358*(cos(t)*X+sin(t)*Z)
 for s in [-1,1]:
  rod(C+s*60*Y,P+s*26*Y,4.2);ball(P+s*26*Y,5)
 pipe([P+y*Y+(11-.015*y*y)*(cos(t)*X+sin(t)*Z) for y in [-26,-20,0,20,26]],4,12,Z)
rod(foot,S+32*D,16,40);rod(S,H,15.6,40);rod(B,H-50*U,18,40)
rod(H-119*U,H+48*U,23,32)
for d,r,l in [(51,28,12),(62,22,10),(-90,28,13),(-110,23,26)]:cyl(H+d*U,U,l,r,32,2)
for s in [-1,1]:
 p=Y*s
 pipe([S-4*Z+p*5,[250,s*29,698],[132,s*51,537],[42,s*64,411],[0,s*60,350]],10,20,Y)
 pipe([B+p*5,[420,s*32,289],[200,s*52,313],[0,s*58,350]],11.8,20,Y)
 cyl([0,s*61,350],Y,14,22,32,2)
 plate(A([0,s*61,350]),X,Z,[(-17,-10),(-17,11),(19,45),(29,39),(32,18),(46,4),(45,-15),(4,-21)],10,.12)
 blade=smooth([H-107*U,[1055,s*34,669],[1080,s*41,596],[1139,s*46,451],[W,s*53,350]],9)
 sweep(blade,np.linspace(17,9,len(blade)),28,Y,ratio=1.16)
 cyl([1055,s*34,669],U,23,19,32,4)
 cyl([W,s*54,350],Y,16,20,24,2)
cyl(B,Y,78,29,36,2)
cyl(S+24*D,D,17,23,32,2);rod(S+20*D,S+126*D,15,24)
T=H+66*U
pipe([T,T+57*U,[990,0,942],[1034,0,981]],16,24)
M=A([1034,0,981])
cyl(M,Y,39,27,32,3)
for s in [-1,1]:
 pipe([M,[1034,s*118,981],[1030,s*179,992],[1010,s*270,1036],[1000,s*342,1040],[972,s*550,1029]],15,24,Z)
 cyl([979,s*490,1032],[-.14,s,-.06],132,20,32,3)
 for l in [-1,1]:
  ax=unit(A([-.14,s,-.06]))
  cyl(A([979,s*490,1032])+ax*l*62,ax,2,20.4,36,.5)
 cyl(A([979,s*490,1032])-ax*72,ax,15,19,32,1)
# seat
Q=A([243.,0,954])
def loft(profiles):
 t=np.arange(40)*pi/20
 grid([Q+x*X+w*np.cos(t[:,None])*Y+(z+h*np.sin(t[:,None]))*Z for x,w,z,h in smooth(profiles)])
loft([[-159,4,13,5],[-151,41,13,19],[-127,78,11,27],[-87,99,2,34],[-46,100,-7,43],[12,79,-4,37],[73,47,5,27],[128,38,8,24],[156,31,8,21],[171,15,8,14],[174,3,8,4]])
cyl(S+130*D,D,26,29,32,3)
cyl(Q+[13,0,-56],Y,67,12,20,2)
for s in [-1,1]:
 pipe([Q+[-121,s*57,-3],Q+[-80,s*35,-55],Q+[28,s*26,-56],Q+[119,s*22,-4]],5)
# drivetrain
def circ(t):return X*cos(t)+Z*sin(t)
def gear(c,N,R,inner):
 ts=[];rr=[]
 for j in range(N):
  for f,h in [(0,-4),(.21,-3),(.37,3),(.46,4),(.54,4),(.63,3),(.79,-3)]:
   ts.append(phase+2*pi*(j+f)/N);rr.append(R+h)
 d=np.array([circ(t) for t in ts])
 grid([c-y*Y+d*np.array(r).reshape(-1,1) for y,r in [(-3,inner),(-3,R-7),(-2,rr),(2,rr),(3,R-7),(3,inner)]],True)
C=B-45*Y;E=A([0.,-45,350])

arc(C,84,0,360,1,N=120,section=[(-6,-3),(-5,-6),(5,-6),(6,-3),(6,4),(4,6),(-4,6),(-6,4)])
cyl(C,Y,15,28,40,2);cyl(E,Y,14,24,32,2)
for j in range(5):
 t=pi/2-.06+2*pi*j/5;u=circ(t);v=circ(t+pi/2)
 # flared arms
 p=smooth([[14,21,7],[31,13,6],[52,10,5],[70,15,5],[79,25,5]],4)
 grid([[C+u*h+v*a*w-Y*b*l for a,b in [(-1,-.68),(-.9,-1),(.9,-1),(1,-.68),(1,.68),(.9,1),(-.9,1),(-1,.68)]] for h,w,l in p])
 for y,r in [(6,7),(8,5),(9,3)]:cyl(C+70*u-y*Y,Y,3,r,16 if y!=9 else 6,.6)
# closed chain along tangent segments
a=atan2(C[2]-E[2],C[0]);L=np.linalg.norm(C-E);b=acos((37.8-99)/L)
l=sqrt(L*L-61.2**2);m=198*b;total=2*l+m+75.6*(pi-b)
def linkpos(s):
 if s<l:return E+37.8*circ(a+b)+s*unit(C-E+61.2*circ(a+b))
 s-=l
 if s<m:return C+99*circ(a+b-s/99)
 s-=m
 if s<l:return C+99*circ(a-b)+s*unit(E-C-61.2*circ(a-b))
 return E+37.8*circ(a-b-(s-l)/37.8)
count=2*round(total/31)
pitch=total/count
phase=a+b-((ceil(l/pitch)*pitch-l)/99)
gear(C,40,99,81)
phase=a+b
gear(E,15,37.8,12)
for j in range(count):
 p=linkpos(j*total/count);q=linkpos((j+1)*total/count)
 d=unit(q-p);v=np.cross(d,Y);h=np.linalg.norm(q-p)/2
 outline=[(h+5.7*cos(t),5.7*sin(t)) for t in np.linspace(-pi/2,pi/2,9)]+[(0,3.8)]+[(-h-5.7*cos(t),-5.7*sin(t)) for t in np.linspace(-pi/2,pi/2,9)]+[(0,-3.8)]
 for s in [-1,1]:
  plate((p+q)/2+s*(4.4+2*(j%2))*Y,d,v,outline,2,.11)
 cyl(p,Y,19,3.1,16,.6);cyl(p,Y,20,1.65,12,.28);cyl(p,Y,8,4.1,14)
# cranks and platform pedals
cyl(B,Y,153,14)
def box(c,u,v,w,h,depth,r):
 outline=[]
 for j in range(4):
  t=j*pi/2
  for f in np.linspace(t,t+pi/2,5):outline.append((copysign(w/2-r,cos(t+.5))+r*cos(f),copysign(h/2-r,sin(t+.5))+r*sin(f)))
 plate(c,u,v,outline,depth,.045)
for s in [-1,1]:
 u=s*unit(A([.79,0,-1]));O=B-s*65*Y;P=O+190*u
 sweep([O-10*u,O,O+49*u,P-12*u,P],[13,19,14,15,14],24,Y,ratio=1.14)
 cyl(O,Y,31,22,32,3);cyl(O-s*17*Y,Y,7,12,24,2);cyl(O-s*20*Y,Y,4,9,24,1)
 cyl(P,Y,31,15,24,2);cyl(P+s*17*Y,Y,5,8,18,1)
 J=P-63*s*Y
 cyl(J+7*s*Y,Y,123,9,24,1);cyl(J,Y,101,12,24,2)
 # Rounded, open cage with two continuous edge rails
 for z in [-1,1]:
  line=[]
  for j in range(4):
   t=j*pi/2
   for f in np.linspace(t,t+pi/2,9):
    line.append(J+z*10.5*Z+(copysign(34,cos(t+.5))+10*cos(f))*X+(copysign(34,sin(t+.5))+10*sin(f))*Y)
  sweep(line,1,axis=Z,loop=True,section=[(-4,-4),(-3,-6),(3,-6),(4,-4),(4,4),(3,6),(-3,6),(-4,4)])
 for f in [-1,1]:
  for g in [-1,1]:
   box(J+f*39*X+g*39*Y,X,Y,17,17,27,6)
   for z in [-1,1]:cyl(J+f*39*X+g*39*Y+z*15*Z,Z,4,4,8,.6)
  box(J+f*42*Y,X,Y,19,10,25,3)
  for z in [-1,1]:cyl(J+f*43*X+z*15*Z,Z,4,3.8,8,.5)
# folded kickstand
K=A([367,0,258])
cyl(K,Y,112,17,24,2);K=K-49*Y
rod(K,K+[-220,-6,33],10);cyl(K+[-220,-6,33],[-220,-6,33],26,13,20,3)
# mount bolts and clamps
def bolt(c,d,r=6):
 cyl(c,d,r*.55,r,20,.8);cyl(c+d*r*.31,d,r*.4,r*.65,6,.35)
for s in [-1,1]:
 bolt(M+21*s*Y-15*Z,s*Y)
cyl(S+D*24-X*22,Y,39,9,20,1)
bolt(S+D*24-X*22-21*Y,-Y,7)
for f in [.16,.735]:
 p=S+(H-S)*f
 cyl(p,H-S,15,18,28,1)
 cyl(p-16*Y-6*Z,X,18,6,16,1)
# calipers
outlets=[]
for x,t in [(0,61),(W,105)]:
 o=A([x,0,350]);u=circ(radians(t));v=np.cross(Y,u)
 p=o+367*u
 rod(p+9*v,p+(-68 if x else 53)*v,8)
 cyl(p,v,22,15,24,2);bolt(p+v*13,v,8)
 if not x:rod(p+45*v-43*Y,p+45*v+43*Y,10)
 for s in [-1,1]:
  d=s*Y
  pad=o+301*u
  box(pad+21*d,v,u,54,15,15,4)
  cyl(pad+34*d,Y,31,8,18,1)
  cyl(pad+45*d,Y,16,15,24,2)
  bolt(pad+55*d,d,9)
  path=[pad+45*d,pad+45*d+17*u-6*v,p+39*d-24*u-8*v,p+30*d-4*u-4*v,p+14*d+2*u,p+2*d]
  pipe(path,9,20,v)
  bolt(p+32*d-6*u+3*v,v,6)
  pipe([p+32*d-12*u,p+38*d+8*u,p+21*d+26*u],5,14,v)
 q=p+26*u-21*Y
 cyl(q,u,18,10,18,1);cyl(q+14*u,u,14,7,20,1)
 rod(q,p+21*Y+26*u,2)
 outlets.append(q+19*u)
# levers
tips=[]
for s in [-1,1]:
 d=s*Y;G=A([995.,s*393,1037]);ax=unit(d-.17*X)
 cyl(G,ax,26,22,32,2)
 R=G+32*X-46*Z-12*d
 lever=smooth([G-9*Z,G+13*X-30*Z,R])
 sweep(lever,np.linspace(11.5,16,len(lever)),22,Y,ratio=.83)
 cyl(G+12*X-25*Z,ax,31,7,24,1)
 cyl(R,ax,35,12,24,1);bolt(G+12*X-25*Z+16*ax,ax,7)
 tip=R-25*ax
 cyl(tip,ax,16,8,20,1);tips.append(tip-7*ax)
 points=[R,R+46*d+6*X+Z*4,R+106*d+9*X+Z*2,R+165*d-4*X-Z*24,R+176*d-6*X-Z*35]
 path=smooth(points)
 sweep(path,np.linspace(10,6,len(path)),16,X)
 ball(points[-1],7)
p,q=outlets
pipe([tips[0],[1061,-304,980],[1063,-232,944],[1037,-161,878],[953,-86,819],[867,-37,792],S+(H-S)*.73-18*Y-6*Z,S+(H-S)*.17-18*Y-6*Z,[307,-19,764],[246,-21,749],p],3.6,14,Z,9)
pipe([tips[1],[1037,290,978],[1034,191,936],[1043,83,869],[1065,5,806],[1087,-16,777],q],3.6,14,X,10)
# rail clamp and saddle hardware
for s in [-1,1]:
 box(Q+[6,s*23,-56],X,Z,42,20,14,6)
 bolt(Q+[6,s*32,-56],s*Y,7)
 for x,w,z in [(-113,86,9),(-46,99,-11),(144,34,3)]:ball(Q+[x,s*w,z],[8,5,8])
 # spring coils
 ctr=Q+[-80,s*35,-55]
 t=np.linspace(0,6*pi,70)[:,None]
 sweep(ctr+11*np.cos(t)*X+11*np.sin(t)*Y+1.7*t*Z,2.6,10,Z)
box(K+49*Y+20*Z,X,Y,27,88,32,6)
bolt(K-9*Y,-Y,9)
cyl(K+[-38,-1,5],[-220,-6,33],48,12,20,1.5)
with open('../out/model.obj','w') as f:
 f.writelines('v %.5f %.5f %.5f\n'%tuple(v) for v in V)
 f.writelines('f '+' '.join(map(str,p))+'\n' for p in F)

