import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
V=[];F=[]
def vert(p):
 V.append([*p,*([0.]*16)])
 return len(V)-1
def link(a,b):
 for i in range(len(a)):F.append([a[i-1],a[i],b[i],b[i-1]])
def unit(x):return x/np.linalg.norm(x)
def g(x):return np.exp(-x*x)
# height, left and radial borders, dorsal and volar depth
rows=[
(0,-35,35,31,-31),(.6,-35,35,31,-31),(2,-35,35,31,-31),
(14,-34,33,30,-30),(30,-32,31,29,-29),(46,-32,30,28,-28),
(53,-32,30,28,-28),(59,-33,30,28,-28),(64,-33,30,27,-29),
(69,-33,31,26,-30),(74,-34,33,25,-31),(80,-36,38,24,-32),
(88,-40,43,23,-34),(95,-43,47,22,-36),
(101,-45,50,21,-37),(109,-47,52,20,-38),(117,-48,53,19,-37),
(124,-49,52,18,-34),(130,-50,35,17,-30),
(136,-51,24,16,-26),(142,-51,20,15,-23),(148,-51,20,14,-22),
(154,-51,20,13,-21),(160,-51,32,12,-20)]
R=[]
# palm arch and pads
for j,(z,l,r,b,f) in enumerate(rows):
 row=[]
 for i in range(40):
  if 14<j<18 and 35<i<39:row.append(-1);continue
  a=i*np.pi/20
  t=np.clip((z-67)/77,0,1)
  u=np.cos(a)*(1+.35*t*np.sin(a)**2)
  x=(l+r)/2+u*(r-l)/2
  y=(b+f)/2+np.sin(a)*(1+.52*t*np.cos(a)**2)*(b-f)/2
  y+=t*(4-13*u*u+4*u)
  if i>20:
   y+=np.sin(a)**2*(g((z-113)/30)*(6*g((x+4)/20)-8*g((x-27)/17)-6*g((x+35)/15)))
  h=z-np.clip((z-116)/44,0,1)**2*(24*g((i-20)/5.4)+6*g((i-20)/10))
  blend=np.clip((z-124)/36,0,1)**1.5
  lobe=min(i,40-i)
  xx=np.interp(lobe,[0,1,2,4,6,10,14,18,19,20],[16,15,13,7,-2,-20,-36,-49,-51,-52])
  yy=np.interp(lobe,[0,2,4,8,12,16,18,20],[-7,3,7,8,5,-1,-8,-17] if i<=20 else [-7,-16,-21,-20,-21,-26,-25,-17])
  hh=np.interp(lobe,[0,4,8,12,16,20],[163,164,163,154,140,132])
  x+=(xx-x)*blend
  y+=(yy-y)*blend
  h+=(hh-h)*blend
  lateral=np.clip((lobe-13)/3,0,1)*np.clip((z-115)/45,0,1)**2
  h+=lateral*(6*np.sin(a)*2+1)
  y+=lateral*(-3-3*np.sin(a))
  if j in (14,15,16,17,18) and 35<=i<=39:
   # blend to an oval, oblique thumb root
   U=(i-37)/2; W=(j-16)/2
   uu=U*np.sqrt(1-.5*W**2); ww=W*np.sqrt(1-.5*U**2)
   x=.3*x+.7*(45+10*uu-7*ww)
   y=.3*y+.7*(-30+12*uu+5*ww)
   h=.3*h+.7*(117+13*ww)
  row.append(vert([x,y,h]))
 if j:
  for i in range(40):
   if 14<j<=18 and 35<i<=39:continue
   F.append([R[-1][i-1],R[-1][i],row[i],row[i-1]])
 R.append(row)
F.append(R[0][::-1])
# webbing
bases=[]
for k in range(4):
 start=4*k
 d=R[-1]
 ring=[d[(start+i)%40] for i in range(2,7)]+[0]*3+[d[i] for i in range(34-start,39-start)]+[0]*3
 ring=ring[-2:]+ring[:-2]
 if k==0:ring[15],ring[0],ring[1]=d[39],d[0],d[1]
 else:ring[15],ring[0],ring[1]=bases[-1][9:6:-1]
 if k==3:ring[7:10]=d[19:22]
 else:
  p,q=np.array(V[ring[6]][:3]),np.array(V[ring[10]][:3])
  ring[7:10]=[vert(p+(q-p)*t+[0,0,4*np.sin(np.pi*t)]) for t in (.25,.5,.75)]
 bases.append(ring)
