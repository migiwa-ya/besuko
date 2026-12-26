# Taper forearm up to the wrist
pivot=b.data.objects.new('Wrist plane',None)
s.collection.objects.link(pivot)
pivot.location.z=60
pivot.hide_render=True;pivot.hide_set(True)
m=mod(hand,'SIMPLE_DEFORM','Forearm taper')
m.deform_method='TAPER'
m.deform_axis='Z'
m.origin=pivot
m.limits=(0,60/230)
m.factor=-.16
# Project strokes onto each side. Shape tissue along surface normals.
g=b.data.node_groups.new('Surface anatomy','GeometryNodeTree')
for t in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=t,socket_type='NodeSocketGeometry')
def node(t,x,y):
    n=g.nodes.new(t);n.location=(x,y);return n
def wire(n,k,v):
    if isinstance(v,b.types.NodeSocket):g.links.new(v,n.inputs[k])
    else:n.inputs[k].default_value=v
def mathnode(op,a,c,x,y):
    n=node('ShaderNodeMath',x,y);n.operation=op
    wire(n,0,a);wire(n,1,c);return n.outputs[0]
def vec(op,a,c,x,y):
    n=node('ShaderNodeVectorMath',x,y);n.operation=op
    wire(n,0,a);wire(n,3 if op=='SCALE' else 1,c);return n.outputs[0]
def ramp(a,start,end,height,x,y):
    n=node('ShaderNodeMapRange',x,y);n.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate([a,start,end,height,0.]):wire(n,i,v)
    return n.outputs[0]
pos=node('GeometryNodeInputPosition',-1600,0).outputs[0]
normal=node('GeometryNodeInputNormal',0,480).outputs[0]
blur=node("GeometryNodeBlurAttribute",260,480);blur.data_type="FLOAT_VECTOR";wire(blur,"Value",normal);wire(blur,"Iterations",5);normal=blur.outputs[0]
sep=node('ShaderNodeSeparateXYZ',-1400,0);wire(sep,0,pos)
front=mathnode('MULTIPLY',ramp(sep.outputs[1],-14,-4,1,-1500,550),
               ramp(sep.outputs[1],-32,-41,1,-1500,870),-1220,650)
back=ramp(sep.outputs[1],14,3,1,-1190,300)
flat=vec('MULTIPLY',pos,(1,0,1),-1150,-320)
total=None
row=0
def stroke(name,paths,mask,profile,source=flat,loop=False):
    global total,row
    y=-650*row;row+=1
    cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=8
    for path in paths:
        sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(path)-1)
        for idx,(bp,pt) in enumerate(zip(sp.bezier_points,path)):
            bp.co=pt if len(pt)==3 else (pt[0],0,pt[1])
            if source==flat and len(path)>2 and idx in (0,len(path)-1):bp.co=(pt[0],profile[0][0]*(.84 if mask==back or name=="Flexors" else .34),pt[1])
            bp.handle_left_type=bp.handle_right_type='AUTO'
        sp.use_cyclic_u=loop
    o=b.data.objects.new(name,cu);s.collection.objects.link(o)
    o.hide_render=True;o.hide_set(True)
    info=node('GeometryNodeObjectInfo',-900,y);wire(info,'Object',o)
    mesh=node('GeometryNodeCurveToMesh',-680,y);wire(mesh,0,info.outputs['Geometry'])
    prox=node('GeometryNodeProximity',-450,y);prox.target_element='EDGES'
    wire(prox,0,mesh.outputs[0]);wire(prox,'Sample Position',source)
    a=None
    for j,(width,depth) in enumerate(profile):
        f=ramp(prox.outputs['Distance'],0,width,depth,-200,y-j*300)
        a=f if a==None else mathnode('ADD',a,f,20,y)
    a=mathnode('MULTIPLY',a,mask,230,y)
    total=a if total==None else mathnode('ADD',a,total,450,y)
