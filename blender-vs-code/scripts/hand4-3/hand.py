import numpy as np
A=np.array
def unit(x):return x/np.linalg.norm(x)
def blend(a,b,k):return np.minimum(a,b)-np.maximum(k-abs(a-b),0)**2/(4*k)
def g(x):return np.exp(-x*x)
def interp(z,table):
 t=A(table,float);u=t[:,0];v=t[:,1:]
 m=np.gradient(v,u,axis=0)
 i=np.clip(np.searchsorted(u,z)-1,0,len(u)-2)
 h=u[i+1]-u[i];s=np.clip((z-u[i])/h,0,1)
 return [p[i]+(p[i+1]-p[i])*s*s*(3-2*s)+s*(1-s)*h*((1-s)*d[i]-s*d[i+1]) for p,d in zip(v.T,m.T)]
# z, x centre, width radius, palm and back
sections=[
 (0,-1,33.6,-30,30),(35,0,29.5,-26,27),(54,0,29.5,-24,26),(65,0,30,-24,25),
 (76,0,32,-24,24),(92,-3,38,-23,22),(110,-5,40,-20,21),(128,-11,36,-17,20),
 (146,-15,31,-15,19),(159,-9,27,-14,17),(169,4,26,-10,12),(173,10,18,-7,8)]
def palm(x,y,z):
 c,w,l,r=interp(z,sections)
 u=(x-c)/w
 v=(y-(l+r)*.5-3*u*g((z-144)/42))/((r-l)*.5)
 n=2.27+.48*g((z-143)/42)
 d=((abs(u)**n+abs(v)**n)**(1/n)-1)*((w+(r-l)*.5)*.5)
 d=-blend(-d,-(z-155-.35*x)*.84,11)
 return d
# skeleton
digits=[
 [(4,2,153,13),(2,-7,172,11.8),(11,-23,196,11.7),(23,-38,209,10.6),(31,-51,214,9.3),(45,-68,221,9.1)],
 [(-11,2,151,13),(-14,-10,173,12),(-15,-26,194,11.9),(-8,-41,198,10.7),(0,-54,203,10.4),(18,-64,197,9.6)],
 [(-30,1,145,11),(-34,-14,160,11),(-30,-30,174,11.4),(-22,-45,178,10.2),(-14,-56,179,9.7),(0,-65,170,8.6)],
 [(-42,-2,132,9),(-42,-16,140,9.1),(-39,-33,147,9.6),(-33,-44,149,8.4),(-28,-49,150,8.1),(-18,-55,142,7.1)],
 [(28,-15,94,17),(46,-22,119,14),(53,-30,134,12.1),(57,-37,152,12.7),(56,-43,157,12),(51,-52,169,11.4)]]
pads=[(24,-23,100,20,13,35,.42),(-26,-17,102,16,10,37,-.36),(29,-13,115,23,11,20,-.75)]
def pad(x,y,z,a,b,c,w,h,l,t):
 X=x-a;Z=z-c
 return (np.sqrt(((X-t*Z)/w)**2+((y-b)/h)**2+(Z/l)**2)-1)*h
def finger(x,y,z,t):
 d=1000
 for a,b in zip(t,t[1:]):
  X=x-a[0];Y=y-a[1];Z=z-a[2]
  i,j,k,r=np.subtract(b,a);L=i*i+j*j+k*k
  s=np.clip((X*i+Y*j+Z*k)/L,0,1)
  q=np.sqrt((X-i*s)**2+(Y-j*s)**2+(Z-k*s)**2)-a[3]-r*s
  d=blend(d,q,1.6)
 return d
def field(x,y,z):
 d=palm(x,y,z)
 for p in pads:d=blend(d,pad(x,y,z,*p),8)
 for i,t in enumerate(digits):
  d=blend(d,finger(x,y,z,t),np.clip((176-z)*.55,2.5,9) if i<2 else np.clip(((165,150,149)[i-2]-z)*.55,2.4,10))
 return np.maximum(d,-z)
