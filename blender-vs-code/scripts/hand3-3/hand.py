import bpy,numpy as np
from numpy import sqrt,exp,abs,minimum,maximum,clip
bpy.ops.wm.read_factory_settings(use_empty=True)
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(1e-10)
def G(a):return exp(-a*a)
def smooth(a):
 a=clip(a,0,1);return a*a*(3-2*a)
def union(a,b,k):
 return minimum(a,b)-maximum(k-abs(a-b),0)**2/(4*k)
def interp(x,points):
 t,y=np.array(points).T
 d=np.gradient(y,t)
 j=np.searchsorted(t,x).clip(1,len(t)-1)
 h=t[j]-t[j-1];u=clip((x-t[j-1])/h,0,1)
 return y[j-1]+smooth(u)*(y[j]-y[j-1])+u*(1-u)*h*((1-u)*d[j-1]-u*d[j])
# center x, center y, z, radius
digits=[
 np.array([(11.0, -3.0, 154.0, 12.7), (12.0, -9.0, 172.0, 12.98), (16.0, -21.0, 188.0, 12.08), (19.0, -26.0, 196.0, 11.8), (24.0, -39.0, 203.0, 10.4), (28.0, -48.0, 207.0, 10.2), (37.0, -56.0, 209.38, 9.85), (44.3, -63.0, 210.0, 8.77)]),
 np.array([(-5.0, 2.0, 155.0, 12.6), (-8.0, -10.0, 177.0, 11.4), (-15.8, -16.0, 194.0, 11.4), (-14.8, -20.0, 196.0, 11.2), (-3.6, -39.0, 197.42, 10.3), (0.4, -48.0, 199.42, 10.6), (10.4, -57.0, 192.42, 9.65), (15.4, -62.0, 188.42, 8.85)]),
 np.array([(-23.0, 1.0, 149.0, 11.2), (-28.0, -11.0, 167.0, 10.6), (-31.0, -20.2, 176.5, 10.6), (-26.0, -39.0, 179.5, 9.6), (-22.0, -47.0, 179.5, 9.8), (-10.3, -55.0, 166.6, 8.85), (-6.3, -59.0, 162.6, 8.25)]),
 np.array([(-36.0, -4.0, 139.0, 9.7), (-40.0, -16.0, 146.0, 9.92), (-41.0, -29.0, 151.0, 9.1), (-39.0, -39.0, 150.0, 8.0), (-36.0, -44.0, 148.0, 8.2), (-29.0, -49.0, 144.0, 7.75), (-25.0, -52.0, 142.0, 7.35)]),
 np.array([(32.0, -22.0, 103.0, 18.0), (47.0, -29.0, 119.0, 15.67), (53.0, -35.0, 128.0, 12.65), (57.0, -42.0, 138.0, 11.55), (59.0, -46.0, 144.0, 12.99), (54.25, -52.0, 153.0, 13.28), (49.25, -57.0, 162.0, 11.15), (47.25, -58.0, 164.0, 10.05)])]
def tube(x,y,z,p):
 f=1000.
 for a,b in zip(p,p[1:]):
  u,v,w,r=b-a
  X=x-a[0];Y=y-a[1];Z=z-a[2]
  l=u*u+v*v+w*w
  t=(X*u+Y*v+Z*w)/l
  dist=sqrt(maximum(0,X*X+Y*Y+Z*Z-l*t*t))
  t=clip(t+dist*r/sqrt(l*(l-r*r)),0,1)
  q=sqrt((X-u*t)**2+(Y-v*t)**2+(Z-w*t)**2)-a[3]-r*t
  f=minimum(f,q)
 return f