bases.append([R[j][35] for j in (16,15,14)]+R[14][36:40]+[R[j][39] for j in range(15,19)]+R[18][38:34:-1]+[R[17][35]])
# finger axes
data=[
([4,-12,161],[17,-25,209],[34,-50,215],[57,-69,222],12.9,12.4,10.5,9.0,[.13,-1.09,1]),
([-12,-6,161],[-15,-31,200],[11,-56,206],[29,-69,195],11.7,12.1,11.1,10.4,[.3,-.57,1]),
([-32,-11,151],[-31,-37,180],[-11,-58,181],[6,-68,166],10.8,10.8,10,9.3,[.19,-.53,1]),
([-46,-19,135],[-40,-40,152],[-26,-53,153],[-12,-59,140],9.4,9.5,8.7,8.1,[.15,-.54,1]),
([48,-28,119],[59,-36,130],[68,-46,155],[58,-63,176],14.5,14.3,13.9,11.6,[1,-.37,.34])]
for k,(a,b,c,d,r,s,t,w,nail) in enumerate(data):
 a,b,c,d=map(np.array,(a,b,c,d))
 e,h,m=map(unit,(b-a,c-b,d-c))
 seq=[(a+(b-a)*.26,e,r),(a+(b-a)*.46,e,r*.94),(b-min(12,np.linalg.norm(b-a)*.41)*e,e,s*.94),(b-7*e,e,s*.99),(b,unit(e+h),s*1.05),(b+h*7,h,s*.99),(b+h*min(11,np.linalg.norm(c-b)*.47),h,s*.93)] if k!=4 else [(b-5*h,h,r),(b,h,s),(b+6*h,h,s*.96),(b+11*h,h,s*.92)]
 seq+=[(c-h*min(8,np.linalg.norm(c-b)*.4),h,t*.98),(c-h*4,h,t),(c,unit(h+m),t*1.035),(c+m*5,m,t*.97),(d-(d-c)*.49,m,w),(d-5*m,m,w*.98),(d-2*m,m,w*.91),(d,m,w*.8),(d+2*m,m,w*.61),(d+3.4*m,m,w*.35),(d+4*m,m,w*.14)]
 prev=bases[k]
 for j,(o,axis,rad) in enumerate(seq):
  v=j-len(seq)+9
  up=np.array(nail,float)
  if k<4:up=up+(np.array([0,1,.55])-up)*np.clip((-v-1)/6,0,1)
  side=unit(np.cross(up,axis));back=np.cross(axis,side)
  ring=[]
  for i in range(16):
   ang=(i-4)*np.pi/8
   co,si=np.cos(ang),np.sin(ang)
   off=-side*si*rad*1.02+back*rad*(co*(.94 if co>0 else 1.06)-.07)
   if k<4 and j<3:
    off+=side*si*rad*[.16,.09,.04][j]*(1 if k<2 else .72)
   if v>=2:off+=back*rad*(.08*co*si**2-.08*co)
   idx=vert(o+off)
   V[idx][3+3*k:6+3*k]=[1,v,ang if i<=12 else ang-2*np.pi]
   V[idx][-1]=co
   ring.append(idx)
  link(prev,ring);prev=ring
 F.append(prev)
