import numpy as np
from numpy import exp,sqrt,maximum as mx,minimum as mn
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def g(x):return exp(-x*x)
def smooth(a,b,k):return mn(a,b)-mx(k-abs(a-b),0)**2/(4*k)
def spline(t,data):
    a=np.array(data,float)
    u=a[:,0];v=a[:,1:]
    m=np.gradient(v,u,axis=0)
    i=np.clip(np.searchsorted(u,t)-1,0,len(u)-2)
    h=u[i+1]-u[i];s=np.clip((t-u[i])/h,0,1)
    return [(1-s)**2*((1+2*s)*w[i]+s*h*d[i])+s**2*((3-2*s)*w[i+1]+(s-1)*h*d[i+1]) for w,d in zip(v.T,m.T)]
# palm: height, ulnar edge, radial edge, volar and dorsal limits
palm=[[0,-34.8,35.45,-30,30],[42,-32,29.6,-26,26],[62,-32,28,-25,28],[73,-35,30,-26,27],[90,-45,32,-27,23],[110,-54,33,-26,21],[125,-58,32,-23,20],[140,-59,20,-21,19],[153,-55,11,-20,18],[165,-46,5,-18,16],[174,-31,9,-14,11],[184,-15,4,-7,5]]
# coordinates and local flesh radius
digits=[
[[-6,0,146,14],[-6,-2,167,12.3],[-4.8,-11,185,11.8],[2.5,-23,206,11.7],[12,-36,213,10.6],[18,-47,218,10.25],[26,-58,219.6,9.3],[31.6,-67,222.3,7.8]],
[[-23,2,143,14],[-24,2,163,13],[-27.7,-10,181,11.6],[-29.6,-21,194.5,11.8],[-21,-35,200,10.7],[-12,-48,204,10.6],[-3,-58,199,10],[5.3,-64,196,8.3]],
[[-40,0,132,13],[-41,0,153,12],[-44,-10,165,11],[-45,-22,176.6,10.6],[-36,-35,177.3,10.55],[-28,-45,177.5,10],[-20,-53,172,9],[-12.6,-59,166,7.8]],
[[-50,-3,121,9.5],[-51,-7,137,10.1],[-53,-19,143,9.5],[-52.2,-30,147,9.2],[-48,-36,150,8.8],[-43,-41,150.3,8.8],[-36,-46,145.7,8],[-29,-50,141.5,6.6]],
[[18,-7,94,18],[28,-15,108,19],[41.2,-22,122,15.6],[44.6,-30,135,12.45],[48.4,-39,150,11.8],[49,-45,157,12.8],[42.8,-52,164,11.45],[38.4,-57,173.25,10]]]
step=.636
axes=[np.arange(a,b,step,dtype='f') for a,b in [(-75,75),(-86,44),(-3,243)]]
X,Y,Z=[a.reshape(tuple(-1 if i==j else 1 for i in range(3))) for j,a in enumerate(axes)]
l,r,f,b=spline(Z,palm)
c=(l+r)/2;w=(r-l)/2;u=(X-c)/w
v=(Y-(b+f)/2)/((b-f)/2)
power=2.22+.65*g((Z-140)/42)
D=((abs(u)**power+abs(v)**power)**(1/power)-1)*((b-f)/2)
D+= (5*g((X+13)/18)*g((Z-125)/25)-7*g((X+34)/16)*g((Z-111)/27)-7*g((X-16)/17)*g((Z-105)/27))*np.clip(-v,0,1)
D=-smooth(-D,166-Z-.009*(X+10)**2,13)
D=D.astype('f')
def sweep(path,width):
    a=np.array(path)
    lo,hi=a[:,:3].min(0),a[:,:3].max(0)
    pad=a[:,3].max()+width+3
    sl=tuple(slice(*np.searchsorted(t,[i-pad,j+pad])) for i,j,t in zip(lo,hi,axes))
    x,y,z=np.ix_(*[t[s] for t,s in zip(axes,sl)])
    field=np.full(D[sl].shape,100,'f')
    for p,q in zip(a,a[1:]):
        vec=(q-p).astype('f');dx,dy,dz=x-float(p[0]),y-float(p[1]),z-float(p[2])
        t=np.clip((dx*vec[0]+dy*vec[1]+dz*vec[2])/np.dot(vec[:3],vec[:3]),0,1)
        dist=sqrt((dx-t*vec[0])**2+(dy-t*vec[1])**2+(dz-t*vec[2])**2)-float(p[3])-t*vec[3]
        field=mn(field,dist)
    if width==3:
        old=hand[sl].copy()
        if i:
            h=[0,175,164,149][i]
            ramp=z-h-.52*y
            gap=mn(1.15,ramp*.75)
            mid=(field-old)*.5
            field=-smooth(-field,-mid-gap,2.6)
            old=-smooth(-old,mid-gap,2.6)
        hand[sl]=smooth(old,field,1.2)
        return
    D[sl]=smooth(D[sl],field,width)