# z, x center, width radius, palmar and dorsal bounds
sections=np.array([[0,0,34.5,-30,30],[32,-1,32,-28,27],[61,-2,31.6,-28,26],[70,-2,32.4,-29,26],[83,-2,35,-30,23],[102,-4,39,-26,20],[123,-7,40,-21,18],[139,-13,32.5,-21,17],[151,-11,34,-20,17],[157,-6,30,-18,16],[163,2,22,-15,14],[168,8,15,-10,8],[172,16,9,-4,2],[174,20,6,-3,1]])
def field(x,y,z):
 c,r,lo,hi=[interp(z,sections[:,[0,i]]) for i in range(1,5)]
 s=(x-c)/r
 arch=smooth((z-68)/72)
 bend=arch*(-10*minimum(abs(s),1.25)**2+1.4*s)
 R=(hi-lo)/2
 n=2.16+.25*arch
 f=((abs(s)**n+abs((y-bend-(hi+lo)/2)/R)**n)**(1/n)-1)*R
 f=maximum(f,z-173)
 # muscle forms
 for a,b,k in [([(13,-21,84,15),(24,-25,99,21),(29,-25,113,19),(33,-23,124,12)],0,16),
 ([(-18,-20,87,9),(-24,-19,105,12),(-33,-16,129,10)],0,14),
 ([(14,-12,133,12),(34,-20,119,11)],0,12)]:
  f=union(f,tube(x,y,z,np.array(a)),k)
 fingers=1000.
 for i,p in enumerate(digits[:4]):
  q=tube(x,y,z,p)
  fingers=union(fingers,q,.28+6*smooth((171-z-i*4)/13))
 f=union(f,fingers,7*smooth((180-z)/20)+.25)
 return union(f,tube(x,y,z,digits[4]),9*smooth((150-z)/24)+.3)
# dual grid: one vertex at mean of edge crossings in each cut cell
h=.615
axes=[np.arange(-61,77,h,dtype='f'),np.arange(-84,39,h,dtype='f'),np.r_[np.arange(-3,63,1.),np.arange(63,235,h)].astype('f')]
x,y,z=axes
F=np.empty(tuple(map(len,axes)),np.float32)
for j in range(0,len(z),8):
 F[:,:,j:j+8]=field(x[:,None,None],y[None,:,None],z[None,None,j:j+8])
F=np.maximum(F,-z[None,None,:]-.03)
for _ in range(6):
 for i in range(3):
  A=F.swapaxes(2,i)
  B=A<0
  a,b,c,d=B[:-1,:-1],B[1:,:-1],B[1:,1:],B[:-1,1:]
  ii,jj,kk=np.where((a==c)&(b==d)&(a!=b))
  for l,m in [(0,0),(1,0),(1,1),(0,1)]:
   A[ii+l,jj+m,kk]=minimum(-.04,A[ii+l,jj+m,kk])
inside=F<0
faces=[];cross=[]
for i in range(3):
 a=np.array(np.where(np.diff(inside,axis=i))).T
 b=a.copy();b[:,i]+=1
 t=F[tuple(a.T)]/(F[tuple(a.T)]-F[tuple(b.T)])
 P=np.stack([u[v] for u,v in zip(axes,a.T)],1)
 P[:,i]+=t*(axes[i][b[:,i]]-P[:,i])
 u,v=np.roll(np.eye(3,dtype=int),-i,axis=0)[1:]
 Q=a[:,None,:]-np.array([u*0,u,u+v,v])
 Q[~inside[tuple(a.T)]]=Q[~inside[tuple(a.T)],::-1]
 faces.append(np.ravel_multi_index(Q.transpose(2,0,1),F.shape));cross.append(P)
_,I=np.unique(np.concatenate(faces),return_inverse=True)
I=I.reshape(-1,4)
# Keep the outer shell
labels=np.arange(I.max()+1)
while True:
 L=labels[I]
 if (L==L[:,:1]).all():break
 np.minimum.at(labels,L,L.min(axis=1)[:,None])
 while not np.array_equal(labels,labels[labels]):labels=labels[labels]
keep=labels[I[:,0]]==np.bincount(labels).argmax()
_,I=np.unique(I[keep],return_inverse=True)
I=I.reshape(-1,4)

def avg(A):
 return np.stack([np.bincount(I.ravel(),v)/counts for v in A.T],1)
counts=np.bincount(I.ravel())
V=avg(np.repeat(np.concatenate(cross)[keep],4,axis=0))
print('vertices',len(V))
for _ in range(6):
 V+=.62*(avg(np.roll(V[I],1,1).reshape(-1,3))-V)
V[:,2]=maximum(0,V[:,2])
def normals():
 a,b,c,d=V[I].transpose(1,0,2)
 return unit(avg(np.repeat(np.cross(c-a,d-b),4,axis=0)))
N=normals()
# DETAILS
def frame(t,n):
 t=unit(t);u=unit(np.cross(t,n))
 return u,t,np.cross(u,t)
