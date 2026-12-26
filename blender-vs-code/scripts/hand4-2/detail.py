import numpy as np
def sculpt(P,F,digits):
    def g(v):return np.exp(-v*v)
    def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
    n=unit(np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]))
    N=unit(np.column_stack([np.bincount(F.ravel(),np.repeat(t,4)) for t in n.T]))
    x,y,z=P.T
    disp=np.zeros_like(x)
    front=np.clip(-N[:,1]*1.6,0,1)*np.clip((y+41)/8,0,1)
    back=np.clip(N[:,1]*1.6,0,1)*np.clip((y+9)/10,0,1)
    # Quadratic Bezier furrows and muscle ridges
    def line(mask,a,b,c,width,amp,roll=0):
        A,B,C=np.array([a,b,c],float)
        dx,dz=C-A
        t=np.clip(((x-A[0])*dx+(z-A[1])*dz)/(dx*dx+dz*dz),0,1)
        for _ in range(4):
            u,v=A[:,None]+(2*(B-A))[:,None]*t+(A-2*B+C)[:,None]*t*t
            du,dv=(2*(B-A))[:,None]+2*(A-2*B+C)[:,None]*t
            t=np.clip(t+((x-u)*du+(z-v)*dv)/(du**2+dv**2),0,1)
        r=np.sqrt((x-u)**2+(z-v)**2)/width
        disp[:]+=mask*np.sin(np.pi*t)**1.25*(amp*g(r)+roll*g(r*.32))
    def fold(a,b,c,w=.94,h=.95):
        line(front,a,b,c,w*.76,-h*.84,-.46*h)
    fold((-55,108),(-21,124),(-9,167))
    fold((-41,90),(-10,145),(10,156),1.2,1.1)
    fold((14,153),(-20,106),(11,73),1.35,1.55)
    fold((-19,82),(-11,105),(-17,135),.72,.55)
    fold((-55,116),(-29,127),(-26,149),.72,.58)
    fold((-56,125),(-41,128),(-38,141))
    fold((-31,68),(-5,58),(28,79),1.35,1.05)
    fold((-29,65),(-9,50),(22,73),1,.68)
    fold((-28,70),(-9,64),(0,86),.78,.63)
    fold((-32,97),(-20,89),(-23,77),.86,.52)
    fold((5,108),(13,90),(30,84),.79,.44)
    fold((21,139),(36,127),(47,116),1,1)
    fold((21,134),(33,126),(41,113),.84,.75)
    fold((-18,170),(-7,166),(7,169),1.15,1.2)
    fold((-17,171),(-7,171),(6,167),.75,.7)
    line(front,(12,145),(-2,94),(25,72),10,4.1)
    line(front,(-51,113),(-34,97),(-20,71),10,2)
    for a,b,c,w,h in [(4,4,5,3,2),(11,14,21,2.6,1.5),(-8,-1,1,4,1)]:
        line(front,(a,17+a*.6),(b,46),(c,73),w,h*.86)
    for a,b,c,h in [(-12,-8,-5,164),(-15,-18,-24,162),(-20,-29,-41,150),(-24,-39,-52,134)]:
        line(back,(a,72),(b,109),(c,h),2.45,1.45,1.04)
        disp[:]+=back*4.4*g((x-c)/7.3)*g((z-h+3)/8)
    line(back,(12,68),(32,105),(50,131),3.2,2.4,1.68)
    for a in [-20,-6,5,19]:
        line(back,(a*.58,16+a*.64),(a,55),(a*.78,97-a*.3),2.8,1.05)
    # Pads of the palm and transitions into the wrist
    disp+=front*(3.8*g((x-16)/16)*g((z-92)/14)+2.1*g((x+14)/13)*g((z-76)/10)
        -2*g((x+6)/5)*g((z-101)/23)+1.8*g((x+1)/12)*g((z-162)/7))
    disp+=back*(2.4*g((x+24)/7)*g((z-66)/8)+1.7*g((x-22)/6)*g((z-73)/10))
    fold((-33,88),(-21,85),(-11,102),.86,.33)
    fold((-31,78),(-20,79),(-9,91),.87,.34)
    fold((-8,123),(-6,91),(4,83),.88,.67)
    fold((-31,134),(-12,135),(3,152),.86,.43)
    fold((-52,106),(-34,115),(-18,143),.82,.58)
    fold((-29,65),(-14,54),(3,69),.78,.61)
    fold((-24,59),(-15,53),(20,69),.76,.52)
    fold((-4,137),(2,144),(11,151),.85,.59)
    fold((18,133),(40,120),(40,109),.84,.73)
    for j in (0,1.1,2.6,3.3,5.1):
        fold((5+j*4,116+j*2),(19+j*4,92+j*2),(33+j*2,96+j*3),.74,.32)
    # flexion folds between pads
    fold((-16,173),(-6,172),(7,173),1.34,1.41)
    fold((-17,175),(-6,171),(5,175),.78,.88)
    fold((-15,165),(-7,164),(8,162),.85,.65)
    fold((-52,119),(-37,127),(-14,161),.82,.49)
    fold((-30,106),(-16,115),(-20,142),.81,.53)
    fold((-27,121),(-11,139),(-1,154),.76,.55)
    fold((-35,76),(-23,67),(-7,90),.85,.39)
    fold((-9,111),(-2,84),(15,78),.85,.76)
    fold((-7,100),(5,74),(15,82),1.06,.64)
    fold((13,139),(18,126),(36,121),.82,.7)
    fold((17,137),(34,124),(45,120),.74,.79)
    fold((28,132),(38,130),(50,120),.73,.61)
    line(front,(-51,129),(-26,142),(3,166),5,1.69)
    line(front,(-38,99),(-33,81),(-13,70),6,1.14)
    line(front,(-14,72),(-1,70),(19,78),4,1.12)
    line(front,(-30,60),(-17,51),(4,60),1.7,.51)
    line(back,(-14,68),(-18,88),(-30,106),2.24,.98)
    line(back,(-18,92),(-9,101),(-3,137),1.95,.65)
    line(back,(12,66),(20,97),(39,120),2.8,1.12)
    line(back,(-30,86),(-15,67),(23,73),1.1,-.42)
    line(back,(-29,76),(-4,65),(19,68),1,-.31)
    for i,path in enumerate(digits):
        d=np.array(path)
        # distal frame and nail plate
        axis=unit(d[7,:3]-d[5,:3])
        top=[[-.36,-.3,.87],[-.11,-.67,.75],[-.11,-.69,.76],[-.09,-.71,.72],[.71,-.66,.08]][i]
        side=unit(np.cross(axis,top));top=np.cross(side,axis)
        tilt=[.31,.41,.40,.39,.46][i]
        axis,top=unit(axis-tilt*top),unit(top+tilt*axis)
        U,V,H=(np.array([side,axis,top])@(P-d[7,:3]).T)
        w,L=[(6.12,8.55),(6.08,8.28),(5.7,8.1),(4.78,6.7),(6.32,9.1)][i]
        V+=[.31,.29,.3,.29,.27][i]*L
        # rounded proximal edge and squarer free edge
        power=np.where(V<0,2.5,3.22)
        r=(abs(U/w)**power+abs(V/L)**power)**(1/power)
        mask=np.clip((H-1)/3,0,1)*np.clip((N@top)*2,0,1)*np.clip((16-H)/3,0,1)
        target=d[7,3]*.866+.035*V-.036*U**2-.013*V**2
        disp[:]+=mask*(np.clip((target-H),-1.8,.74)*np.clip((1.095-r)*6,0,1)-.61*g((r-1)/.083)+.16*g((r-1.13)/.105))
        for j in ([3,5] if i==4 else [1,3,5]):
            ax=unit(d[j+1,:3]-d[j-1,:3])
            outward=unit(unit(d[j,:3]-d[j-1,:3])-unit(d[j+1,:3]-d[j,:3]))
            if j==5:outward=unit(.55*outward+.85*top)
            if j==1:outward=np.array([0,1,.4])
            q=P-d[j,:3]
            t=q@ax
            radius=d[j,3]
            m=np.clip((radius+4-np.linalg.norm(q,axis=1))/3,0,1)
            k=N@outward
            lateral=q@unit(np.cross(ax,outward))
            a=t+.033*lateral**2+.18*np.sin(.68*lateral+i)
            bend=np.clip(k,0,1)**1.4
            creases=.50*g(a/.68)+.32*g((a-2.3-.12*lateral)/.63)+.30*g((a+3+.2*lateral)/.7)
            if j==1 or (i==4 and j==3):creases*=.43
            if j==5 and i==4:
                outward=unit(np.array([.72,.16,.68]))
                k=N@outward
            inner=t-.025*lateral**2+.11*lateral
            disp[:]+=m*(.59*g(t/5)+.68*bend*g((abs(lateral)-3)/3)*g(t/5)-bend*creases-np.clip(-k,0,1)*(1.2*g(inner/1.1)+.62*g((inner+2.9+.2*lateral)/.82)))
            # soft tissue on either side of the folding line
            disp[:]+=m*np.clip(-k,0,1)*(.79*g((inner-4)/3.7)+.56*g((inner+6)/3.2))
    P+=disp[:,None]*N
