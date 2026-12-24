import bpy,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
O=bpy.data.objects
dg=bpy.context.evaluated_depsgraph_get()
g=bpy.data.node_groups['Pile • Surface binding']
def smooth(x):
 x=x.clip(0,1);return x*x*(3-2*x)
def tree(name):return BVHTree.FromObject(O[name],dg)
def gap(name,r,mask):
 b=tree(name);dist=np.full(len(r),100.)
 dist[mask]=[b.find_nearest(v)[3] for v in r[mask]]
 return dist
def bind(o):
 d=o.data;ob=o.parent;name=ob.name
 a=np.empty(len(d.points)*3,'f');d.attributes['position'].data.foreach_get('vector',a);a=a.reshape(-1,5,3)
 r=a[:,0].copy();x,y,z=r.T
 rad=np.empty(len(d.points),'f');d.attributes['radius'].data.foreach_get('value',rad);rad=rad.reshape(-1,5)
 if name=='Head':
  front=(y<-20)&(z<205)&(z>130)
  mouth=np.hypot(x-3.08,(z-146.84)*.92)
  dist=np.where(front,mouth-5.4,100)
  for part in ['Eye.L','Eye.R','Drowsy lid','Lash','Peach swirl','Brow.L','Brow.R']:
   lo,hi=[np.array(O[part].bound_box[i]) for i in (0,6)]
   dist=np.minimum(dist,gap(part,r,front&(x>lo[0]-7)&(x<hi[0]+7)&(z>lo[2]-7)&(z<hi[2]+7))-.55)
  f=smooth((dist-.55)/4.2)
  a[:,1:]=r[:,None]+(a[:,1:]-r[:,None])*(.035+.965*f[:,None,None])
  rad*=.12+.88*smooth(dist/2.7)[:,None]
 if name in ('Head','Body','Arm.R','Arm.L'):
  if name=='Body':
   neck=gap('Head',r,z>97)
   arm=np.minimum(*[gap('Arm.'+side,r,(z>55)&(sign*x>12)) for side,sign in [('L',1),('R',-1)]])
   h=smooth((12-neck)/10);u=smooth((10-arm)/9)
   f=np.maximum(h,u)
   a[:,1:]=r[:,None]+(a[:,1:]-r[:,None])*(1-.52*f[:,None,None])
   rad*=1+.24*f[:,None]
  else:
   head=name=='Head'
   dd=gap('Body',r,z<146 if head else np.abs(x)<62)
   f=smooth(((15 if head else 12)-dd)/11)
   a[:,1:]=r[:,None]+(a[:,1:]-r[:,None])*(1+.58*f[:,None,None])
   a[:,:,2]-=(1.65 if head else .85)*f[:,None]*np.linspace(0,1,5)
   if not head:a[:,:,0]-=np.sign(x[:,None])*1.35*f[:,None]*np.linspace(0,1,5)
   rad*=1+.34*f[:,None]
 m=ob.evaluated_get(dg).data
 v=np.array([p.co[:] for p in m.vertices]);tri=np.array([t.vertices[:] for t in m.loop_triangles])
 b=BVHTree.FromPolygons(v,tri,all_triangles=True)
 near=[b.find_nearest(p) for p in r]
 q=np.array([t[0][:] for t in near]);ids=tri[[t[2] for t in near]]
 p0,p1,p2=v[ids].transpose(1,0,2)
 e=p1-p0;l=p2-p0;n=np.cross(e,l)
 w=np.linalg.solve(np.stack([e,l,n],axis=2),(q-p0)[:,:,None])[:,:,0]
 w=np.stack([1-w[:,0]-w[:,1],w[:,0],w[:,1]],axis=1)
 frame=np.stack([e,np.cross(n,e),n],1);frame/=np.linalg.norm(frame,axis=2,keepdims=True)
 inv=np.array([Matrix(t).to_euler()[:] for t in frame])
 def put(key,val,t='FLOAT_VECTOR'):
  at=d.attributes.new(key,t,'CURVE');at.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',val.astype('f' if t=='FLOAT_VECTOR' else 'i').flatten())
 for i in range(3):put('Vertex '+str(i),ids[:,i],'INT')
 put('Bind weights',w);put('Rest root',q);put('Inverse frame',inv)
 a[:,0]=q
 d.attributes['position'].data.foreach_set('vector',a.flatten());d.attributes['radius'].data.foreach_set('value',rad.flatten())
 d.surface=ob
 mod=o.modifiers.new('Follow surface','NODES');mod.node_group=g;mod.properties.inputs['Socket_2']['value']=ob;o.update_tag()
 bpy.context.view_layer.update()
 check=np.empty(a.size,'f');o.evaluated_get(dg).data.attributes['position'].data.foreach_get('vector',check)
 print(name,np.max(abs(check-a.flatten())),np.max(abs(w)),flush=True)
for o in list(bpy.context.scene.objects):
 if o.type=='CURVES' and not o.modifiers:bind(o)
bpy.context.preferences.filepaths.save_version=0
print(bpy.ops.wm.save_as_mainfile(filepath='/work/out/munimuni.blend'))