# surface nets
step=.66
axes=[np.arange(a,b,step) for a,b in [(-60,75),(-95,45),(-2,245)]]
x,y,z=axes
D=np.stack([field(x[:,None],y[None,:],h) for h in z],axis=2)
# smooth transitions across narrow interdigital spaces
for k in range(3):
 M=np.moveaxis(D,k,0)
 M[3:-3]=(.25*M[3:-3]+.17*(M[2:-4]+M[4:-2])+.13*(M[1:-5]+M[5:-1])+.075*(M[6:]+M[:-6]))
# remove diagonal voxel contacts before forming dual faces
for repeat in range(10):
 count=0
 for k in range(3):
  M=np.moveaxis(D,k,0)
  b=M<0
  a=b[:,:-1,:-1];c=b[:,1:,1:];d=b[:,1:,:-1];e=b[:,:-1,1:]
  ix=np.where((a==c)&(d==e)&(a!=d))
  if len(ix[0]):
   count+=len(ix[0])
   i,j,h=ix
   for l,m in [(0,0),(1,0),(0,1),(1,1)]:
    v=M[i,j+l,h+m]
    M[i,j+l,h+m]=np.minimum(v,-.08)
 if not count:break
B=D<0
index=np.zeros(D.shape,int)
faces=[];hits=[]
for k in range(3):
 e=np.eye(3,dtype=int)
 p=np.array(np.where(np.diff(B,axis=k))).T
 f=p[:,None,:]-A([e[k]*0,e[(k+1)%3],e[(k+1)%3]+e[(k+2)%3],e[(k+2)%3]])
 mask=~B[tuple(p.T)]
 f[mask]=f[mask,::-1]
 index[tuple(f.reshape(-1,3).T)]=1
 faces.append(f)
 a=D[tuple(p.T)];b=D[tuple((p+e[k]).T)]
 hits.append(p+e[k]*(a/(a-b))[:,None])
index[index>0]=np.arange(1,index.sum()+1)
F=index[tuple(np.concatenate(faces).transpose(2,0,1))]-1
P=np.stack([np.bincount(F.ravel(),np.repeat(q,4))/np.bincount(F.ravel()) for q in np.concatenate(hits).T],1)*step+[a[0] for a in axes]
def avg(p):
 return np.stack([np.bincount(F.ravel(),q[np.roll(F,1,axis=1)].ravel())/np.bincount(F.ravel()) for q in p.T],1)
for i in range(14):
 weight=.65*np.clip(P[:,2:3]*.29+.13,.13,1)
 P+=(avg(P)-P)*weight
# soften the first web space
weight=.75*g((P[:,0]-25)/13)*g((P[:,2]-137)/12)
for i in range(24):P+=(avg(P)-P)*weight[:,None]
P[:,2]-=P[:,2].min()
# muscle, tendon and crease relief
x,y,z=P.T.copy()
front=np.clip((-y-4)/11,0,1)
back=np.clip((y-2)/12,0,1)
rel=0.
for a,h,b in [(8,156,3),(-12,153,-6),(-30,144,-10),(-42,133,-18)]:
 rel+=3.3*g((x-a)/8)*g((z-h)/8)
 axis=b+(a-b)*(z-77)/(h-77)
 rel+=(1.5*g((x-axis)/3.2)+1.05*g((x-axis)/7))*g((z-(h+80)/2)/38)
rel+=2.6*g((x+23)/6)*g((z-68)/9)
rel+=1.3*g((x+5+.12*(z-57))/4)*g((z-49)/28)
rel+=1.1*g((x+14-.12*(z-64))/4)*g((z-58)/21)
rel+=2.3*g((x-19-.87*(z-80))/4.3)*g((z-94)/21)
P[:,1]+=rel*back
r=1.5*g((x-9-.07*(z-65))/3.5)*g((z-53)/23)+1.15*g((x-19-.13*(z-65))/3)*g((z-51)/21)
r+=2.2*g((x+5)/17)*g((z-75)/9)
r+=3*g((x+10)/21)*g((z-146)/14)
def crease(d,w,h):
 return h*(g(d/w)+.32*g(d/(w*3))-.16*g((d-2*w)/w))
for a in [58,62,65.6]:
 r-=crease(z-a-.23*x-.007*x*x+1.1*np.sin(.168*x+.69*a)+.06*x*np.cos(a),1,.43 if a==62 else .23)*g((x+5)/23)
