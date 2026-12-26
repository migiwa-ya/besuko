# saddle frame
P=S+T*137
rod(S+T*119,P+T*4,21,3,32,25)
rod(P-32*Y,P+32*Y,14,2,24)
for s in [-1,1]:
 bolt(P+31*s*Y,s*Y,9)
 pipe([C-121*X+s*60*Y+39*Z,C-80*X+s*53*Y-3*Z,P-47*X+s*23*Y,P+s*21*Y,P+42*X+s*21*Y+5*Z,C+97*X+s*25*Y+31*Z,C+143*X+s*18*Y+42*Z],5,16)
 for x,y,z in [(-111,92,53),(-60,97,37),(139,34,50)]:
  ball(C+x*X+s*y*Y+z*Z,8,20,(1,.55,1))
 # coil
 p=C-76*X+s*52*Y-5*Z
 pipe([p+(10*cos(t))*X+10*sin(t)*Y+(t*.87+1)*Z for t in np.linspace(0,8*pi,65)],2.25,10,1)
p=S+T*25-X*22
rod(p-Y*14,p+Y*14,9,1)
bolt(p-Y*13,-Y,7)
rod(M-Y*18,M+Y*18,24,4,32)
bolt(M+X*22,X,6)
for t in [.17,.74]:
 p=S+t*(H-S)
 rod(p-8*X,p+8*X,18,1)
 rod(p-7*X-Y*16-6*Z,p+7*X-Y*16-6*Z,6,1)
for p in [H+D*44,F]:
 for h,l,r0 in [(8,5,24),(-15,4,24),(13,9,21)]:rod(p+D*h,p+D*(h+l),r0,1,32)
# brake assemblies
def brake(front):
 c=(W if front else 0)*X+350*Z
 n=radial(radians(103 if front else 60));u=np.cross(Y,n)
 def pt(h,w,t=0):return c+n*h+Y*w+u*t
 rod(pt(388,0,-66 if front else 75),pt(388,0,22),7,1)
 for s in [-1,1]:
  pipe([pt(298,s*38,s*6),pt(326,s*40,s*6-6),pt(356,s*43,s*6-6),pt(375,s*37,s*6),pt(383,s*19,s*6),pt(384,0,s*6),pt(383,-s*39,s*6)], [12,7,8,10,10,10,7],18)
  rod(pt(298,s*12),pt(298,s*47),10,2,20)
  rod(pt(298,s*18,-24),pt(298,s*18,24),8,2)
  bolt(pt(298,s*47),s*Y,9)
  bolt(pt(365,s*45,s*6-2),s*Y,6)
 rod(pt(383,-39,-6),pt(410,-39,-6),6,1)
 for h in [397,407]:rod(pt(h,-39,-6),pt(h+7,-39,-6),10,1,12)
 rod(pt(388,0,12),pt(388,0,22),12,2)
 bolt(pt(388,0,22),u,8)
 return pt(413,-39,-6),n
front,nf=brake(True);rear,nr=brake(False)
for s in [-1,1]:
 d=unit(s*Y-X*.27-Z*.050);p=grip(s)+d*26
 rod(p-d*16,p+d*16,21,2,32)
 q=p+X*23-Z*48
 pipe([p-Z*9,p+X*14-Z*28,q,q+X*16],[16,12,14,11])
 rod(p+X*13-Z*24-Y*17,p+X*13-Z*24+Y*17,7,1)
 bolt(p+X*13-Z*24+s*Y*17,s*Y,6)
 pipe([q,q+X*11+d*35+Z*3,q+X*22+d*83-Z*2,q+X*27+d*142-Z*19,q+X*28+d*154-Z*28],[11,9,7,6,7],18)
 ball(q+X*28+d*154-Z*28,7)
 rod(q,q-s*Y*34,8,1)
 start=q-s*Y*32
 if s<0:
  t=S+.74*(H-S)-Y*17-Z*7
  pipe([start,[1073,-264,983],[1083,-207,947],[1061,-150,895],[1019,-95,843],[958,-49,807],[891,-23,790],t,S+.46*(H-S)-Y*17-Z*7,S+.17*(H-S)-Y*17-Z*7,S-Y*17-Z*7,[273,-24,762],rear+nr*31,rear],3.5,14,8,name='Rear cable')
 else:
  pipe([start,[1052,240,970],[1057,146,928],[1078,58,860],[1104,-9,792],front],3.5,14,8,name='Front cable')
# folded stand
p=B-X*253+Y*53-Z*43
rod(p-12*Y,p+19*Y,12,2)
q=p+Y*16
t=46*X+Y*75+Z*265
rod(q,t+unit(q-t)*10,9,2)
rod(t,t+unit(q-t)*32,12,3)
rod(q,q+unit(t-q)*43,13,2)
bolt(q+3*Y,Y,8)
# bridges, fender clips and hub details
def bridge(c,d):
 rod(c-38*Y,c+38*Y,9,2,24)
 rod(c,c+d,7,1,20)
bridge(A([245.,0,677]),-X*54+Z*12)
bridge(A([1068.,0,670]),X*42+Z*25)
rod(A([384.,-36.,297.]),A([384.,36.,297.]),10,1)
rod(A([384.,0,297]),A([358.,0,297]),7,1)
rod(p,p+Z*69-Y*12,9,2)
for x,a in [(0,159),(W,181)]:
 c=x*X+350*Z;d=radial(radians(a))
 pipe([c+d*(347+25*cos(t))+Y*30*sin(t) for t in np.linspace(-1.14,1.14,11)],4.5,14,3)
 for s in [-1,1]:
  ball(c+d*359+Y*26*s,5)
  rod(c+34*s*Y,c+45*s*Y,20,1,32,14)
  rod(c+47*s*Y,c+58*s*Y,14,1,32)
  rod(c+78*s*Y,c+81*s*Y,6,1,24)
  for j in range(16):
   t=(j*2+(s>0)+(.59 if x else .58))*tau/32
   p=c+27*radial(t)+s*34*Y
   rod(p-Y*s,p+Y*s*2,2.3,.8,10)
for s in [-1,1]:
 pipe([C+x*X+s*w*.68*Y+(l+.106*(h-l))*Z for x,w,h,l in sections[2:-2]],2.5,12,2)
# rear nut and pedal hardware
p=350*Z-77*Y
rod(p,p-5*Y,14,1,28)
rod(p-5*Y,p-15*Y,11,1,6)
rod(p-14*Y,p-17*Y,7,1,24)
for s in [-1,1]:
 c=B+s*(140*Y-124*X+152*Z)
 for j in [-1,1]:
  for k in [-1,1]:
   p=c+j*X*39+k*Y*44
   for d in [-1,1]:
    rod(p+Z*d*14,p+Z*d*17,3,.6,6)
  rod(c+X*j*42-14*Z,c+X*j*42+14*Z,4,1)
 rod(c+52*Y*s,c+56*Y*s,8,1)
# adjusters, washers and axle collars
for s in [-1,1]:
 c=B+Y*s*76
 rod(c+Y*s*9,c+Y*s*17,15,2,36)
 rod(c+Y*s*20,c+Y*s*22,9,1,28)
 d=unit(s*Y-X*.27-Z*.050)
 p=grip(s)+d*26+X*23-Z*48
 rod(p-s*Y*23,p-s*Y*31,9,1,12)
 rod(p-s*Y*29,p-s*Y*39,6,1,20)
for u in [front,rear]:
 rod(u,u+Z*5,5,1)
