# Area-weighted normals
Q=P[F]
C=np.cross(Q[:,2]-Q[:,0],Q[:,3]-Q[:,1])
N=unit(A([np.bincount(F.ravel(),np.repeat(k,4)) for k in C.T]).T)
x,y,z=P.T
nx,ny,nz=N.T
h=np.zeros(len(P))
front=np.clip(-ny*2,0,1)
back=np.clip(ny*2,0,1)
# tendons and bones
for a,b,c in [(-14,-8,489),(-83,-31,483),(-136,-48,447),(-163,-65,412)]:
 t=(z-236)/(c-236)
 dx=x-b-(a-b)*t-6*np.sin(t*3.14)
 h+=back*((4*G(dx/8)+2.3*G(dx/23))*G((t-.57)/.47)**2+8*G((x-a)/27)*G((z-c+4)/34))*G((y-46)/64)
for a,b in [(9,.04),(39,.18),(57,.15)]:
 h+=front*G((z-155)/58)*G((x-a-b*(z-160))/10)*3.7
for a in [-33,-14,22,59]:
 h+=back*G((z-165)/85)*G((x-a+.08*(z-160))/10)*3
# digit-local creases and nails
for j,dig in enumerate(digits):
 pts=A(dig)[:,:3]
 tip=pts[-1]
 T=unit(tip-pts[-3])
 B=A([(-.65,-.47,1),(-.1,-1.17,1),(-.1,-1.18,1),(-.1,-1.18,1),(.72,-.86,.11)][j])
 U=unit(np.cross(T,B))
 W=np.cross(U,T)
 I=np.linalg.norm(P-tip,axis=1)<74
 u,v,w=((P[I]-tip)@A([U,T,W]).T).T
 r=dig[-1][3]
 a=[20,20.8,18.7,15.6,21.5][j]
 b=[26,27,25,21,30][j]
 l=v+4
 d=((abs(u/a)**2.65+abs(l/b)**2.65)**(1/2.65)-1)*a
 mask=np.clip((w-6)/9,0,1)
 target=r*.92-.011*u*u-.006*l*l-.17*v
 h[I]+=mask*(np.clip((target-w)*.21,-1.6,1.6)*np.clip((6-d)/8,0,1)+.42*np.tanh(-d/1.3)*G(d/4)-1.28*G((d-.8)/1.3)+.09*G((d-4)/2.4))
 # secondary folds wrapping around the distal knuckle
 J=np.linalg.norm(P-pts[4],axis=1)<51
 u,v,w=((P[J]-pts[4])@A([U,T,W]).T).T
 g=(v+.012*u*u-.18*u)
 h[J]+=np.clip(w/18,0,1)*G(u/28)*(1.05*G(g/18)-.78*G((g-2)/1.7)-.68*G((g+6+.14*u)/1.8)-.51*G((g-11)/1.8))
 for k in [2,4]:
  R=dig[k][3]
  J=np.linalg.norm(P-pts[k],axis=1)<1.67*R
  T1=unit(pts[k+1]-pts[k-1])
  B1=unit(unit(pts[k]-pts[k-1])-unit(pts[k+1]-pts[k]))
  U1=unit(np.cross(T1,B1))
  W1=np.cross(U1,T1)
  u,v,w=((P[J]-pts[k])@A([U1,T1,W1]).T).T
  if k==2 and j==4:continue
  m=v+.009*u*u+.09*u
  h[J]+=np.clip(w/R*1.4,0,1)*G(u/(R*.86))*(2.3*G(v/16)-1.65*G(m/1.8)-.84*G((m+7-.18*u)/1.7)-.87*G((m-9+.12*u)/1.8))
  h[J]-=np.clip(-w/R*1.5,0,1)*G(u/R)*(2.4*G((v-.008*u*u)/2.6)+1.3*G((v+8-.006*u*u)/2.5))
exec(open("/work/src/palm.py").read())
h*=np.clip(z/65,0,1)
P+=N*h[:,None]
# Final silhouette adjustments in the original modelling units
x,y,z=P.T.copy()
def region(cx,cz,rx,rz):
 return G((x-cx)/rx)*G((z-cz)/rz)
P[:,0]+=(-6*region(-21,557,61,56)*G((y+26)/89)
          +3*region(21,516,23,26)-5*region(49,449,32,34)
          +4.2*region(120,506,35,34)+3*region(109,427,29,28)
          +4*region(113,302,42,27)-3*region(100,257,26,18)
          -3.4*region(137,343,32,26)+2.5*region(-151,317,42,36)
          -3.2*region(-169,382,40,28)+2*region(-183,552,28,40)
          +3*region(122,695,33,22)-1.6*region(-109,11,20,22))
P[:,2]+=(4*region(-90,650,25,25)-3*region(-70,669,18,17)
          +3.5*region(-31,667,21,19)+3*region(-146,588,25,19)
          +3*region(-165,489,26,16)-3*region(60,713,22,15)
          -2.5*region(74,461,30,21))*np.clip(z/100,0,1)