stroke('Extensors',[
[(1,76),(5,99),(8,135),(9,155)],
[(-4,72),(-5,95),(-7,124),(-8,151)],
[(-9,79),(-14,101),(-23,128),(-28,144)],
[(-16,77),(-25,100),(-37,130)],
[(14,78),(26,92),(43,105),(52,118)],
[(-5,35),(-5,54),(-3,72)]],back,[(7,1.4),(3,.40)])
stroke('Metacarpals',[[(9,155),(9,161)],[(-8,153),(-8,159)],[(-28,145),(-28,149)],[(-41,134),(-41,138)]],back,[(13,1.72)])
stroke('Flexors',[[(4,34),(4,47),(5,61)],[(16,41),(16,52),(18,66)]],front,[(6,1.14),(3,.32)])
stroke('Palm folds',[
[(-43,111),(-30,116),(-20,122),(-14,127),(-4,139),(4,147),(13,153)],
[(-32,94),(-23,103),(-16,111),(-10,120),(-3,130),(3,137),(12,146),(20,152)],
[(17,149),(9,140),(5,131),(3,121),(3,109),(4,99),(8,89),(14,81),(22,76)],
[(-26,70),(-15,65),(-3,65),(14,71),(24,73)],
[(-23,62),(-10,59),(8,63),(18,67)],
[(-46,126),(-37,129),(-27,135)],
[(33,134),(40,123),(48,113)]],front,[(5,-.76),(1.3,-.72)])
stroke('Secondary folds',[
[(-17,75),(-9,83),(-6,103),(-8,116)],
[(-12,125),(-14,113),(-6,101),(1,90)],
[(-5,69),(0,79),(0,91)],
[(9,137),(7,122),(7,111),(10,95),(18,84),(24,80)],
[(-40,114),(-28,120),(-19,125)],
[(-7,131),(-11,141),(-10,150)],
[(-31,136),(-21,139),(-12,146)],
[(-20,58),(-5,56),(9,60)]],front,[(1.4,-.34)])
stroke('Thenar', [[(15,85),(22,100),(30,112)],[(-18,83),(-26,97),(-32,109)]],front,[(20,1.85)])
stroke('Dorsal arch',[[(-8,68),(-9,94),(-9,126),(-8,158)]],back,[(44,1.75)])
stroke('Wrist cushion',[[(-16,74),(-6,76),(9,80)]],front,[(16,1.4)])
stroke('Digital pads',[[(-35,132),(-25,141),(-12,147),(8,154)]],front,[(12,1.7)])
stroke('Palmar joints',[
[(-49,133),(-43,130),(-35,131)],
[(-40,146),(-31,143),(-23,145)],
[(-23,157),(-14,155),(-5,156)],
[(-1,166),(8,164),(18,166)],
[(-2,163),(7,162),(15,163)],
[(34,136),(41,130),(53,122)],
[(38,136),(47,130),(54,126)],
[(44,139),(52,134),(60,131)]],front,[(2.6,-.39),(1.1,-.29)])
stroke('Wrist tendons',[[(-14,20),(-13,47),(-13,63)],[(14,21),(14,46),(12,68)]],back,[(15,1.1)])
stroke('Palm branches',[
[(-23,76),(-19,82),(-15,90),(-12,99)],
[(-33,107),(-29,110),(-22,116),(-16,123)],
[(-39,119),(-32,121),(-26,124)],
[(-16,142),(-11,133),(-7,127)],
[(-11,117),(-5,110),(2,101)],
[(9,83),(18,79),(24,78)],
[(18,94),(26,90),(34,88)],
[(11,103),(21,96),(33,92),(39,92)],
[(19,109),(28,102),(37,99),(42,99)],
[(27,115),(33,109),(42,105)],
[(21,120),(28,125),(34,129)],
[(28,137),(34,128),(44,119)],
[(-17,72),(-10,70),(-3,70),(5,72)]],front,[(1.2,-.19)])
def finish():
    out=node('NodeGroupOutput',1250,0)
    move=node('GeometryNodeSetPosition',1000,0)
    wire(move,0,node('NodeGroupInput',720,230).outputs[0])
    relax=node('GeometryNodeBlurAttribute',690,-240)
    wire(relax,'Value',total);wire(relax,'Iterations',1);wire(relax,'Weight',.48)
    wire(move,'Offset',vec('SCALE',normal,relax.outputs[0],730,0))
    wire(out,0,move.outputs[0])
    mod(hand,'NODES','Anatomy').node_group=g

# Local projections onto the distal phalanges
def plane(center,angle,turn,roll,near,far,twist=0):
    y=-650*row
    r=Euler((rad(angle),0,rad(turn))).to_matrix() @ Euler((0,0,rad(roll))).to_matrix() @ Euler((0,rad(twist),0)).to_matrix()
    base=vec('SUBTRACT',pos,center,-2250,y)
    comp=[]
    for i,axis in enumerate(r.col):
        dt=node('ShaderNodeVectorMath',-2040,y-190*i);dt.operation='DOT_PRODUCT'
        wire(dt,0,base);wire(dt,1,axis);comp.append(dt.outputs['Value'])
    c=node('ShaderNodeCombineXYZ',-1800,y)
    wire(c,0,comp[0]);wire(c,2,comp[2])
    nearMask=ramp(comp[1],near,near-3,1,-1800,y-200)
    farMask=ramp(comp[1],far,far+3,1,-1600,y-200)
    return c.outputs[0],mathnode('MULTIPLY',nearMask,farMask,-1380,y)
def nail(name,center,p,q,roll,w,l,twist=0):
    loc,mask=plane(center,p,q,roll,3.4,12,twist)
    stroke(name,[[(0,-l),(.74*w,-.84*l),(w,-.38*l),(.93*w,.65*l),(.68*w,.89*l),(0,l),(-.68*w,.89*l),(-.93*w,.65*l),(-w,-.38*l),(-.74*w,-.84*l)]],mask,[(.96,-.56),(2.4,.09)],loc,True)
nail('Thumb nail',(54,-49,168),112,-37,-45,6.7,7.8,-50)
nail('Index nail',(47,-62,220),126,23,0,6.1,6.6)
nail('Middle nail',(11,-65,198),141,36,14,6.5,7.3)
nail('Ring nail',(-15,-61,170),142,36,16,6,6.6)
nail('Little nail',(-28,-53,144),141,43,18,5.1,5.7)
def joint(name,center,p,q,w):
    loc,mask=plane(center,p,q,25,5,13)
    stroke(name,[[(-w,-.5),(-w*.46,.5),(0,.7),(w*.55,.3),(w,-.8)],
      [(-w*.92,-2.3),(-w*.45,-1.5),(0,-1.8),(w*.66,-2.8)],
      [(-w*.7,2.3),(0,3),(w*.8,1.7)]],mask,[(1.15,-.36)],loc)
joint('Thumb IP',(62,-33,151),56,-22,9)
joint('Index DIP',(40,-49,218),77,23,8)
joint('Middle DIP',(1,-54,205),99,31,7.8)
joint('Ring DIP',(-24,-50,180),104,30,7.5)
joint('Little DIP',(-33,-48,149),105,40,6.4)
joint('Index PIP',(22,-24,209),60,15,9)
joint('Middle PIP',(-15,-27,199),70,11,9)
joint('Ring PIP',(-33,-26,177),69,6,8.7)
joint('Little PIP',(-43,-31,151),80,14,7)
finish()