D=np.zeros(len(V))
for i,p in enumerate(digits):
 u,t,n=frame(p[-1,:3]-p[-3,:3],[[-.16,-.34,1],[.31,-.74,1],[.32,-.74,1],[.31,-.74,1],[1,-.62,.36]][i])
 theta=[.51,.32,.30,.34,.19][i]
 t,n=t*np.cos(theta)-n*np.sin(theta),n*np.cos(theta)+t*np.sin(theta)
 roll=[.03,-.04,-.04,-.04,.04][i]
 u,t=u*np.cos(roll)+t*np.sin(roll),t*np.cos(roll)-u*np.sin(roll)
 a,b,c= ((V-p[-1,:3])@np.array([u,t,n]).T).T
 w=[5.85,5.86,5.32,4.45,6.94][i];l=[7.35,6.83,6.25,5.38,8.12][i]
 B=(b+1.85)/l
 A=a/(w*(1+.04*B.clip(-2,2)))
 r=(abs(A)**3.0+abs(B)**(2.45+.62*smooth(B)))**(1/3.)
 R=(r-1)*w
 mask=smooth((c-1)/4)*smooth((p[-1,3]+4-c)/3)*smooth((N@n+.05)/.5)
 plate=p[-1,3]-.28-.036*a*a-.022*(b+1.8)**2
 D+=mask*(clip(plate-c,-1.35,1.32)*smooth((1.7-R)/2.6)+.245*smooth((.47-R)/1.)-.505*G(R/.55)+.13*G((R-1.15)/.96))
 D+=.62*G((b+1)/5)*G(a/w)*G((c+p[-1,3])/4)

 for j in [[3,5],[3,5],[2,4],[2,4],[2,4]][i]:
  tang=unit(p[j+1,:3]-p[j-1,:3])
  bend=unit(unit(p[j,:3]-p[j-1,:3])-unit(p[j+1,:3]-p[j,:3]))
  u,t,n=frame(tang,bend)
  a,b,c=((V-p[j,:3])@np.array([u,t,n]).T).T
  radius=p[j,3]
  q=b+.034*a*a+.22*np.sin(a*.6+j)
  mask=G(a/(radius*.81))*smooth((N@n-.1)/.55)*smooth(c/radius)*smooth((radius+5-c)/4)
  D+=mask*(.65*G(b/5)-.48*G(q/.76)-.35*G((q-2.4)/.75)-.33*G((q+2.85)/.81)-.19*G((q+4.9)/.7))
  # narrow the concave side of each flexed joint
  joint=G((sqrt(a*a+c*c)-radius)/4.5)
  D+=joint*(.56*G(b/4.4)*smooth((c+5)/6)-1.06*G((b+.6)/2.65)*smooth((4-c)/9))
  D+=joint*smooth((2-c)/6)*(.54*G((b+8)/5)+.39*G((b-8)/4.4))
  D+=joint*smooth((c+3)/6)*(.24*G((b+3)/3.6)-.26*G((b-6)/3.5))
  q=b-.022*a*a+.23*np.sin(a*.73)
  D-=smooth((-c-3)/4)*G(a/(radius*.87))*G((c+radius)/6)*(1.02*G(q/.94)+.47*G((q-2.2)/.82))
# Volar pads and folds
x,y,z=V.T
pal=smooth((-N[:,1]+.08)/.76)*smooth((y+49)/9)*smooth((170-z)/14)
back=smooth((N[:,1]-.05)/.68)*smooth((y+12)/12)
def fold(q,a,width,depth):
 return a*(.67+.12*np.sin(.35*x+.25*z))*(.19*G((q-2*width)/(1.9*width))-G(q/width))*depth
for z0,slope,xx,length,depth,width in [(67,.16,-3,29,1.05,1.32),(61,.09,-7,24,.56,1.15),(128,.82,-15,25,1.13,.88),(120,1.16,-4,22,.86,.85),(143,.13,5,19,.72,.92),(88,.73,-21,11,.48,.8)]:
 q=z-z0+.24*np.sin(.4*x+z0)+.1*np.sin(.77*x)-slope*(x-xx)-.006*(x-xx)**2
 D+=pal*fold(q,G((x-xx)/length),width,depth)
life=x-1-.013*(z-111)**2+.33*np.sin(.32*z)
D+=pal*fold(life,G((z-110)/30),1.08,1.22)
D+=pal*(2.7*G((life-8)/8)*G((z-109)/23)-1.09*G(life/4)*G((z-110)/26))
D+=pal*fold(life+4,G((z-125)/15),.81,.51)
D+=pal*fold(x+11+.003*(z-109)**2+.09*(z-109),G((z-106)/25),.87,.48)
D+=pal*fold(z-117-.71*(x+22)+.006*(x+22)**2,G((x+22)/19),.91,.49)
D+=pal*fold(z-136+.032*(x-14)**2,G((x-14)/11),.84,.56)

