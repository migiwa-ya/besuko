import numpy as np
N=np.linalg.norm
def unit(x):return x/N(x)
def blend(a,b,k):return np.minimum(a,b)-.25/k*np.maximum(k-abs(a-b),0)**2
def cubic(t,rows):
 a=np.array(rows,float);x=a[:,0];y=a[:,1:]
 m=np.gradient(y,x,axis=0)
 i=np.clip(np.searchsorted(x,t)-1,0,len(x)-2)
 h=(x[i+1]-x[i])[...,None];s=np.clip((t-x[i])[...,None]/h,0,1)
 return (y[i]*(1+2*s)+h*m[i]*s)*(1-s)**2+(y[i+1]*(3-2*s)-h*m[i+1]*(1-s))*s*s
# z, x,y, half width, depth, arch
sections=[[0,0,0,35.3,31,0],[35,-1,0,31.6,28,0],[59,-1,0,31.4,27,1],[68,-1,0,32,27,2],[78,-1,0,34,26,3],[94,-3,1,38.5,23,6],[110,-7,1,43,21,9],[127,-13,1,40,19,11],[139,-15,0,41,18,11],[149,-15,0,41,17,10],[158,-12,-1,34,16,8],[166,-12,-2,26,13,6],[172,-11,-3,18,9,4],[176,-10,-4,10,4,2],[178,-10,-4,1,1,0]]
fingers=[
[[-4,3,156,14],[-4,-9,178,12.3],[6,-21,205,12.4],[16,-29,212,11.2],[26,-35,218,11],[41,-46,218,9.3]],
[[-21,1,154,13],[-24,-10,174,11.7],[-25,-25,200,11.8],[-16,-40,201,11],[-2.5,-55,199,10.4],[16.6,-68,186.5,9.35]],
[[-39,-4,144,12],[-40,-16,162,11],[-40,-30,177,11.2],[-32,-44,175,10.6],[-19,-56,172,9.7],[-1.6,-66,157,8.45]],
[[-49,-10,134,10],[-50,-23,139,9.1],[-47,-38,146,9],[-42,-45,146,8],[-34,-51,146,8.35],[-19.9,-57,135,7.15]],
[[23,-9,94,17],[44.5,-19,121,16],[53,-31,133,12.5],[57,-43,150,13],[52,-49,154,11.1],[48.6,-58,163,10.2]]]
H=.64
axes=[np.arange(a,b,H,dtype=np.float32) for a,b in [(-72,80),(-90,45),(-4,238)]]
X,Y,Z=[x.reshape([len(x) if j==i else 1 for j in range(3)]) for i,x in enumerate(axes)]
cx,cy,w,d,arch=cubic(Z,sections).astype('f').transpose(3,0,1,2)
u=(X-cx)/w
v=(Y-cy+arch*np.minimum(u*u,1.4))/d
p=2.1+.4*np.exp(-((Z-144)/34)**2)
field=np.maximum(((abs(u)**p+abs(v)**p)**(1/p)-1)*d,Z-177)
def region(lo,hi):
 sl=tuple(slice(*np.searchsorted(t,[a,b])) for t,a,b in zip(axes,lo,hi))
 return sl,np.ix_(*(t[s] for t,s in zip(axes,sl)))
def oval(c,r,ang,k):
 c=np.array(c);sl,(x,y,z)=region(c-max(r)-k,c+max(r)+k)
 x=x-c[0];y=y-c[1];z=z-c[2];a=np.sin(ang);b=np.cos(ang)
 f=(((x*b-z*a)/r[0])**2+(y/r[1])**2+((z*b+x*a)/r[2])**2)**.5
 field[sl]=blend(field[sl],(f-1)*min(r),k)
oval([22,-19,104],[22,19,35],.48,11)
oval([-31,-17,105],[17,14,34],-.43,9)
oval([21,-6,117],[11,12,22],-.75,10)
for j,rows in enumerate(fingers):
 last=None
 for i,(a,b) in enumerate(zip(np.array(rows),np.array(rows[1:]))):
  R=max(a[3],b[3])+14
  sl,xyz=region(np.minimum(a,b)[:3]-R,np.maximum(a,b)[:3]+R)
  l=b-a;q=[x-c for x,c in zip(xyz,a)]
  t=np.clip(sum(x*c for x,c in zip(q,l))/sum(l[:3]**2),0,1)
  f=np.sqrt(sum((x-t*c)**2 for x,c in zip(q,l)))-a[3]-l[3]*t
  if i==0: F=np.full_like(field,99)
  F[sl]=blend(F[sl],f,2.8)
 field=blend(field,F,2+6*np.clip(((142 if j==4 else rows[0][2]+16)-Z)/14,0,1).astype('f'))