# Catmull-Clark on closed cage
def subdiv(P,faces):
 n=len(P)
 lens=np.array(list(map(len,faces)))
 a=np.concatenate(faces)
 ends=np.cumsum(lens)-1;starts=ends-lens+1
 nxt=np.arange(len(a))+1;nxt[ends]=starts
 pre=np.argsort(nxt)
 b=a[nxt]
 f=np.repeat(np.arange(len(lens)),lens)
 center=np.add.reduceat(P[a],starts)/lens[:,None]
 keys=np.minimum(a,b)*n+np.maximum(a,b)
 order=np.argsort(keys)
 ia,ib=order[::2],order[1::2]
 assert np.all(keys[ia]==keys[ib])
 edge=(P[a[ia]]+P[b[ia]]+center[f[ia]]+center[f[ib]])/4
 ix=np.empty(len(a),int);ix[ia]=ix[ib]=np.arange(len(edge))+n
 sumv=np.zeros_like(P)
 np.add.at(sumv,a,P[b]+center[f])
 count=np.bincount(a)[:,None]
 return np.vstack((P*(1-2/count)+sumv/count**2,edge,center)),np.stack([a,ix,n+len(edge)+f,ix[pre]],axis=1)
P=np.array(V)
for step in range(3):
 P,F=subdiv(P,F)
 if step==0:
  a=F.ravel();b=np.roll(F,-1,1).ravel()
  strength=.78*g((P[:,0]+43)/13)*g((P[:,2]-137)/10)+.55*g((P[:,0]-47)/16)*g((P[:,2]-118)/13)
  for j in range(9):
   avg=np.stack([np.bincount(a,weights=c[b])/np.bincount(a) for c in P[:,:3].T],1)
   P[:,:3]+=(avg-P[:,:3])*strength[:,None]
# smooth junctions
a=F.flatten(); b=np.roll(F,-1,axis=1).flatten()
cnt=np.bincount(a)[:,None]
wgt=(.74*np.exp(-((P[:,2]-149)/23)**4)*(1-np.clip(P[:,3:18:3].sum(1),0,1)*.8)+.65*g((P[:,0]-49)/16)*g((P[:,2]-117)/13)).clip(0,.8)
for loop in range(32):
 avg=np.stack([np.bincount(a,weights=column[b]) for column in P[:,:3].T],1)/cnt
 P[:,:3]+=(avg-P[:,:3])*wgt[:,None]
# refine volar region only
mid=P[F].mean(1)
pick=(mid[:,1]<-7)&(mid[:,2]>54)&(mid[:,2]<164)&(mid[:,3:18:3].sum(1)<.97)
keys=(np.minimum(a,b)*len(P)+np.maximum(a,b)).reshape(F.shape)
U=np.unique(keys[pick])
edges=(P[U//len(P)]+P[U%len(P)])/2
idx=np.searchsorted(U,keys).clip(max=len(U)-1)
has=U[idx]==keys
idx+=len(P)
trans=has.any(1)&~pick
border=[]
for face,valid,ids in zip(F[trans],has[trans],idx[trans]):
 border.append([int(num) for i in range(4) for num in ([face[i],ids[i]] if valid[i] else [face[i]])])
sub=np.stack([F[pick],idx[pick],np.repeat((np.arange(pick.sum())+len(P)+len(U))[:,None],4,1),np.roll(idx[pick],1,1)],2).reshape(-1,4)
F=np.vstack((F[~(pick|trans)],sub))
P=np.vstack((P,edges,mid[pick]))
p=P[:,:3]
N=np.zeros_like(p)
q=p[F];norm=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1])
for i in range(4):np.add.at(N,F[:,i],norm)
N/=np.maximum(1e-9,np.linalg.norm(N,axis=1)[:,None])
x,y,z=p.T
D=np.zeros(len(p))
# details
for k in range(5):
 mask=P[:,3+3*k]>.99
 v,u=P[mask,4+3*k:6+3*k].T
 co=P[mask,-1]
 u=np.where(co<-.6,np.arccos(np.clip(co,-1,1)),u)
 A=np.abs(u)
 # nail 
 r=((A/.814)**3.4+np.abs((v-4.13)/2.28)**3.4)**(1/3.4)
 D[mask]+=.23*np.tanh((1-r)*14)*.5+.115-.39*g((r-1.015)/.088)+.17*g((r-1.14)/.16)-.54*g((A/.69)**2)*g(((v-4)/2.4)**2)
 for j in ([0,-5] if k!=4 else [0]):
  l=v-j-.21*np.cos(u*2)+.035*np.sin(u*5)
  D[mask]+=(-1.02*g(l/.16)-.32*g((l-.29)/.085))*np.maximum(0,-co)**1.6
  D[mask]+=(1.01*g(l/.93)-.42*g((l+.45)/.104)-.39*g(l/.104)-.38*g((l-.43)/.105))*np.maximum(0,co)**2
