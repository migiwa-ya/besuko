import bpy,numpy as np
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
piles=[o for o in bpy.context.scene.objects if o.type=='CURVES']
def read(d):
 a=np.empty(len(d.points)*3,'f');d.attributes['position'].data.foreach_get('vector',a)
 return a.reshape(-1,5,3)
def test(step):
 bpy.context.view_layer.update();ds=[];neg=[]
 for o in piles:
  p=o.parent;b=BVHTree.FromObject(p,dg)
  raw=read(o.data);a=read(o.evaluated_get(dg).data)
  dist=np.array([b.find_nearest(v)[3] for v in a[:,0]])
  ds.extend(dist)
  if step:neg.extend(b.find_nearest(v)[3] for v in raw[::30,0])
  print(step,p.name,len(dist),dist.mean(),dist.max(),abs(a-raw).max(),flush=True)
 print('TOTAL',len(ds),np.mean(ds),max(ds),'control',np.mean(neg) if neg else '-',flush=True)
test(0)
for o in piles:
 p=o.parent
 p.shape_key_add(name='Basis')
 key=p.shape_key_add(name='Flex')
 z0=(p.bound_box[0][2]+p.bound_box[6][2])/2
 for v in key.data:
  x,y,z=v.co
  v.co.x+=.26*(z-z0)
  v.co.y+=.004*(z-z0)**2
  v.co.z-=.13*x
 key.value=1
test(1)
for o in piles:o.parent.shape_key_clear()