field=np.maximum(field,-Z)
# dual grid
shape=np.array(field.shape);step=np.array([shape[1]*shape[2],shape[2],1])
S=field<0
# remove ambiguous alternating signs on lattice faces
for _ in range(3):
 for i in range(3):
  a=np.moveaxis(S,i,0)
  b=np.moveaxis(field,i,0)
  t=a[:,:-1,:-1]
  idx=np.where((t==a[:,1:,1:])&(t!=a[:,1:,:-1])&(t!=a[:,:-1,1:]))
  for u0,v0,w0 in zip(*idx):
   g=b[u0,v0:v0+2,w0:w0+2]
   k=np.argmin(abs(g))
   g.flat[k]*=-1
   a[u0,v0:v0+2,w0:w0+2]=g<0
edges=[]
for i in range(3):
 a,b,c=np.nonzero(np.diff(S,axis=i))
 e=(a*step[0]+b*step[1]+c).astype('i')
 j,k=np.roll(step,-i)[1:]
 edges.append((e,np.array([e,e-j,e-j-k,e-k]).T))
cells,inv=np.unique(np.concatenate([q for e,q in edges]),return_inverse=True)
Q=inv.reshape(-1,4)
neg=~S.ravel()[np.concatenate([e for e,q in edges])]
Q[neg]=Q[neg,::-1]
P=np.array(np.unravel_index(cells,shape)).T*H+np.array([a[0] for a in axes])
f=field.ravel()
offset=np.zeros_like(P);count=np.zeros(len(P))
for i in range(3):
 j,k=np.roll(step,-i)[1:]
 for r in [0,j,k,j+k]:
  a=f[cells+r];b=f[cells+r+step[i]]
  m=(a<0)!=(b<0)
  offset[m,i]+=a[m]/(a[m]-b[m])
  for h in range(3):
   if h!=i and r in (step[h],j+k):offset[m,h]+=1
  count+=m
P+=H*offset/count[:,None]
src=Q.ravel();dst=np.roll(Q,1,axis=1).ravel()
deg=np.bincount(src)
def smooth(P,n):
 for _ in range(n):
  P=P*.4+.6*np.stack([np.bincount(src,x[dst])/deg for x in P.T],1)
 return P