sweep([[16,-14,91,15],[21,-18,105,18],[26,-15,122,15]],10)
sweep([[13,-5,138,9],[26,-10,132,8],[36,-16,129,10.5]],9)
hand=np.full_like(D,80)
for i,d in enumerate(digits):
    sweep(np.array(spline(np.linspace(0,7,29),np.column_stack((np.arange(8),d)))).T,9 if i==4 else 3)
D=mx(D,-Z)
# surface nets: average edge crossings per active voxel, connect around lattice edges
D=smooth(D,hand,5.5)
# remove diagonal ambiguities on grid faces
for _ in range(3):
    for j in range(3):
        q=np.moveaxis(D,j,0)
        a,b,c,d=q[:,:-1,:-1],q[:,1:,:-1],q[:,:-1,1:],q[:,1:,1:]
        amb=((a<0)==(d<0))&((b<0)==(c<0))&((a<0)!=(b<0))
        for f in (a,b,c,d):f[amb]=mn(f[amb],-.04)
inside=D<0
shape=D.shape
stride=np.array([shape[1]*shape[2],shape[2],1])
ids=np.full(D.size,-1,'i')
corners=np.indices((2,2,2)).reshape(3,8).T@stride
count=sum(inside.ravel()[i:i+D.size-corners[-1]].astype('b') for i in corners)
cells=np.where((count>0)&(count<8))[0]
ids[cells]=np.arange(len(cells))
points=np.zeros((len(cells),3));weights=np.zeros(len(cells))
faces=[]
for j in range(3):
    a,b,c=np.roll(stride,-j)
    for off in [0,b,c,b+c]:
        val=D.ravel()[cells+off];end=D.ravel()[cells+off+a]
        idx=np.where((val<0)!=(end<0))[0]
        base=cells[idx]+off
        points[idx]+=np.array(np.unravel_index(base,shape)).T
        points[idx,j]+=val[idx]/(val[idx]-end[idx])
        weights[idx]+=1
        if off==0:
            quad=ids[base[:,None]-[0,b,b+c,c]]
            quad[val[idx]>0]=quad[val[idx]>0,::-1]
            faces.append(quad)
P=points/weights[:,None]*step+[t[0] for t in axes]
F=np.vstack(faces)
assert F.min()>=0
def relax(p,n):
    a=F.ravel();b=np.roll(F,1,axis=1).ravel()
    num=np.bincount(a)[:,None]
    for _ in range(n):
        p+=.65*(np.column_stack([np.bincount(a,t[b]) for t in p.T])/num-p)
relax(P,9)
# detail
from detail import sculpt
sculpt(P,F,digits)
# slight shearing to reflect wrist posture
P[:,0]+= .75*g((P[:,2]-31)/26)
relax(P,1)
# Local contour adjustments in mm, blended into the surrounding anatomy
x,y,z=P.copy().T
P[:,0]+=(
    -3.55*g((x-45)/17)*g((z-106)/13)
    -1.92*g((x-35)/13)*g((z-81)/9)
    +2.6*g((x-11)/11)*g((z-155)/10)
    +1.12*g((x-6)/9)*g((z-179)/9)
    -1.35*g((x+12)/10)*g((z-181)/8)
    -1.2*g((x+20)/10)*g((z-183)/10)
    +1.1*g((x+58)/11)*g((z-114)/7)
    -1.33*g((x+31)/12)*g((z-59)/10)
    +.69*g((x-29)/10)*g((z-58)/10)
    -.66*g((x-58)/9)*g((z-149)/7)
    -.89*g((x-45)/7)*g((z-175)/7)
    -.63*g((x-35)/11)*g((z-217)/9))
P[:,2]+=(
    1.83*g((x-26)/16)*g((z-211)/7)
    -.91*g((x-17)/8)*g((z-228)/5)
    +1.06*g((x+30)/8)*g((z-205)/6)
    -.65*g((x+44)/8)*g((z-187)/5)
    +.58*g((x-34)/6)*g((z-182)/6)
    +1.05*g((x-55)/6)*g((z-166)/7)
    -.61*g((x-26)/9)*g((z-139)/5))

P[:,2]=mx(P[:,2]-.28,0)
P*=230/P[:,2].max()
with open('../out/model.obj','w') as out:
    np.savetxt(out,P,fmt='v %.5f %.5f %.5f')
    np.savetxt(out,F+1,fmt='f %d %d %d %d')
