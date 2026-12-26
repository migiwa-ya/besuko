"""City bicycle in millimetres. X points forward, Z up, and the drive is at -Y.
Each loft consists of equally sampled closed sections in winding order.
All parts use explicit meshes, including the sweeps for cables and springs.
"""
import numpy as np
from math import *
A=np.array
X,Y,Z=np.eye(3)
V=[];F=[]
def unit(u):return u/np.linalg.norm(u)
def angles(n):return np.arange(n)*2*pi/n
def loft(rows,closed=False,cap=True,flip=False):
 rows=A(rows); m,n,_=rows.shape
 k=len(V)+1
 V.extend(rows.reshape(-1,3))
 def face(f):F.append(f[::-1] if flip else f)
 for i in range(m if closed else m-1):
  a=k+i*n;b=k+(i+1)%m*n
  for j in range(n):
   l=(j+1)%n;face((a+j,a+l,b+l,b+j))
 if not closed and cap:
  for j in range(1,n-1):
   face((k,k+j+1,k+j));a=k+(m-1)*n;face((a,a+j,a+j+1))
def basis(d):
 e=unit(np.cross(d,Z if abs(d[2])<.9 else Y))
 return e,np.cross(d,e)
def circle(n,e,h):
 t=angles(n)[:,None];return np.cos(t)*e+np.sin(t)*h
def lat(c,d,prof,n=24,closed=False):
 d=unit(d);q=circle(n,*basis(d))
 loft([A(c)+d*l+r*q for l,r in prof],closed)
def rod(a,b,r,n=16,w=0):
 a=A(a);b=A(b);l=np.linalg.norm(b-a)
 lat(a,b-a,[(0,r-w),(w,r),(l-w,r),(l,r-w)] if w else [(0,r),(l,r)],n)