r-=crease(x-4-.014*(z-112)**2-.45*np.sin(.19*z),.92,1.22)*g((z-113)/32)
r-=crease(z-129-.99*x+.002*x*x+.8*np.sin(.21*x),.83,.73)*g((x+10)/23)
r-=crease(z-146-1.23*x-.011*x*x+.55*np.sin(.27*x),.92,.93)*g((x+21)/27)
r-=crease(x+8+.07*(z-100),.86,.46)*g((z-99)/23)
r-=crease(z-165+.12*x+.015*x*x,.77,.92)*g((x-4)/11)
r-=crease(z-162-.13*x,.64,.42)*g((x-4)/12)
r-=crease(z-151+.22*x,.85,.53)*g((x-3)/16)
r-=crease(z-133+.75*(x-37)+.004*(x-37)**2,1,.73)*g((x-42)/16)
r-=crease(z-128+.69*(x-37),.79,.36)*g((x-42)/15)
r+=1.8*g((z-105)/23)*g((x-23)/13)
r+=2.7*g((x+21)/11)*g((z-93)/15)
r+=2*g((x+1)/13)*g((z-77-.32*x)/9)
r+=1.9*g((x+23)/16)*g((z-128-.48*x)/10)
r-=crease(z-78-.57*x-.014*x*x,.79,.37)*g((x+18)/13)
r-=crease(z-107+.83*(x-21)-.006*(x-20)**2,.79,.33)*g((x-22)/14)
r-=crease(x-6-.012*(z-109)**2,.59,.37)*g((z-111)/23)
r-=crease(z-122-.88*x+.006*x*x,.71,.29)*g((x+13)/16)
r-=crease(z-137-.67*x,.68,.39)*g((x+33)/15)
r+=1.45*g((x-4)/10)*g((z-157)/5)
r+=3.8*g((x+4)/23)*g((z-132)/23)
r+=1.45*g((x-9)/7)*g((z-149)/15)
r+=1.9*g((x+24)/14)*g((z-106)/15)
r-=crease(z-163-.22*x+.08*(x-6)**2,.62,.41)*g((x-6)/9)
r-=crease(z-139+.76*(x-37)+.13*np.sin(.45*x),.73,.28)*g((x-42)/15)
r-=crease(z-134+.54*(x-37),.65,.32)*g((x-42)/12)
r-=crease(z-87+.79*(x-24)-.007*(x-23)**2,.86,.34)*g((x-21)/13)
r-=crease(z-82+.67*(x-25),.8,.32)*g((x-21)/11)
r-=crease(z-94+.69*(x-29),.73,.32)*g((x-32)/12)
r-=crease(x+15-.19*(z-95)+.011*(z-95)**2,.75,.26)*g((z-90)/20)
r-=crease(z-72-.33*x-.006*x*x,.73,.24)*g((x-6)/12)
r+=.58*g((x-8-.17*(z-45))/2.1)*g((z-43)/15)
P[:,1]-=front*r*np.clip((y+46)/12,0,1)
# Phalangeal heads and paired folds on the flexed joints
for i,t in enumerate(digits):
 for j in ([1,3] if i==4 else [2,4]):
  a,b,c=A(t[j-1:j+2])
  r=b[3]
  p=unit(b[:3]-a[:3]);q=unit(c[:3]-b[:3])
  T=unit(p+q);N=unit(p-q);U=unit(np.cross(T,N))
  S=P-b[:3]
  x,y,z=S@U,S@N,S@T
  radius=np.hypot(x,y)
  m=g((radius/r-1)/.47)*g(z/(.93*r))
  dorsal=np.clip(.72+y/r,0,1)
  inner=np.clip(-y/r,0,1)
  d=z+.022*x*x+.17*x+.29*np.sin(.48*x+i)+.07*y
  disp=(.27+.12*(x/r)**2)*g(z/(.58*r))
  disp-=(.26 if i==4 and j==1 else .86)*dorsal*(.34*g(d/.57)+.28*g((d+2.45+.15*x)/.59)+.21*g((d-2.67+.081*x)/.63)+.15*g((d+4.9+.22*x)/.66)) 
  disp-=inner*(.93*g((z-.012*x*x)/.96)+.43*g((z+2.5+.1*x)/.86))
  P+=(x[:,None]*U+y[:,None]*N)*(disp*m/r)[:,None]
