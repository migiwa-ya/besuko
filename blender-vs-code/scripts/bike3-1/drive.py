def radial(a):return cos(a)*X+sin(a)*Z
def rim(c,r,w,h):
 turn('Ring',c,Y,[(-h,r+w-1),(1-h,r+w),(h-1,r+w),(h,r+w-1),(h,r-w+1),(h-1,r-w),(1-h,r-w),(-h,r-w+1)],100,True)
def bolt(c,d,r):
 rod(c,c+d*r*.4,r,0.6,20)
 rod(c+d*r*.35,c+d*r*.86,r*.75,.5,6)
def gear(c,R,N,phase):
 vs=[radial(phase+tau*(j+t)/N)*(R+h) for j in range(N) for t,h in [(0,-4),(.16,-3),(.38,3),(.48,4),(.62,3),(.84,-3)]]
 loft('Teeth',[[c+Y*y+v*k for v in vs] for y,k in [(-3,.87),(-3,1),(3,1),(3,.87)]],True,reverse=True)
G=B-Y*56
U=350*Z-Y*56
R=95.5;r=R*14/36

rod(U-4*Y,U+21*Y,33,2,36)
rim(G,85,6,5)
# five lobed spider
def star(t):
 a=radians(90)+t*tau/5
 return radial(a)
outline=[star(i+s)*v for i in range(5) for s,v in [(0,86),(.11,84),(.156,78),(.185,59),(.222,48),(.27,43),(.34,39),(.41,38),(.5,37),(.59,38),(.66,39),(.73,43),(.778,48),(.815,59),(.844,78),(.89,84)]]
loft('Spider',[[G+Y*y+v*k for v in outline] for y,k in [(-6,.94),(-5,.987),(-3,1),(3,1),(5,.987),(6,.94)]],reverse=True)
for j in range(5):bolt(G+star(j)*73-5*Y,-Y,7)
# external tangent loop
a=atan2(-69,550);b=acos((r-R)/np.linalg.norm(G-U))
top=a+b;low=a-b
L=np.linalg.norm(G-U+(R-r)*radial(top))
total=2*L+2*b*R+(tau-2*b)*r
N=2*round(total/(2*tau*R/36))
def chain(t):
 if t<L:return U+r*radial(top)+t/L*(G-U+(R-r)*radial(top))
 t-=L
 if t<2*b*R:return G+R*radial(top-t/R)
 t-=2*b*R
 if t<L:return G+R*radial(low)+t/L*(U-G+(r-R)*radial(low))
 return U+r*radial(low-(t-L)/r)
gear(G,R,36,top+(L/(total/N)%1)*tau/36)
gear(U,r,14,top)
points=[chain(total*j/N) for j in range(N)]
for i,p in enumerate(points):
 q=points[(i+1)%N];d=unit(q-p);v=np.cross(d,Y);mid=(p+q)/2
 rod(p-5*Y,p+5*Y,4.65,n=12,name='Roller')
 rod(p-9.5*Y,p+9.5*Y,2.85,.55,12,name='Pin')
 for s in [-1,1]:
  poly=[mid+v*4]+[p+6.4*(v*cos(t)-d*sin(t)) for t in np.linspace(-.24,pi+.24,9)]+[mid-v*4]+[q+6.4*(-v*cos(t)+d*sin(t)) for t in np.linspace(-.24,pi+.24,9)]
  loft('Link',[[mid+(x-mid)*k+Y*(s*(4.5+2.25*(i%2))+y) for x in poly] for y,k in [(-1.15,.94),(-.8,1),(.8,1),(1.15,.94)]],reverse=True)
def rect(w,h,r):
 return [(sx*(w-r)+r*cos(t),sy*(h-r)+r*sin(t)) for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(pi*j/2,pi*(j+1)/2,6)]
def pedal(c):
 for u,v,h,w in [(X,Y,52,47),(Y,-X,47,52)]:
  for j in [-1,1]:
   loft('Pedal cage',[[c+u*x+Z*z+v*(j*(h-5)+y) for x,z in rect(a,b,r)] for a,b,r,y in [(w-6,12,4,-5),(w-4,14,5,-3),(w-4,14,5,3),(w-6,12,4,5),(w-12,7,3,5),(w-13,6,2,4),(w-13,6,2,-4),(w-12,7,3,-5)]],True,reverse=True)
   if u is Y:continue
   for k in [-1,1]:
    p=c+u*(w-8.2)*k+v*j*(h-8)
    rod(p-Z*13.6,p+Z*13.6,9,2)
    for side in [-1,1]:rod(p+Z*side*12,p+Z*side*16,4,.8,10)
 rod(c-54*Y,c+54*Y,10,2)
for s in [-1,1]:
 p=B+Y*s*76;q=p+s*(-X*124+Z*152)
 rod(B+Y*s*40,p+Y*s*8,18,2,32)
 rod(p-10*Y,p+10*Y,23,3,32)
 rod(p+s*Y*15,p+s*Y*21,12,2,24)
 pipe([p,p+(q-p)*.15,p+(q-p)*.7,q],[17,14,14,15],24)
 rod(q-Y*13,q+Y*13,16,2,28)
 rod(q-Y*8*s,q+Y*71*s,8,1)
 pedal(q+Y*64*s)
