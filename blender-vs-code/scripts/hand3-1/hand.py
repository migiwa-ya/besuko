import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
A=np.array
def smooth(a,b,k):
 return np.minimum(a,b)-np.maximum(k-abs(a-b),0)**2/(4*k)
def G(t):return np.exp(-t*t)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
# cross sections (height,centre,width radius,depth centre,depth radius)
loft=A([[-10,0,113,0,97],[0,0,113,0,97],[90,-4,103,0,91],[145,-6,97,-1,87],[186,-9,98,-2,86],[201,-10,99,-3,87],[230,-11,98,-5,81],[252,-13,107,-6,78],[300,-27,128,-6,74],[345,-39,133,-7,71],[390,-45,136,-9,68],[421,-55,130,-10,67],[450,-59,127,-11,64],[485,-60,111,-14,48],[520,-45,71,-17,21],[529,-33,10,-8,4],[558,-24,96,-8,25],[566,-17,58,-8,10],[569,-15,4,-8,2]])
# base, proximal and distal joints, fingertip
digits=[
[(-16,5,480,44),(-12,-30,577,38),(8,-74,654,37),(34,-112,671,33),(57,-151,679,33),(89,-192,681,29),(106,-211,684,26)],
[(-83,6,482,42),(-96,-8,556,36),(-101,-43,630,37),(-73,-96,637,35),(-39,-139,638,34),(-7,-169,616,31),(14,-190,601,27)],
[(-134,6,448,38),(-136,-31,506,34),(-148,-77,556,35),(-124,-110,558,33),(-96,-147,553,32),(-63,-169,519,29),(-43,-179,502,25)],
[(-156,-5,418,33),(-166,-49,437,29),(-172,-87,461,29),(-154,-108,460,26),(-136,-134,465,27),(-112,-151,440,24),(-95,-160,428,21)],
[(60,-65,310,61),(95,-78,354,49),(141,-92,396,42),(151,-108,442,37),(159,-133,481,43),(138,-161,504,34),(123,-176,527,31)]]
def field(x,y,z):
 cx,rx,cy,ry=[np.interp(z,loft[:,0],v).astype('f') for v in loft.T[1:]]
 p=2.25+.35*G((z-466)/110)
 d=((abs((x-cx)/rx)**p+abs((y-cy)/ry)**p)**(1/p)-1)*ry
 d=np.maximum(d,z-528)
 def oval(a,b,c,r,s,t,slant=0):
  return (np.sqrt(((x-a-slant*(z-c))/r)**2+((y-b)/s)**2+((z-c)/t)**2)-1)*min(r,s,t)
 d=smooth(d,oval(49,-53,318,71,77,109,.36),34)
 d=smooth(d,oval(-95,-46,330,66,57,120,-.44),29)
 d=smooth(d,oval(-28,-49,262,77,54,60),23)
 d=smooth(d,oval(78,-54,395,61,39,54,-.6),26)
 for j,dig in enumerate(digits):
  for i,(a,b) in enumerate(zip(A(dig),A(dig)[1:])):
   r=max(a[3],b[3])+45
   sl=tuple(slice(np.searchsorted(u,min(l,h)-r),np.searchsorted(u,max(l,h)+r)) for u,l,h in zip(axes,a,b))
   X,Y,Z=x[sl[0]]-a[0],y[:,sl[1]]-a[1],z[:,:,sl[2]]-a[2]
   l,m,n,dr=b-a
   t=np.clip((X*l+Y*m+Z*n)/(l*l+m*m+n*n),0,1)
   f=np.sqrt((X-t*l)**2+(Y-t*m)**2+(Z-t*n)**2)-a[3]-dr*t
   k=([30,10,6,5,6,6] if j!=4 else [39,30,19,9,7,6])[i]
   d[sl]=smooth(d[sl],f,k)
 return d
# surface nets
axes=[np.arange(-223.05,226,1.94,dtype='f'),np.arange(-260,130,1.94,dtype='f'),np.r_[np.arange(-2,201,3.6),np.arange(202,740,1.94)].astype('f')]
D=field(*np.ix_(*axes))
D[:,:,0]=2
# Disambiguate diagonally touching cells before constructing dual faces
for _ in range(6):
 changes=0
 for i,j in [(0,1),(1,2),(0,2)]:
  a,b,c,d=[tuple(slice(n,-1 if n==0 else None) if n!=2 else slice(None) for n in v) for v in [[r if m==i else s if m==j else 2 for m in range(3)] for r,s in [(0,0),(1,0),(0,1),(1,1)]]]
  S=D<0
  bad=np.where((S[a]==S[d])&(S[b]==S[c])&(S[a]!=S[b]))
  if len(bad[0]):
   vv=[D[sl][bad] for sl in (a,b,c,d)]
   choice=np.argmin(np.abs(vv),axis=0)
   for n,sl in enumerate((a,b,c,d)):
    ix=tuple(u[choice==n] for u in bad)
    D[sl][ix]=-np.sign(D[sl][ix])*.45
   changes+=len(bad[0])
 if not changes:break
S=D<0
shape=A(D.shape)
stride=A([shape[1]*shape[2],shape[2],1])
F=[];V=[]
for i in range(3):
 a,b,c=np.roll(stride,-i)
 q=np.flatnonzero((S!=np.roll(S,-1,i)) & (np.arange(shape[i]).reshape(tuple(shape[i] if m==i else 1 for m in range(3)))<shape[i]-1))
 face=q[:,None]-[0,b,b+c,c]
 face[~S.flat[q]]=face[~S.flat[q],::-1]
 F.append(face)
 pt=A([u[v] for u,v in zip(axes,np.unravel_index(q,D.shape))]).T
 pt[:,i]+=(axes[i][1]-axes[i][0] if i!=2 else np.diff(axes[i])[q%shape[2]])*D.flat[q]/(D.flat[q]-D.flat[q+a])
 if i==2:pt[q%shape[2]==0,2]=0
 V.append(pt)
F=np.concatenate(F)
ids,inv,count=np.unique(F.ravel(),return_inverse=True,return_counts=True)
F=inv.reshape(-1,4)
V=np.concatenate(V)
P=A([np.bincount(F.ravel(),np.repeat(v,4))/count for v in V.T]).T
print('triangles',2*len(F),P.min(0),P.max(0))
def avg(v):
 return A([np.bincount(F.ravel(),np.repeat(k[F].mean(1),4))/count for k in v.T]).T
for _ in range(14):P=avg(P)
P[P[:,2]<.9,2]=0
# detail
exec(open('/work/src/detail.py').read())
P*=230/P[:,2].max()
mesh=bpy.data.meshes.new('Hand')
mesh.from_pydata(P.tolist(),[],F.tolist())
mesh.update()
mesh.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
obj=bpy.data.objects.new('Right hand',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.001
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/model.blend')