# local modelling of nail beds
for i,t in enumerate(digits):
 a,b=A(t[-2:]);r=b[3]
 T=unit(b[:3]-a[:3]+A([[0,0,-4],[0,0,-2],[0,0,-2],[0,0,-1],[0,2,0]][i]))
 N=A([[-.4,-.49,1],[.21,-.66,1],[.23,-.8,1],[.23,-.7,1],[.93,-.59,.28]][i])
 U=unit(np.cross(T,N));N=np.cross(U,T)
 S=P-b[:3]
 x,y,z=S@U,S@N,S@T
 w=r*.56;l=r*.80
 f=((abs(x+.007*z*z)/(w*(1+.078*np.tanh(z/5))))**2.97+(abs(z-.25)/l)**2.97)**(1/2.97)
 height=.87*r-.041*x*x-.018*(z+3)**2
 m=np.clip((y/r-.25)*3,0,1)*np.clip(1.97-f,0,1)*np.clip((1.4-y/r)*4,0,1)
 P+=((height-y+.26*np.tanh((1-f)*16)-.74*g((f-1)*10)+.14*g((f-1.14)*11))*m)[:,None]*N
 fade=np.clip((z/r+2)*.76,0,1)*np.clip(3-np.linalg.norm(S,axis=1)/r,0,1)
 P-=(.108*fade*y)[:,None]*N
 P+=(.106*fade*z)[:,None]*T
P=.63*P+.37*avg(P)
x,y,z=P.T.copy()
# Adjust silhouette and fleshy pads
def spot(a,b,c,u,v,w):return g((x-a)/u)*g((y-b)/v)*g((z-c)/w)
P[:,0]-=3.15*spot(20,0,155,11,24,11)
P[:,0]+=1.7*spot(6,-9,171,15,20,9)
P[:,0]+=2.5*spot(15,-63,196,15,16,11)+2.35*spot(-3,-64,169,14,13,12)+1.15*spot(-18,-55,142,10,12,9)
P[:,0]+=2*spot(-36,-19,157,13,14,16)
P[:,0]-=2.6*spot(54,-22,103,13,19,12)
P[:,0]+=1.7*spot(-31,-4,67,11,21,10)
P[:,0]+=1.18*spot(42,-63,218,20,20,15)
P[:,2]+=3.4*spot(-18,-52,143,15,17,12)+1.2*spot(-2,-64,169,12,15,10)
P[:,2]+=2.7*spot(35,-18,139,16,18,8)
P[:,2]+=1.5*spot(51,-48,166,17,16,16)
P[:,1]-=.16*x*g(z/32)
# final contour adjustments to first web, hypothenar and thenar edges
web=spot(27,-13,137,15,24,14)
P[:,0]+=4.9*web+2*spot(17,-9,176,11,21,10)
P[:,2]+=3.7*web-1.3*spot(41,-21,136,9,15,8)
P[:,0]-=3.35*spot(50,-21,99,16,28,15)+1.65*spot(37,-15,83,11,24,8)
P[:,0]+=1.5*spot(60,-21,121,11,18,9)+1.5*spot(65,-38,155,10,15,9)
P[:,0]-=2.15*spot(-47,-10,114,13,21,9)+.98*spot(-30,-3,68,10,21,10)
P[:,0]+=1.2*spot(-29,-11,43,10,20,10)
P[:,0]+=.95*x/33*g(z/24)
P[:,2]+=1.6*spot(-32,-46,149,18,19,13)
P[:,0]+=2.25*spot(1,-54,204,12,16,10)-.89*spot(21,-64,197,10,16,10)
P[:,2]+=1.35*spot(13,-60,199,16,16,13)
P[:,0]+=1.04*spot(48,-66,223,10,12,7)
P*=230/P[:,2].max()
P[:,1]+=49
print(len(F)*2)
with open('/work/out/model.obj','w') as file:
 np.savetxt(file,P,'v %.5f %.5f %.5f')
 np.savetxt(file,F+1,'f %d %d %d %d')