def ball(c,r,n=12):
 t=angles(n)[:,None]
 loft([A(c)+A(r)*(cos(a)*(np.cos(t)*X+np.sin(t)*Y)+sin(a)*Z) for a in np.linspace(-1.56,1.56,n//2+1)])
def smooth(P,k=5):
 p=A(P);p=np.vstack([p[0],p,p[-1]])
 out=[]
 for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
  length=np.linalg.norm(c-b)
  m=(c-a)*min(.5,length/max(1e-8,np.linalg.norm(c-a)))
  n=(d-b)*min(.5,length/max(1e-8,np.linalg.norm(d-b)))
  for t in np.arange(k)/k:
   out.append(b+(c-b)*(3-2*t)*t*t+t*(1-t)*((1-t)*m-t*n))
 return out+[p[-1]]
def tube(P,r,n=12,k=5):
 p=A(smooth(P,k)); rows=[];e=None
 for i,a in enumerate(p):
  d=unit(p[min(i+1,len(p)-1),:3]-p[max(0,i-1),:3])
  e=basis(d)[0] if e is None else unit(e-d*(d@e))
  rows.append(a[:3]+(r if r else a[3])*circle(n,e,np.cross(d,e)))
 loft(rows)
def ring(c,R,r,n=160,m=16):
 lat(c,Y,[(sin(a)*r,R+cos(a)*r) for a in angles(m)],n,True)
L=1214
B=A([555.,0,281]);S=A([306.,0,769]);H=A([1024.,0,792]);D=A([1051.,0,706])
s=unit(S-B);h=unit(H-D)
for front,x in enumerate([0,L]):
 C=A([x,0.,350])
 ring(C,328.5,21.5,256,40)
 for j in [-1,1]:
  ring(C+j*Y*14,312,1.3,192,8)
  ring(C+j*Y*12,298,1,192,8)
 lat(C,Y,[(-14,310),(-13,312),(13,312),(14,310),(13,298),(10,296),(-10,296),(-13,298)],180,True)
 rod(C-40*Y,C+40*Y,14,28,2)
 rod(C-(69 if front else 85)*Y,C+(69 if front else 85)*Y,7,18,1)
 for j in [-1,1]:
  d=j*Y
  lat(C,d,[(12,14),(25,17),(29,24),(30,30),(35,30),(36,21),(43,17),(53,14),(58,14)],32)
  for l,r,w,n in [(66,14,4,24),(70,11,11,6),(81,7,5,16)]:
   if front:l-=16
   rod(C+d*l,C+d*(l+w),r,n,1)
  # stepped flange and conical dust cover
  ring(C+d*35,28,1.1,48,8)
  ring(C+d*37,20,1.6,48,8)
  lat(C,d,[(38,16),(39,18),(41,18),(42,15)],36)
  rod(C+d*(65 if front else 81),C+d*(71 if front else 87),6,20,1.5)
 for i,a in enumerate(angles(32)+(-.042 if front else .014)):
  j=(-1)**i;b=a-(-1)**(i//2)*.91
  P=C+30*j*Y+25*(X*cos(b)+Z*sin(b));Q=C+297*(X*cos(a)+Z*sin(a))
  rod(P,Q,1.25,10);rod(Q,Q+unit(P-Q)*11,2.55,10);ball(P+j*Y*5.8,2.6,10)
 # mudguard
 start,end=(1.32,3.4) if front else (-.26,3.1)
 rows=[]
 for a in np.linspace(start,end,100):
  e=X*cos(a)+Z*sin(a)
  rows.append([C+e*(333+r*cos(b))+Y*r*sin(b) for r,g in [(30,1),(26,-1)] for b in np.linspace(-1.18*g,1.18*g,15)])
 loft(rows)
 for angle in [start,end]:
  e=cos(angle)*X+sin(angle)*Z
  tube([C+e*(333+28*cos(b))+Y*28*sin(b) for b in np.linspace(-1.18,1.18,26)],2.25,12,1)
 a=3.17 if front else 2.785
 e=X*cos(a)+Z*sin(a)
 for j in [-1,1]:
  tube([C+j*Y*(47 if front else 61),C+j*Y*(45 if front else 55)+55*e,C+j*Y*31+343*e,C+j*Y*26+354*e,C+j*Y*15+361*e,C+365*e],4.3,12,5)
  rod(C+e*344+j*Y*23,C+e*344+j*Y*36,5,14,1)
 if front:
  for j in [-1,1]:
   tube([[L,j*47,350,10],[1168,j*45,445,12],[1119,j*41,565,15],[1066,j*38,670,17],[1050,j*19,678,19],[1050,0,678,19]],None,20)
   rod(C+j*Y*39,C+j*Y*51,17,24,1)
   rod(C+j*Y*35,C+j*Y*41,13,24,1)
 else:
  for j in [-1,1]:
   rod(C+j*Y*55,C+j*Y*66,22,28,2)
   tube([[0,j*60,350],[56,j*59,323],[350,j*40,295],[555,j*27,281]],12,16)
   tube([[0,j*60,350],[159,j*41,570],[224,j*36,665],[277,j*19,740],S],9.7,18)
   tube([[0,j*60,350,20],[14,j*60,333,16],[43,j*58,325,12]],None,20)
lower=A([488.,0,296])
rod(lower,S+s*25,17,28)
tube([lower+Z*20,lower,lower+X*25-Z*10,B],18,24);rod(S,H,15.7,36);rod(B-30*X,D+h*39,18.4,32)
rod(B-44*Y,B+44*Y,29,36,2)
rod(D-h*26,H+h*54,21,32)
for a,d in [(D,h),(H+h*48,-h),(S+s*25,s)]:
 rod(a-6*d,a+8*d,24,32,2)
rod(S,S+s*131,14.5,24);T=S+s*131
rod(T-12*s,T+5*s,29,24,3)
rod(H,H+124*h,15,24)
tube([H+h*94,H+h*115,[1002,0,923],[1049,0,970]],16,24)
M=A([1049,0,970])
rod(M-15*Y,M+15*Y,25,32,3)
rod(M-12*Y-18*Z,M+12*Y-18*Z,9,18,1)
rod(M-16*Y-18*Z,M+16*Y-18*Z,5,6,1)
rod(M+23*Z,M+26*Z,6,12,1)
def radial(a):return X*cos(a)+Z*sin(a)
# dual rim brakes in wheel-local coordinates
anchors=[]
for front in [False,True]:
 C=(L if front else 0)*X+350*Z
 e=radial(1.808 if front else 1.074)
 t=np.cross(e,Y)
 def bp(y,r,l=0):return C+y*Y+r*e+l*t
 for j in [-1,1]:
  d=Y*j
  a=bp(j*19,296)
  rod(a-26*t,a+26*t,7,14,1)
  rod(a+5*d-23*t,a+5*d+23*t,8,16,1.5)
  rod(a,a+35*d,6,14)
  rod(a+23*d,a+37*d,10,24,1.5)
  rod(a+36*d,a+41*d,7,6,1)
  rod(a+39*d,a+42*d,4.5,16,.5)
  ring(a+36.5*d,9.2,1.3,24,8)
  # caliper arms
  z=j*6
  pts=[(42,284,7),(43,296,13),(42,321,9),(43,344,9),(33,362,10),(17,371,9),(0,374,10),(-19,370,8),(-39,357,7)]
  tube([[*bp(j*y,r,z),w] for y,r,w in pts],None,18,5)
  rod(bp(j*42,296,z),bp(j*42,296),11,20,1)
  rod(bp(0,374,z),bp(0,374,z*2),11,20,1)
  o=bp(j*42,348,z)
  rod(o-11*Y,o+11*Y,7,20,1)
  rod(o-13*Y,o+13*Y,4.5,12,.6)
 a=bp(-39,357,-1 if front else -15)
 tube([bp(-39,353,-6),a,a+e*16],6)
 lat(a,e,[(10,6),(16,6),(17,10),(26,10),(27,6),(36,6),(37,5)],16)
 anchors.append(a+e*34)
 rod(bp(0,374,-19),bp(0,374,19),6,8,1)
 if front:
  tube([bp(0,374),bp(0,374,26),D+8*h],10,16)
 else:
  tube([bp(0,374),bp(0,374,-28),[213,0,665]],9,16)
  rod([213,-35,665],[213,35,665],10,16)
# crown and headset stack
rod([1052,-30,680],[1052,30,680],20,28,4)
for c,d in [(D,-h),(H+h*48,h)]:
 lat(c,d,[(4,21),(9,22),(11,21),(12,18),(18,19),(20,18)],32)
rod(H+h*66,H+h*74,20,12,1)
rod(H+h*54.3,H+h*59,23.25,32,1)
rod(D-h*10,D-h*7,23,32,1)
# saddle post clamp
a=S+24*s-14*X
rod(a-23*Y,a+23*Y,8.8,16,1)
rod(a-27*Y,a+27*Y,6.5,6,1)
rod(a-28*Y,a+28*Y,4,12,.5)

for j in [-1,1]:
 def bar(x,y,z):return A([x,y*j,z])
 tube([M+5*j*Y,bar(1049,62,970),bar(1049,113,978),bar(1046,173,1003),bar(1036,229,1026),bar(1027,276,1035),bar(1015,330,1035),bar(979,515,1020)],14.7,28,8)
 g=bar(979,515,1020);d=unit(bar(39,-216,17))
 rod(g+d*3,g+151*d,19.4,36,2)
 rod(g+151*d,g+182*d,20,32,2)
 p=g+165*d
 q=p+bar(24,-8,-50)
 loft([p+X*x-Z*l+circle(24,X*r,-Y*w) for l,x,r,w in [(2,0,19,14),(19,4,15,14),(31,11,12,14),(46,19,13,16),(55,22,11,16)]])
 rod(q-17*d,q+26*d,11,24,2)
 tube([q,q+bar(5,41,2),q+bar(8,95,-6),q+bar(5,132,-21),q+bar(-4,151,-34)],7,14)
 ball(q+bar(-4,151,-34),8,18)
 a=p+bar(9,0,-26)
 rod(a-15*Y,a+15*Y,7,18,1);rod(a-18*Y,a+18*Y,4,12,1)
 lat(g,d,[(-2,14),(-1,17),(1,19),(5,19.5),(7,18)],28)
 rod(q+17*d,q+40*d,7.3,18,1)
 rod(q+24*d,q+32*d,8,12,1)
 rod(a-20*Y,a+20*Y,3,8,.5)
 if j<0:tube([q+38*d,[1061,-285,982],[1076,-260,972],[1088,-224,941],[1071,-170,895],[1030,-120,850],[969,-75,814],[904,-40,791],[859,-19,781],[797,-16,777],[431,-16,766],[310,-17,761],[247,-26,750],anchors[0]],3.4,14,10)
 else:tube([q+38*d,[1031,258,963],[1027,165,897],[1068,45,811],[1100,-21,757],anchors[1]],3.4,14,9)
for x in [423,824]:
 c=S+(H-S)*((x-S[0])/(H[0]-S[0]))
 rod(c,c+13*X,18,32,1)
 c=c-16*Y-5*Z
 rod(c,c+13*X,5,16,1)
 rod(c+6*X,c+6*X-6*Y,2.5,10,.4)
# saddle
loft([A([x*.97+8,0,z-6])+circle(40,Y*w,Z*t) for x,w,z,t in smooth([[84,3,966,2],[94,58,966,16],[111,99,961,32],[160,109,954,40],[217,92,948,41],[290,56,953,30],[374,36,964,24],[404,24,960,18],[412,2,958,2]],4)])
for j in [-1,1]:
 tube([[110,j*68,951],[158,j*54,897],[219,j*29,894],[295,j*24,901],[350,j*23,937]],5)
 for x,y,z in [(140,106,955),(194,104,937),(384,31,953)]:ball([x,j*y,z],[8.5,7,8.5],22)
rod(T-34*Y+10*Z,T+34*Y+10*Z,14,28,2)
for j in [-1,1]:
 c=T+j*31*Y+Z*10
 rod(c-7*Y,c+7*Y,10,6,1)
 rod(c-9*Y,c+9*Y,5,16,.7)
 # short suspension springs over rails
 c=203*X+j*34*Y+894*Z
 rod(c-Z*3,c+Z*2,15,24,1)
 rod(c+Z*14,c+Z*19,15,24,1)
 tube([c+12*(X*cos(a)+Y*sin(a))+Z*(1+14*a/(4*pi)) for a in np.linspace(0,4*pi,53)],2.8,10,1)
# transmission
G=B-61*Y;R=350*Z-45*Y
def teeth(c,r,N,inner,phase):
 rows=[]
 for i in range(N):
  for t,u in [(-.5,-4),(-.32,-3),(-.21,0),(-.11,4),(.11,4),(.21,0),(.32,-3)]:
   e=radial((i+t)*2*pi/N+phase)
   rows.append([c+e*l+Y*w for l,w in [(inner,-2),(inner+1,-3),(r+u-1,-3),(r+u,-2),(r+u,2),(r+u-1,3),(inner+1,3),(inner,2)]])
 loft(rows,True)

lat(G,Y,[(-5,81),(-4,85),(4,85),(5,81),(4,79),(-4,79)],96,True, ) 
rod(G-9*Y,G+9*Y,25,36,2)
for a in angles(5)+pi/2:
 e=radial(a);t=radial(a+pi/2)
 loft([G+l*e+circle(20,Y*w,t*b) for l,b,w in [(12,23,7),(23,18,7),(36,13,7),(53,11,7),(65,13,7),(73,19,7),(77,24,6),(79,31,5)]])
 p=G+e*68
 for j in [-1,1]:
  rod(p+j*Y*3,p+j*Y*9,7.4,20,1)
  rod(p+j*Y*9,p+j*Y*10.5,4.5,12,.6)
# tangent spans and sprocket arcs 
delta=G-R
u=unit(delta-Y*(delta@Y));v=np.cross(u,Y)
alpha=acos(-57.6/(delta@u))
def normal(a):return u*cos(a)+v*sin(a)
span=np.linalg.norm(G-R+57.6*normal(alpha))
total=2*span+192*alpha+76.8*(pi-alpha)
def chain(t):
 if t<span:return (R+38.4*normal(alpha))*(1-t/span)+(G+96*normal(alpha))*t/span
 t-=span
 if t<192*alpha:return G+96*normal(alpha-t/96)
 t-=192*alpha
 if t<span:return (G+96*normal(-alpha))*(1-t/span)+(R+38.4*normal(-alpha))*t/span
 return R+38.4*normal(-alpha-(t-span)/38.4)
N=round(total/(2*15.08))*2
theta=atan2(u[2],u[0])
# Centre a roller at the outermost point of each arc. A half-tooth
# phase puts the tips between adjacent rollers.
teeth(G,96,40,82,theta+pi/40)
teeth(R,38.4,16,15,theta+pi+pi/16)
for i in range(N):
 p=chain((total*i/N+span+96*alpha)%total);q=chain((total*(i+1)/N+span+96*alpha)%total)
 rod(p-4.5*Y,p+4.5*Y,4,12)
 rod(p-10*Y,p+10*Y,2.6,16,.5)
 e=unit(q-p);t=np.cross(e,Y);l=np.linalg.norm(q-p)
 for j in [-1,1]:
  c=p+j*Y*(5.3+2.12*(i%2))
  rod(p+j*Y*8,p+j*Y*9,3.45,14,.3)
  rows=[]
  for x,w in [(-5.55,.6),(-5,2.6),(-3.3,4.6),(-1,5.7),(1.7,5.4),(5,4.1),(l/2,3.8),(l-5,4.1),(l-1.7,5.4),(l+1,5.7),(l+3.3,4.6),(l+5,2.6),(l+5.55,.6)]:
   rows.append([c+x*e+y*Y+z*t for y,z in [(-1,.42-w),(-.6,-w),(.6,-w),(1,.42-w),(1,w-.42),(.6,w),(-.6,w),(-1,w-.42)]])
  loft(rows)
# rounded rectangles, tubular pedal cages
def rect(a,b,r,n=5):
 return [(i*(a-r)+r*cos(t),j*(b-r)+r*sin(t)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(k*pi/2,(k+1)*pi/2,n)]
def cage(c,z):
 loft([[c+X*x+Y*y+Z*(z+h) for x,y in rect(47-w,47-w,11-w*.6,8)] for w,h in [(1,-3),(0,-2),(0,2),(1,3),(8,3),(9,2),(9,-2),(8,-3)]],True)
for j in [-1,1]:
 p=B+j*Y*84;q=p+j*(-127*X+155*Z)+6*Z
 rod(B+j*Y*10,p,16,28)
 e=unit(q-p);t=np.cross(e,Y)
 loft([p+(np.linalg.norm(q-p)/201)*x*e+circle(24,Y*w,t*r) for x,r,w in [(-16,5,5),(-13,13,9),(-6,19,10),(4,20,10),(25,16,10),(55,14,10),(177,14,10),(201,15,10),(209,13,9),(215,7,6)]])
 for a,r in [(p,20),(q,15)]:
  rod(a-10*Y,a+10*Y,r,28,2)
 rod(p,p+j*Y*14,11,32,1.5)
 ring(p+j*Y*10,12,1.3,36,10)
 rod(q,q+j*Y*12,10,20,1)
 rod(q,q+j*Y*108,9,20,1)
 c=q+j*Y*57
 rod(c-50*Y,c+50*Y,11,24,1)
 for k in [-1,1]:
  cage(c,k*10)
  for l in [-1,1]:
   o=c+k*38*X+l*38*Y
   rod(o-10*Z,o+10*Z,8,20)
   rod(o-10*Z-7*k*X,o+10*Z-7*k*X,6,16)
   rod(o-10*Z-7*l*Y,o+10*Z-7*l*Y,6,16)
   for m in [-1,1]:
    for dx,dy in [(0,0),(-20*k,2*l),(3*k,-26*l)]:
     a=o+dx*X+dy*Y+m*13*Z
     rod(a,a+m*2.5*Z,3.6,10,.6)
  o=c+k*42*X
  rod(o-10*Z,o+10*Z,4,12)
# folded stand
p=A([416,62,221]);q=A([44,54,260])
rod(p,p-52*Y,15,24,1)
tube([p-26*Y,p-26*Y+30*Z,[436,36,289]],12,18)
rod(p,p+7*Y,10,6,1)
rod(p,q,9,16);rod(p,p+.28*(q-p),13,20,2)
rod(q,q+.11*(p-q),12,20,2)
with open('../out/model.obj','w') as f:
 f.writelines('v %.5f %.5f %.5f\n'%tuple(v) for v in V)
 f.writelines('f '+' '.join(map(str,i))+'\n' for i in F)