# palm and wrist
vol=np.clip(-N[:,1]*1.5,0,1)
dor=np.clip(N[:,1]*1.5,0,1)
palm=np.clip(1-P[:,3:18:3].sum(axis=1),0,1)
D+=vol*palm*(7*g((x-24)/24)*g((z-101)/26)+5*g((x+27)/18)*g((z-96)/26)+3*g((x+5)/22)*g((z-72)/12))
D+=vol*palm*(7*g((x+5)/20)*g((z-124)/27)+3*g((x-13)/14)*g((z-86)/13)+2*g((x+16)/17)*g((z-75)/10))
for X,Z in [(13,158),(-9,158),(-28,150),(-43,136)]:
 D+=dor*4.1*g((x-X)/9)*g((z-Z)/10)
 D+=vol*2.4*g((x-X)/10)*g((z-Z)/9)
 line=X*.23+X*.77*(z-70)/(Z-70)
 D+=dor*palm*g(((z-Z+30)/38)**2)*(1.2*g((x-line-.55*np.sin(z/8))/2.83)+.9*g((x-line)/7))
for X in [-7,3,14]:
 D+=vol*g((z-47)/19)*1.12*g((x-X-.09*(z-46))/3.6)
for X in [-21,2,15]:
 D+=dor*g((z-50)/29)*1.3*g((x-X+.11*(z-46))/4)