P=smooth(P,13)
print(len(P),len(Q)*2)
# detail
def G(x):return np.exp(-x*x)
def ramp(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def local(v):return np.sum(v*v,axis=1)
# knuckle relief, flexion and extension folds
for j,rows in enumerate(fingers):
 a=np.array(rows,float)
 for k in ([1,3] if j==4 else [2,4]):
  c=a[k,:3];R=a[k,3]
  m=local(P-c)<(2.05*R)**2
  V=P[m]-c
  U=unit(c-a[k-1,:3]);W=unit(a[k+1,:3]-c)
  T=unit(U+W)
  D=unit(U-W)
  if j==0 and k==4:D=unit(np.cross(np.cross(T,[0,0,1]),T))
  B=np.cross(T,D)
  t=V@T;s=V@B;h=V@D
  r=np.hypot(s,h)
  out=ramp((h/R+.45)/1.05)
  inside=ramp((-h/R-.15)/.55)
  fade=ramp((2*R-N(V,axis=1))/(R*.6))*ramp((1.56*R-r)/(R*.42))
  l=t+.024*s*s+.095*s
  val=(.52*G((t+1)/5.4)+.32*G((s-4)/3)*G(t/5))*out
  val+=.26*G(t/3.6)*(s/R)**2
  for n in [-1,0,1]:
   val-=out*(.58 if n==0 else .41)*G((l+n*2.4+.32*np.sin(s*.57+n))/.86)*G(s/(R*1.15))
  val-=inside*(1.12*G((t-.017*s*s)/1.17)+.46*G((t+2.1-.14*s)/.83))
  val+=inside*.64*(G((t-4)/3)+G((t+4)/3))
  if j==4 and k==1:val*=.21
  P[m]+=(V-t[:,None]*T)*((fade*val)/np.maximum(1,r))[:,None]
for j,rows in enumerate(fingers):
 a=np.array(rows,float)
 end=a[-1,:3];R=a[-1,3]
 T=unit(end-a[-2,:3])
 A=unit(np.array([[.06,-1,.91],[.32,-1,.36],[.42,-1,.32],[.38,-1,.31],[.71,-.9,.24]][j]))
 if j==0:T=unit(T+np.array([0,.25,.36]))
 B=unit(np.cross(T,A));L=np.cross(A,B)
 m=local(P-end)<(R*2.1)**2
 q=P[m]-end
 x=q@B;y=q@L+R*.08;z=q@A
 t=((abs(x)/(.59*R))**3.1+(abs(y)/(.84*R))**3.1)**(1/3.1)
 target=R*.984-.42*x*x/R-.32*y*y/R+.025*y
 dz=(target-z)*ramp((1.15-t)/.27)-.64*G((t-1.035)/.092)+.22*G((t-1.17)/.1)
 P[m]+=A*(dz*ramp((z/R-.3)/.32))[:,None]
 # taper the fingertip and expand the soft pad
 tip=ramp((q@T+R*1.1)/(1.9*R))
 P[m]-=(A*z[:,None]*.094+B*x[:,None]*.055)*tip[:,None]
# projected relief on palm and dorsum
x,y,z=P.T.copy()
front=ramp((-y-4)/11)*ramp((y+49)/12)
back=ramp((y+6)/13)
def ridge(rows,width,height,vertical=True,mask=front):
 a,b=(z,x) if vertical else (x,z)
 lo=rows[0][0];hi=rows[-1][0]
 i=(a>lo)&(a<hi)&(mask>0)
 c=cubic(a[i],rows)[:,0]
 slope=np.interp(a[i],np.array(rows)[:,0],np.gradient(np.array(rows)[:,1],np.array(rows)[:,0]))
 dist=(b[i]-c)/np.sqrt(1+slope*slope)
 h=np.sin(np.pi*(a[i]-lo)/(hi-lo))**1.2
 P[i,1]+=mask[i]*h*height*G(dist/width)
def fold(rows,width,h,vertical=True,mask=front):
 ridge(rows,width,h,vertical,mask)
 ridge(rows,width*3.2,h*.63,vertical,mask)
fold([[72,15],[86,4],[105,-1],[123,-2],[138,-1],[149,9],[154,13]],1.22,1.34)
fold([[-56,108],[-42,113],[-27,121],[-13,137],[-2,156],[1,173]],.99,1.14,False)
fold([[-36,89],[-24,107],[-14,123],[0,142],[12,151]],.96,1.03,False)
fold([[72,-22],[91,-16],[108,-15],[127,-16],[143,-12]],.72,.65)
fold([[-32,68],[-19,64],[-7,64],[8,69],[26,73]],1.05,.68,False)
fold([[-31,62],[-13,59],[1,61],[25,69]],.84,.34,False)
fold([[22,136],[33,135],[46,128],[57,116]],1,.54,False)
fold([[31,139],[44,136],[59,125]],.8,.78,False)
fold([[-17,178],[-7,175],[11,176]],1.05,1.48,False)
fold([[-17,180],[-4,178],[10,179]],.78,.8,False)
fold([[-57,124],[-48,128],[-39,133],[-28,143]],.88,.93,False)
ridge([[17,4],[45,3],[61,2],[71,0]],2.6,-1.75)
ridge([[21,14],[44,15],[72,20]],2.8,-1.7)
ridge([[22,-7],[48,-7],[64,-12]],4,-1)
ridge([[64,-10],[73,-10],[84,-11]],14,-2.7)
for j,(xx,zz) in enumerate([(-5,157),(-22,157),(-39,146),(-51,137)]):
 base=-7-j*4
 line=[[75,base],[99,.62*base+.38*xx],[zz-13,xx+1],[zz+9,xx]]
 ridge(line,3.3,1.45,True,back)
 ridge(line,7,1.05,True,back)
 P[:,1]+=back*3.7*G((x-xx)/9)*G((z-zz)/11)
ridge([[70,9],[92,19],[112,41],[124,49]],4,3.1,True,ramp((y+19)/9))
ridge([[19,-4],[60,-3],[93,-7]],4.5,2,True,back)
ridge([[32,-21],[66,-26],[98,-30]],5,2,True,back)
P[:,1]+=(2*G((x+28)/7)*G((z-64)/9)+2*G((x-21)/8)*G((z-69)/9))*back
# volar pads
P[:,1]-=front*(3.6*G((x-20)/16)*G((z-101)/18)+3.2*G((x+37)/13)*G((z-104)/19)+2.1*G((x+16)/15)*G((z-74)/9))
P[:,1]+=front*2.7*G((x+10)/16)*G((z-123)/17)
fold([[-28,72],[-14,69],[-2,69],[14,74]],.9,.44,False)
fold([[-15,104],[-4,91],[7,81],[20,78]],.82,.5,False)
fold([[-54,111],[-43,116],[-32,121],[-22,129]],.8,.5,False)
fold([[21,137],[33,132],[45,124],[52,113]],.87,.36,False)
fold([[-14,163],[-3,159],[10,160]],.9,.56,False)
fold([[84,-33],[95,-29],[105,-25],[119,-20]],.9,.4)
# soften the hollow between the metacarpals
P[:,1]-=front*2.4*G((x+20)/24)*G((z-150)/12)
P[:,1]-=front*1.4*G((x+3)/10)*G((z-166)/6)
# short secondary creases
fold([[-51,101],[-41,105],[-35,109],[-30,116]],.83,.52,False)
fold([[85,11],[92,7],[104,5],[114,3]],.9,.43)
fold([[79,22],[84,14],[92,9],[99,7]],.91,.51)
fold([[72,-15],[80,-12],[93,-8],[99,-8]],.8,.43)
fold([[-28,66],[-18,62],[-9,60],[-3,61]],.81,.44,False)
fold([[26,88],[34,95],[39,106]],1,.15,False)
fold([[-39,117],[-29,122],[-18,132],[-12,141]],.78,.45,False)
# soften wrist and heel
P[:,0]+=.8*G((x+58)/14)*G((z-128)/18)-1.8*G((x-48)/16)*G((z-103)/12)
P[:,0]+=.9*G((x+46)/12)*G((z-97)/12)
P[:,0]-=.65*G((z-66)/16)
# silhouette corrections in the reference pose
x,y,z=P.T.copy()
web=G((x-20)/14)*G((z-146)/9)
P[:,0]-=3.8*web
P[:,0]+=2.55*G((x-9)/10)*G((z-163)/10)*ramp((y+43)/17)
P[:,0]+=2.35*G((x-57)/9)*G((z-123)/8)
P[:,0]-=1.4*G((x-49)/10)*G((z-110)/7)
P[:,0]-=1.1*G((x+53)/10)*G((z-118)/7)
P[:,0]+=.75*G((x+47)/9)*G((z-105)/7)
P[:,0]-=.48*G(z/36)
P[:,0]+=1.1*G((x+34)/8)*G((z-78)/10)-1.1*G((x-34)/8)*G((z-82)/8)
P[:,0]+=1.15*G((x-62)/8)*G((z-147)/9)
P[:,0]+=1.15*G((x-42)/7)*G((z-134)/7)
P[:,2]-=1.45*G((x-52)/9)*G((z-171)/9)
P[:,0]-=.95*G((x+53)/9)*G((z-141)/10)
for xx,yy,zz,dx,dz in [(16,-68,186,-.95,-.6),(-2,-66,157,-1.4,-1.15),(-20,-57,135,-1.8,-1.45)]:
 a=G((x-xx)/16)*G((y-yy)/18)*G((z-zz)/15)
 P[:,0]+=dx*a
 P[:,2]+=dz*a
P[:,2]+=1.4*G((x+31)/11)*G((y+33)/13)*G((z-208)/9)
P[:,2]+=1.45*G((x+36)/10)*G((y+34)/15)*G((z-186)/7)
P[:,2]+=ramp((x-29)/19)*ramp((z-191)/15)*(1.6+1.15*G((z-214)/8))
P[:,2]-=.68*G((x-24)/9)*G((z-228)/7)
P[:,0]+=.6*ramp((x-35)/11)*ramp((z-200)/12)
P[:,1]-=1.35*G((x+3)/12)*G((z-174)/4)*front
P=smooth(P,1)
P[:,2]-=P[:,2].min()
P*=230/P[:,2].max()
with open('../out/model.obj','w') as file:
 np.savetxt(file,P,'v %.5f %.5f %.5f')
 np.savetxt(file,Q+1,'f %d %d %d %d')
