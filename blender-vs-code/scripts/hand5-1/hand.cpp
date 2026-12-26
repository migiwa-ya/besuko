#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <initializer_list>
#include <iterator>
#include <numbers>
#include <queue>
#include <utility>
#include <vector>
using namespace std;
struct V{
 double x=0,y=0,z=0;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(double a)const{return{x*a,y*a,z*a};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double len()const{return sqrt(dot(*this));}
 V unit()const{return *this*(1/max(1e-12,len()));}
};
double sat(double x){return clamp(x,0.,1.);}
double step(double x){x=sat(x);return x*x*(3-2*x);}
double sq(double x){return x*x;}
double G(double x){return exp(-x*x);}
double mix(double a,double b,double t){return a+(b-a)*t;}
double join(double a,double b,double w){return min(a,b)-w*.25*sq(max(0.,1-abs(a-b)/w));}
struct Ball{V p;double r;};
using Path=vector<Ball>;
Path fingers[]={
{{{4,-2,158},12.2},{{8,-13,177},10.85},{{15,-27,194},11.6},{{24,-40,205},10.4},{{37,-54,212},9.65},{{48,-64,215},8.72},{{57,-71,219},8.9}},
{{{-14,0,155},12.7},{{-16,-8,174},11.3},{{-18,-25,192},12},{{-6,-41,198},10.8},{{7,-56,202},10.6},{{19,-65,197},9.3},{{28,-71,194},9.3}},
{{{-32,-5,145},12},{{-35,-20,160},10.8},{{-32,-32,172},11.2},{{-19,-44,175},10.6},{{-6,-54,175},10.3},{{4,-63,169},9},{{12,-69,163},8.7}},
{{{-42,-10,132},10.2},{{-46,-22,137},9.2},{{-40,-34,146},9},{{-30,-44,151},8.2},{{-21,-51,150},8.4},{{-14,-57,147},7.6},{{-7,-62,142},7.35}},
{{{23,-13,91},15},{{39,-22,105},14.5},{{54,-28,119},13.6},{{60,-33,137},12.2},{{65,-39,153},13.1},{{60,-48,161},11.9},{{57,-55,170},11.5}}
};
struct Segment{
 V a,d;double l,r,h;
 Segment(Ball A,Ball B):a(A.p),d(B.p-a),l(d.len()),r(A.r),h(B.r-r){d=d.unit();}
 double dist(V p)const{
 V v=p-a;double u=v.dot(d),s=max(0.,v.dot(v)-u*u);
 double t=sat((u+h*sqrt(s/(l*l-h*h)))/l);
 return sqrt(s+sq(u-t*l))-r-h*t;
 }
};
struct Section{double z,x,w,y,b;};
Section slices[]={{-5,0,35,0,30},{0,0,34.5,0,29.5},{32,-.5,30.4,0,27},{51,-1,29.5,0,26},{64,-1,30,0,26},{74,-2,32,0,25},{92,-6,38,0,23},{110,-9,41,1,21},{130,-12,42,2,20},{147,-15,35,2,18},{157,-14,29,2,15},{165,-10,26,1,10},{171,-2,19,0,5},{174,0,1,0,1}};
double palm(V p){
 double x=p.x,z=p.z+step((p.z-95)/48)*max(0.,-x-5)*.55;
 if(z>=174)return 30;
 int i=0;while(slices[i+1].z<z)i++;
 auto a=slices[i],b=slices[i+1],c=slices[max(i-1,0)],e=slices[min(i+2,int(size(slices))-1)];
 double l=b.z-a.z,t=(z-a.z)/l;
 auto interp=[&](double Section::*k){return mix(a.*k,b.*k,step(t))+l*t*(1-t)*((1-t)*(b.*k-c.*k)/(b.z-c.z)-t*(e.*k-a.*k)/(e.z-a.z));};
 double w=interp(&Section::w),r=interp(&Section::b),u=(x-interp(&Section::x))/w;
 double m=step((z-64)/60),yc=interp(&Section::y)-m*9*min(1.,sq(u));
 double v=(p.y-yc)/r;
 double f=u*u+v*v-.48*min(1.,sq(u))*min(1.,sq(v))*(.4+.6*m);
 return (sqrt(f)-1)*mix(r,w,sat(abs(u)*.85))+step((z-169)/5)*16;
}
double oval(V p,V center,V radii,double angle){
 V d=p-center;double c=cos(angle),s=sin(angle);
 return (sqrt(sq((d.x*c-d.z*s)/radii.x)+sq(d.y/radii.y)+sq((d.z*c+d.x*s)/radii.z))-1)*radii.y;
}
constexpr double H=.64;
constexpr int X=241,Y=205,Z=378,S=X*Y;
vector<float> field(S*Z,40);
vector<int> id(S*Z,-1);
V pos(int i){return {(i%X)*H-68,(i/X%Y)*H-87,(i/S)*H-.23};}
// Grow a solid from the deepest point. Each new voxel must attach
// along one disk of faces. Do not create a diagonal-only contact.
void solidify(){
 vector<char> state(field.size(),0);
 int seed=min_element(field.begin(),field.end())-field.begin();
 priority_queue<pair<float,int>> todo;
 int dir[]={1,-1,X,-X,S,-S};
 auto enqueue=[&](int i){
 if(!state[i]&&field[i]<0){state[i]=1;todo.emplace(-field[i],i);}
 };
 enqueue(seed);
 while(!todo.empty()){
 int p=todo.top().second;todo.pop();state[p]=0;
 auto has=[&](int offset){return state[p+offset]==2;};
 int faces=0,opposite=0;
 for(int i:{0,2,4}){
 int a=has(dir[i])+has(dir[i+1]);faces+=a;opposite+=a==2;
 }
 if(p!=seed&&(faces==0||(faces==2&&opposite)||(faces==4&&opposite==2)||faces==6))continue;
 bool ok=true;
 for(int i:{-1,1})for(int j:{-X,X})for(int k:{-S,S}){
 if(!has(i)&&!has(j)&&has(i+j))ok=false;
 if(!has(i)&&!has(k)&&has(i+k))ok=false;
 if(!has(k)&&!has(j)&&has(k+j))ok=false;
 if(!has(i)&&!has(j)&&!has(k)&&has(i+j+k))ok=false;
 }
 if(!ok)continue;
 state[p]=2;
 for(int a:dir)enqueue(p+a);
 }
 for(int i=0;i<field.size();i++)if(field[i]<0&&state[i]!=2)field[i]=.18;
}
void fillField(){
 for(int i=0;i<S*Z;i++){
 V p=pos(i);if(p.z>176||p.y<-54)continue;
 double d=palm(p);
 d=join(d,oval(p,{-23,-8,151},{13,10,14},.28),5);
 d=join(d,oval(p,{-37,-13,140},{10,9,12},.28),5);
 d=join(d,oval(p,{-5,-8,158},{16,11,15},.14),5);
 d=join(d,oval(p,{23,-18,103},{21,19,36},.44),10);
 d=join(d,oval(p,{-30,-14,104},{13,11,33},-.43),8);
 d=join(d,oval(p,{30,-16,119},{14,10,18},-.85),10);
 field[i]=d;
 }
 for(int j=0;j<5;j++){
 auto &f=fingers[j];vector<float> tmp(S*Z,40);
 for(int k=1;k<f.size();k++){
 Segment s(f[k-1],f[k]);V mid=(f[k-1].p+f[k].p)*.5;
 double R=s.l*.5+max(f[k-1].r,f[k].r)+12;
 for(int z=max(0,int((mid.z-R)/H));z<min(Z,(int)((mid.z+R)/H)+2);z++)
 for(int y=max(0,int((mid.y+87-R)/H));y<min(Y,(int)((mid.y+87+R)/H)+2);y++)
 for(int x=max(0,int((mid.x+68-R)/H));x<min(X,(int)((mid.x+68+R)/H)+2);x++){
 int i=x+y*X+z*S;tmp[i]=join(tmp[i],s.dist(pos(i)),1.6);
 }}
 for(int i=0;i<S*Z;i++)if(tmp[i]<15)field[i]=join(field[i],tmp[i],j==4?10:mix(8,.45,step((f[0].p.y-pos(i).y-5)/14)));
 }
 for(int i=0;i<S;i++)field[i]=.23;
 // Remove diagonal ambiguities in grid faces before dual meshing.
 // Diffuse the distance field near the skin to soften transitions.
 vector<float> aux(field);
 for(int k=0;k<7;k++){
 for(int i=2*S;i<S*(Z-1);i++){
 if(abs(field[i])<4)aux[i]=.25*field[i]+.125*(field[i-1]+field[i+1]+field[i-X]+field[i+X]+field[i-S]+field[i+S]);
 }
 field.swap(aux);
 }
 solidify();
 for(int pass=0;pass<8;pass++){
 int changed=0;
 for(int i=S;i<S*(Z-1)-X-1;i++){
 if(abs(field[i])>2) continue;
 for(auto [a,b]:{pair{1,X},pair{1,S},pair{X,S}}){
 auto inside=[](int j){return field[j]<0;};
 if(inside(i)==inside(i+a+b)&&inside(i+a)==inside(i+b)&&inside(i)!=inside(i+a)){
 int j=inside(i)?i+a:i;field[j]=-.12;changed++;
 }
 }}
 if(!changed)break;
 }
}
vector<V> v,normalVec;
vector<array<int,4>> faces;
void mesh(){
 int axes[]={1,X,S};
 for(int i=0;i<S*(Z-1);i++){
 if(i%X==X-1||i/X%Y==Y-1)continue;
 int corner[]={i,i+1,i+X,i+X+1,i+S,i+S+1,i+S+X,i+S+X+1};
 int count=0;for(int j:corner)count+=field[j]<0;
 if(!count||count==8)continue;
 V sum;int m=0;
 for(int k=0;k<3;k++)for(int a=0;a<8;a++)if(!(a&(1<<k))){
 int j=corner[a],b=j+axes[k];
 if((field[j]<0)==(field[b]<0))continue;
 sum=sum+pos(j)+(pos(b)-pos(j))*(field[j]/(field[j]-field[b]));m++;
 }
 id[i]=v.size();v.push_back(sum*(1./m));
 for(int k=0;k<3;k++)if((field[i]<0)!=(field[i+axes[k]]<0)){
 int a=axes[(k+1)%3],b=axes[(k+2)%3];
 if(field[i]>=0)swap(a,b);
 faces.push_back({id[i],id[i-a],id[i-a-b],id[i-b]});
 }
 }
}
void smooth(int rounds){
 vector<V>s(v.size());vector<int>w(v.size());
 for(int it=0;it<rounds;it++){
 fill(s.begin(),s.end(),V{});fill(w.begin(),w.end(),0);
 for(auto f:faces)for(int j=0;j<4;j++){
 int a=f[j];s[a]=s[a]+v[f[(j+1)%4]];w[a]++;
 }
 for(int i=0;i<v.size();i++)v[i]=v[i]*.25+s[i]*(.75/w[i]);
 }
 normalVec.assign(v.size(),{});
 for(auto f:faces){
 V n=(v[f[2]]-v[f[0]]).cross(v[f[3]]-v[f[1]]);
 for(int a:f)normalVec[a]=normalVec[a]+n;
 }
 for(auto &n:normalVec)n=n.unit();
}
// Palm folds and tendons in the projected x,z plane.
struct Stroke{
 vector<V> path;
 double width,height;
 double value(V p) const{
 p.y=0;double best=1e5,along=0;
 for(int i=1;i<path.size();i++){
 V a=path[i-1],ab=path[i]-a;
 V delta=p-a;
 double t=sat(delta.dot(ab)/ab.dot(ab));
 V q=delta-ab*t;
 if(q.dot(q)<best){best=q.dot(q);along=i-1+t;}
 }
 if(best>width*width*14)return 0;
 double fade=step(min(along,path.size()-1-along)*.155);
 double s=sqrt(best)/width;
 return height*fade*(G(s)-(height<0?.145:.10)*G(s/2.5));
 }
};
Stroke stroke(initializer_list<pair<double,double>> pts,double w,double h){
 Stroke s{{},w,h};for(auto [x,z]:pts)s.path.push_back({x,0,z});
 // corner cutting
 for(int i=0;i<2;i++){
 vector<V> q{s.path.front()};
 for(int k=1;k<s.path.size();k++){
 V a=s.path[k-1],b=s.path[k];
 q.push_back(a*.75+b*.25);q.push_back(a*.25+b*.75);
 }
 q.push_back(s.path.back());s.path=q;
 }
 return s;
}
vector<Stroke> front={
 stroke({{28,134},{37,125},{46,120},{57,118}},.88,-.55),
 stroke({{36,122},{41,116},{52,111}},.78,-.46),
 stroke({{21,93},{28,89},{39,86}},1,-.50),
 stroke({{19,91},{23,87},{35,83}},.9,-.4),
 stroke({{24,96},{32,92},{42,90}},.83,-.38),
 stroke({{29,100},{37,96},{47,95}},.92,-.32),
 stroke({{-46,107},{-34,116},{-18,130}},.7,-.44),
 stroke({{-29,74},{-23,78},{-17,84},{-15,92}},.92,-.52),
 stroke({{-6,109},{2,94},{10,81},{21,77}},.78,-.44),
 stroke({{-27,135},{-21,146},{-21,162}},.83,-.38),
 stroke({{-43,121},{-34,127},{-27,135}},1,-.73),
 stroke({{-15,58},{-7,55},{4,58}},.83,-.48),
 stroke({{-2,166},{8,166},{22,165}},.85,-.87),
 stroke({{-4,159},{7,160},{21,159}},1,-.56),
 stroke({{-52,106},{-36,114},{-22,125},{-12,138},{6,151},{18,161}},1.23,-1.08),
 stroke({{-39,97},{-26,111},{-9,129},{2,141},{19,155}},1.05,-.85),
 stroke({{22,155},{9,145},{4,128},{4,110},{10,94},{22,82},{31,81}},1.45,-1.18),
 stroke({{9,144},{1,129},{-3,103},{3,85},{15,77}},.85,-.44),
 stroke({{-17,72},{-8,85},{-8,108},{-12,130},{-7,151}},.9,-.46),
 stroke({{-29,69},{-17,65},{-2,68},{10,74},{27,78}},1.36,-.9),
 stroke({{-26,62},{-12,60},{8,68},{22,72}},.9,-.57),
 stroke({{-34,76},{-20,72},{-9,76}},1.1,-.50),
 stroke({{25,85},{17,94},{12,107},{14,124},{24,133}},7,2.35),
 stroke({{-33,79},{-25,91},{-19,105},{-16,119}},7.5,2.2),
 stroke({{-43,111},{-32,120},{-17,134},{0,150}},4,1.2),
 stroke({{33,137},{39,127},{54,118},{64,118}},1.12,-.95),
 stroke({{32,134},{40,121},{57,113}},.82,-.61),
 stroke({{-7,175},{4,173},{19,172}},1,-.9),
 stroke({{-6,172},{6,171},{15,170}},.7,-.46),
 stroke({{3,22},{4,41},{7,59},{9,68}},3.3,2.3),
 stroke({{14,24},{14,42},{17,62},{22,72}},3.5,2.1),
 stroke({{-15,33},{-11,46},{-4,55},{0,63}},4.5,1.45)
};
vector<Stroke> rear={
 stroke({{1,68},{4,94},{8,118},{9,141},{9,162}},3.9,2.55),
 stroke({{-7,71},{-7,96},{-9,121},{-11,153}},3.7,2.7),
 stroke({{-12,69},{-15,97},{-26,121},{-31,145}},3.7,2.6),
 stroke({{-20,67},{-24,94},{-35,114},{-43,131}},3.4,1.95),
 stroke({{9,69},{21,87},{40,102},{55,124}},4.4,2.35),
 stroke({{-2,17},{-3,44},{-4,72}},3.9,1.1),
 stroke({{13,21},{10,40},{9,63}},4.6,1.2),
 stroke({{-19,26},{-20,45},{-24,63}},4.2,1.2)
};
void detail(V &p,V n){
 double d=0;
 if(p.z<180){
 double weight=step(abs(p.y)/5)*step((abs(n.y)-.12)/.6)*step((p.y+42)/10);
 if(weight>0)for(auto &s:p.y<0?front:rear)d+=weight*s.value(p)*(s.height<0?.62:.86);
 if(p.y>0)for(int k=0;k<4;k++){V a=p-fingers[k][0].p;d+=step(p.y/6)*step(n.y*1.6)*4.1*G(a.x/8)*G((a.z+4)/10);}
 }
 for(int j=0;j<5;j++){
 auto &f=fingers[j];
 V a=f[6].p,b=f[4].p,t=(a-b).unit();
 V up[]={{-.34,-.53,1},{.05,-.52,1},{0,-.53,1},{0,-.54,1},{.455,-.79,.59}};
 V side=t.cross(up[j]).unit(),top=side.cross(t);
 double r=f[6].r,u=(p-a).dot(side)/r,q=(p-a).dot(t)/r,h=(p-a).dot(top)/r;
 if(q>-1.65&&q<1.3&&abs(u)<1.3&&h>0&&h<1.4){
 double w=j==4?.59:.67;
 double s=pow(pow(abs(u/w),2.65)+pow(abs((q+.105)/.86),2.65),1/2.65)-1;
 double factor=step((h-.27)/.28)*step((1.38-h)/.2);
 double goal=1.003-.42*u*u-.195*sq(q+.48)-(j==0?.24*max(-.04,q+.17):0);
 double depth=(goal-h)*r*step((.23-s)/.46);
 depth+=-.435*G(s/.088)+.09*G((s-.16)/.14)+.245*step(-s/.09);
 p=p+top*(factor*depth);
 }
 // Fleshy pads on the inner arcs, and gentle narrowing above each joint.
 for(int k=0;k<3;k++){
 V base=f[2*k].p,tip=f[2*k+2].p,ab=tip-base;
 V axis=ab.unit(),delta=p-base;
 double len=ab.len(),z=delta.dot(axis);
 if(z<0||z>len)continue;
 V radial=delta-axis*z;
 double radius=mix(f[2*k].r,f[2*k+2].r,z/len);
 if(abs(radial.len()-radius)>4.8)continue;
 V outward=k==2?top:(axis-(f[2*k+4].p-tip).unit()).unit();
 double facing=n.dot(outward);
 double fade=step((4.8-abs(radial.len()-radius))/2.5)*step(radial.unit().dot(n));
 d+=fade*sq(sin(numbers::pi*z/len))*((k==2?.86:1.06)*step(-facing*1.25)-.36*step(facing*1.2)+.17);
 }
 for(int k:{2,4}){
 Ball joint=f[k];V delta=p-joint.p;
 if(j==4&&k==2)continue; if(delta.len()>joint.r*1.65)continue;
 V in=(joint.p-f[k-2].p).unit(),out=(f[k+2].p-joint.p).unit();
 V axis=(in+out).unit(),back=(in-out).unit();
 double l=delta.dot(axis),facing=n.dot(back);
 double taper=step((1.62-delta.len()/joint.r)/.4);
 double line=l+.65*(1-facing)+.32*sin(.5*delta.x+j);
 if(facing>0){
 d+=taper*step(facing*1.4)*(j==4?.62:1.)*(.86*G(l/4)-.41*G(line/.65)-.32*G((line-2.6)/.63)-.27*G((line+2.4)/.68));
 }else d-=taper*step(-facing*1.45)*(.62*G(l/.95)+.28*G((l+2)/.8));
 }
 }
 p=p+n*d;
 // Final silhouette adjustments, blended across the joint regions.
 double thumb=step((p.x-33)/14)*step((p.z-134)/32)*step((194-p.z)/15);
 double web=step((p.x-1)/16)*step((44-p.x)/16)*G((p.z-154)/16);
 double hypothenar=step((-p.x-27)/19)*G((p.z-116)/10);
 double thenar=step((p.x-32)/19)*G((p.z-111)/9);
 p.x+=3.9*thumb-4.45*web-2.65*hypothenar-2.48*thenar;
 p.z-=1.05*thumb+1.75*G((p.x-6)/13)*G((p.z-203)/10)*G((p.y+55)/16);
}
int main(){
 fillField();mesh();smooth(7);
 for(int i=0;i<v.size();i++)detail(v[i],normalVec[i]);
 double hi=0;for(auto p:v)hi=max(hi,p.z);
 for(auto p:v)printf("v %.5f %.5f %.5f\n",p.x,p.y,max(0.,p.z)*230/hi);
 for(auto f:faces)printf("f %d %d %d %d\n",f[0]+1,f[1]+1,f[2]+1,f[3]+1);
}