for i,p in enumerate(digits[:4]):
 X,Y,Z,r=p[0]
 D+=back*(3.0*G((x-X)/6.3)*G((z-Z)/7)-.48*G((x-X-8)/4)*G((z-Z)/12))
 q=x-X*(.35+.65*(z-75)/(Z-75))-.9*np.sin((z-84)*.082+i)
 D+=back*(1.48*G(q/2.24)+.54*G(q/5))*smooth((z-45-5*i)/42)*smooth((Z+5-z)/26)
 base=z-Z-3+.032*(x-X)**2
 D+=pal*fold(base,G((x-X)/9),1,1.35)
 D+=pal*fold(base+2.55+.12*(x-X),G((x-X)/8),.78,.72)
 D+=pal*.88*G((base+6)/3.4)*G((x-X)/8)
for X,k in [(2,1.45),(12,1.12),(-12,.6)]:
 D+=pal*k*G((x-X-.076*(z-55))/3.15)*G((z-49)/23)
D+=back*(1.3*G((x+22)/6)*G((z-69)/8)+.95*G((x-4)/3)*G((z-62)/24)+.7*G((x+7)/3.8)*G((z-49)/16))
D+=back*1.9*G((x-23-(z-96)*.81)/3.8)*G((z-97)/19)
D+=pal*(1.9*G((x-12)/11)*G((z-98)/21)+1.8*G((x+17)/14)*G((z-84)/13))
for i in range(6):
 q=z-83-(3.32+.23*np.sin(i))*i+.68*(x-23)+.012*(x-23)**2+.29*np.sin(.56*x+i)
 D+=pal*fold(q,G((x-26-1.1*i)/12),.81,.38)
for i in range(3):
 D+=pal*fold(z-130-3*i+.6*(x-44)+.013*(x-44)**2,G((x-46)/10),.87,.81)
D+=pal*(1.8*G((x+11)/15)*G((z-75)/8)-1.35*G((x+4)/13)*G((z-122)/18)+1.65*G((x+29)/10)*G((z-113)/16))
for x0,z0,m,w,h in [(-15,80,.48,14,.31),(-22,86,.5,15,.47),(-13,69,.32,12,.45),(8,75,.43,16,.46),(-27,99,.76,18,.39),(-23,123,.73,15,.48),(14,106,.58,12,.36),(21,103,.46,18,.41),(23,110,.55,15,.36),(37,119,-.76,14,.59),(7,146,-.21,12,.43)]:
 q=z-z0-m*(x-x0)+.009*(x-x0)**2+.25*np.sin(.6*x+z0)
 D+=pal*fold(q,G((x-x0)/w),.78,h)
V+=N*D[:,None]
# Refine the first web space and distal silhouette
x,y,z=V.T.copy()
V[:,2]+=4.65*G((x-28)/12)*G((z-129)/13)*G((y+16)/23)
V[:,0]+=2.18*G((x-49)/10)*G((z-155)/14)*G((y+56)/14)
V[:,0]+=1.42*G((x-48)/10)*G((z-112)/14)
V[:,0]-=1.54*G((x-23)/10)*G((z-161)/13)
V[:,0]+=1.52*G((x-47)/10)*G((z-212)/9)
V[:,2]+=1.35*G((x-37)/10)*G((z-203)/7)
V[:,0]+=1.72*G((x-13)/14)*G((z-188)/12)*G((y+59)/14)
V[:,2]+=1.42*G((x+9)/10)*G((z-205)/10)
V[:,0]-=.96*G((x+45)/11)*G((z-126)/12)
V[:,0]-=2.19*smooth((V[:,0]-7)/10)*G((V[:,0]-23)/12)*G((V[:,2]-146)/16)
V[:,0]+=3*G((V[:,2]-62)/30)-2.6*G(V[:,2]/23)
V[:,2]=maximum(0,V[:,2])
V[V[:,2]<.11,2]=0
V*=230/V[:,2].max()
mesh=bpy.data.meshes.new("Hand")
mesh.from_pydata(V.tolist(),[],I.tolist(),shade_flat=False)
mesh.update()
obj=bpy.data.objects.new('Right hand',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.001
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