Xpos,Zpos=x,z
def crease(points,width,depth,side=vol):
 a,b=np.min(points,axis=0)-12
 c,d=np.max(points,axis=0)+12
 keep=(Xpos>a)&(Xpos<c)&(Zpos>b)&(Zpos<d)&(side>0)&(palm>0)
 x=Xpos[keep];z=Zpos[keep]
 width*=.87
 points=np.array(points)
 for _ in range(2):
  points=np.vstack([points[0],np.stack([.75*points[:-1]+.25*points[1:],.25*points[:-1]+.75*points[1:]],1).reshape(-1,2),points[-1]])
 fade=1
 for ix in (0,-1):
  fade=fade*(1-np.exp(-((x-points[ix,0])**2+(z-points[ix,1])**2)/72))
 dist=np.full(len(x),1e6)
 for (a,b),(c,d) in zip(points,points[1:]):
  t=np.clip(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
  dist=np.minimum(dist,(x-a-t*(c-a)+.26*np.sin(.45*z+.13*x))**2+(z-b-t*(d-b)+.27*np.sin(.4*x+.16*z))**2)
 D[keep]+=side[keep]*palm[keep]*depth*fade*.39*(.21*np.exp(-dist/(width*3)**2)-1.24*np.exp(-dist/width**2))
crease([(-43,121),(-33,125),(-20,132),(-9,141),(0,152),(4,160)],1.22,1.65)
crease([(-36,106),(-23,117),(-12,128),(3,140),(19,147)],1.18,1.55)
crease([(26,143),(15,137),(6,128),(1,115),(1,101),(6,88),(14,80),(24,76)],1.48,2.18)
crease([(-26,68),(-15,65),(-5,65),(10,69),(23,72)],1.1,1.55)
crease([(-22,61),(-10,59),(2,61),(16,66)],1,1)
crease([(-12,76),(-6,88),(-7,108),(-11,124)],.95,.75)
D+=dor*2.5*g((x-21-.82*(z-78))/5)*g((z-96)/21)
# basal folds
crease([(-48,128),(-36,132),(-30,137)],1.15,1.15)
crease([(-39,99),(-21,113),(-14,124)],.86,.63)
crease([(0,155),(9,155),(20,157)],1,2)
crease([(-2,158),(6,157),(22,159)],.88,1.3)
crease([(3,108),(6,94),(18,81),(30,77)],.95,.9)
crease([(-34,78),(-25,80),(-16,86),(-7,96)],1.34,.89)
crease([(-27,73),(-18,75),(-8,81)],1.25,.85)
crease([(32,136),(42,126),(53,116)],1.3,1.5)
crease([(28,131),(41,121),(45,111)],1.0,1.15)
for i in range(4):
 crease([(7+i*2,106-i*4),(14+i*3,96-i*4),(29+i*3,91-i*3)],.83,1.1)
 crease([(-43,122-i*4),(-34,127-i*4),(-26,136-i*4)],.93,.92)
 crease([(31,140-i*4),(41,130-i*4),(55,123-i*4)],1,1.3)
crease([(-19,65),(-4,62),(10,65),(19,67)],.8,.9)
# finger pads and basal folds
for k in range(5):
 mask=P[:,3+3*k]>.99
 v=P[mask,4+3*k]
 co=P[mask,-1]
 l=v+(3.95 if k==4 else 8.2)+.29*co
 D[mask]+=np.maximum(0,-co)**1.3*(1.1*g((v-3)/1.63)+.88*g((v+2.1)/1.17)+.68*g((v+6.7)/1.01)-.96*g(l/.145)-.62*g((l+.34)/.13))
# thenar web and wrist
p[:,2]+=8*g((x-31)/14)*g((z-129)/14)
p[:,0]+=1.1*g((x-49)/13)*g((z-110)/15)-2.55*g((x-34)/14)*g((z-84)/12)
D+=dor*(2*g((x+27)/9)*g((z-64)/9)+1.7*g((x-13)/7)*g((z-69)/10))
D+=vol*(1.5*g((x+18)/11)*g((z-67)/6)-1.1*g((x-8)/11)*g((z-62)/5))
crease([(-33,89),(-20,106),(-14,120),(-1,138),(18,149)],1.2,1.22)
crease([(-44,111),(-30,119),(-17,130),(-10,140)],1.25,1.24)
crease([(-18,72),(-8,78),(-4,94),(-5,104)],.85,.85)
crease([(24,133),(15,127),(6,115),(5,103)],.98,1.1)
crease([(-4,94),(7,108),(19,119),(32,125)],.88,.75)
crease([(-2,108),(9,101),(18,93),(29,86)],1,.78)
crease([(-31,70),(-14,68),(-2,69),(14,75)],.95,1.1)
# dorsal contours
for X,Z in [(10,160),(-11,158),(-30,149),(-44,137)]:
 D+=dor*1.3*g((x-X)/6)*g((z-Z)/6)
crease([(-24,65),(-20,87),(-22,94),(-30,106),(-33,126)],2.5,-1.7,dor)
crease([(-21,94),(-13,108),(-10,130),(-11,148)],1.95,-1.35,dor)
crease([(-10,115),(-5,125),(5,131),(11,147)],2,-1,dor)
crease([(30,76),(39,92),(54,109),(60,124)],3.1,-2.55,dor)
D+=vol*palm*(1.75*g((x+23)/14)*g((z-108)/12)+1.35*g((x-19)/14)*g((z-89)/13))
# adjust
p+=N*D[:,None]
# soften the tight inside bends
indices=F.ravel()
adjacent=np.roll(F,-1,axis=1).ravel()
degree=np.maximum(1,np.bincount(indices,minlength=len(p)))
local=.68*g((x+44)/8)*g((z-130)/6)*g((y+27)/9)+.47*g((x+28)/10)*g((z-150)/6)*g((y+23)/9)
for _ in range(16):
 avg=np.stack([np.bincount(indices,weights=c[adjacent],minlength=len(p))/degree for c in p.T],axis=1)
 p+=(avg-p)*local[:,None]
p[:,0]+=4.3*g((x+32)/19)*g((z-83)/16)+1.9*g((x+41)/14)*g((z-99)/12)-1.65*g((x+44)/14)*g((z-120)/15)+1.65*g((x-45)/16)*g((z-99)/18)-1.9*g(z/32)
p[:,2]-=p[:,2].min()
p[:,2]*=230/p[:,2].max()
mesh=bpy.data.meshes.new('Hand')
mesh.from_pydata(p.tolist(),[],F.tolist()+border)
mesh.update()
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
bpy.context.collection.objects.link(bpy.data.objects.new('Right hand',mesh))
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.001
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
