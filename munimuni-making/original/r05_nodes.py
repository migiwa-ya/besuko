import bpy
g=bpy.data.node_groups.new('Pile • Surface binding','GeometryNodeTree')
for direction in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
sock=g.interface.new_socket(name='Surface',in_out='INPUT',socket_type='NodeSocketObject')
def node(t,x,y):
 n=g.nodes.new(t);n.location=(x,y);return n
def link(a,b,i):g.links.new(a,b.inputs[i])
def attr(name,x,y,t='FLOAT_VECTOR'):
 n=node('GeometryNodeInputNamedAttribute',x,y);n.data_type=t;n.inputs['Name'].default_value=name;return n.outputs[0]
def vec(op,a,b,x,y):
 n=node('ShaderNodeVectorMath',x,y);n.operation=op;link(a,n,0);link(b,n,3 if op=='SCALE' else 1);return n.outputs[0]
inp=node('NodeGroupInput',-1600,650)
ob=node('GeometryNodeObjectInfo',-1360,550);ob.transform_space='RELATIVE';link(inp.outputs[1],ob,0)
pos=node('GeometryNodeInputPosition',-1340,260).outputs[0]
sep=node('ShaderNodeSeparateXYZ',-700,-680);link(attr('Bind weights',-920,-680),sep,0)
pts=[];terms=[]
for i in range(3):
 y=100-310*i
 s=node('GeometryNodeSampleIndex',-930,y);s.data_type='FLOAT_VECTOR';s.domain='POINT'
 link(ob.outputs['Geometry'],s,0);link(pos,s,'Value');link(attr('Vertex '+str(i),-1160,y,'INT'),s,'Index')
 pts.append(s.outputs[0]);terms.append(vec('SCALE',pts[i],sep.outputs[i],-450,y-480))
root=vec('ADD',vec('ADD',*terms[:2],-230,-430),terms[2],0,-540)
axes=node('FunctionNodeAxesToRotation',-230,130);axes.primary_axis='X';axes.secondary_axis='Y'
for i in [1,2]:link(vec('SUBTRACT',pts[i],pts[0],-650,350-215*i),axes,i-1)
rot=node('FunctionNodeRotateRotation',0,180)
link(attr('Inverse frame',-240,-120),rot,0);link(axes.outputs[0],rot,1)
def rotate(a,y):
 r=node('FunctionNodeRotateVector',260,y);link(a,r,0);link(rot.outputs[0],r,1);return r.outputs[0]
rel=vec('SUBTRACT',node('GeometryNodeInputPosition',-220,-800).outputs[0],attr('Rest root',-220,-930),0,-790)
p=node('GeometryNodeSetPosition',730,570)
link(inp.outputs[0],p,0);link(vec('ADD',root,rotate(rel,-260),500,-300),p,'Position')
st=node('GeometryNodeStoreNamedAttribute',970,570);st.data_type='FLOAT_VECTOR';st.domain='CURVE';st.inputs['Name'].default_value='nap_normal'
link(p.outputs[0],st,0);link(rotate(attr('nap_normal',0,440),420),st,'Value')
link(st.outputs[0],node('NodeGroupOutput',1220,570),0)
print(rot.rotation_space,sock.identifier)
