#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
using namespace std;
struct V{
 double x=0,y=0,z=0;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(double t)const{return{x*t,y*t,z*t};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 double sq()const{return dot(*this);}
 double len()const{return sqrt(sq());}
 V unit()const{return *this*(1/max(len(),1e-10));}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
double sq(double x){return x*x;}
double sat(double x){return clamp(x,0.,1.);}
double sm(double a,double b,double k){return min(a,b)-.25*k*sq(max(0.,1-abs(a-b)/k));}
double ga(double x){return exp(-x*x);}
double ramp(double t){t=sat(t);return t*t*(3-2*t);}
struct Row{double z,x,y,w,h,arch;};
Row profile[]={
{-20,0,0,37,33,0},{0,-1,0,36,29,0},{23,-1,0,33,29,0},{45,-1,0,31.8,27,0},{59,-1,0,31.5,27,0},{68,-1,0,32,26,1},{77,0,0,35,24,2},{91,-2,0,40,22,4},{110,-6,0,41,20,8},{130,-14,0,41,18,10},{140,-16,0,38,17,10},{151,-14,0,32,15,9},{163,-9,0,24,12,6},{175,-3,0,22,12,4},{190,10,0,15,9,3}};
Row section(double z){
 int i=1;while(i<12&&profile[i+1].z<z)i++;
 auto a=profile[i-1],b=profile[i],c=profile[i+1],d=profile[i+2];
 double h=c.z-b.z,t=sat((z-b.z)/h);
 auto f=[&](double Row::*m){return b.*m+(c.*m-b.*m)*ramp(t)+h*t*(1-t)*((1-t)*(c.*m-a.*m)/(c.z-a.z)-t*(d.*m-b.*m)/(d.z-b.z));};
 return {z,f(&Row::x),f(&Row::y),f(&Row::w),f(&Row::h),f(&Row::arch)};
}
double egg(V p,V o,V r,double angle=0){
 V q=p-o;double c=cos(angle),s=sin(angle);
 return (sqrt(sq((q.x*c-q.z*s)/r.x)+sq(q.y/r.y)+sq((q.x*s+q.z*c)/r.z))-1)*min({r.x,r.y,r.z});
}
double palm(V p,Row b){
 double x=p.x,y=p.y,z=p.z,u=(x-b.x)/b.w,v=(y-b.y+b.arch*u*u)/b.h;
 double d=(sqrt(u*u+v*v-.39*u*u*v*v/(1+max(0.,u*u+v*v-1)))-1)*b.h;
 double top=z-(168+.32*x-.006*x*x);
 d=-sm(-d,-top,13);
 if(z>52){
 d=sm(d,egg(p,{24,-21,105},{24,20,39},.51),9);
 d=sm(d,egg(p,{-29,-17,101},{17,14,37},-.48),9);
 d=sm(d,egg(p,{40,-16,105},{13,15,36},.66),10);
 d=sm(d,egg(p,{-15,-13,136},{33,10,15},-.95),10);
 d=sm(d,egg(p,{27,-17,121},{31,10,11},-.78),14);
 }
 return max(d,-z);
}
struct K{V p;double r;};
struct Finger{
 vector<K> key,path;
 V nail;
 Finger(initializer_list<K> pts,V n):key(pts),nail(n){
 for(int i=0;i+1<int(key.size());i++){
 auto a=key[max(i-1,0)],b=key[i],c=key[i+1],d=key[min(i+2,int(key.size()-1))];
 for(int j=0;j<8;j++){
 double t=j/8.,s=1-t;
 path.push_back({b.p+(c.p-b.p)*ramp(t)+((c.p-a.p)*s-(d.p-b.p)*t)*(.32*t*s),b.r+(c.r-b.r)*ramp(t)});
 }}
 path.push_back(key.back());
 }
 double dist(V p,double *param=nullptr)const{
 double best=1e6,t0=0;
 for(int i=0;i+1<int(path.size());i++){
 K a=path[i],b=path[i+1];V q=p-a.p,v=b.p-a.p;
 if(q.sq()>900)continue;
 double t=sat(q.dot(v)/v.sq()),r=a.r+t*(b.r-a.r);
 double h=(q-v*t).len()-r;
 if(h<best){best=h;t0=(i+t)/8;}
 }
 if(param)*param=t0;
 return best;
 }
};
Finger fingers[]={
 {{{{3,0,151},14},{{3,-9,172},12.45},{{6,-20,191},11.55},{{12,-30,204},12.1},{{20,-39,212},10.8},{{31,-48,219},10.6},{{41,-54,217},9.9},{{46.5,-57,217},9.1}}, {-.22,-1,.78}},
 {{{{-19,0,145},15},{{-18,-5,164},12},{{-18.5,-14,183},11},{{-22,-27,199},11.9},{{-13,-42,200},10.65},{{-1,-56,202},10.7},{{9,-62,192},10.2},{{16,-66,186},9.5}}, {.21,-1,.53}},
 {{{{-37,-6,134},14},{{-39,-12,148},11.5},{{-40,-22,162},10.6},{{-39.5,-36,177.8},11.35},{{-31,-45,176},10.1},{{-20,-53,175},10.4},{{-10,-60,164},9.6},{{-3,-63,157},8.9}}, {.26,-1,.5}},
 {{{{-46,-14,122},12},{{-48,-24,133},10},{{-49,-33,141},9.3},{{-47,-42,146},9.6},{{-41,-48,145},8.5},{{-35,-51,145},8.6},{{-27,-54,137},8},{{-22,-55,134},7.3}}, {.27,-1,.57}},
 {{{{32,-17,98},19},{{45,-23,110},16},{{51,-28,120},15},{{54.6,-34,131},12.65},{{58,-39,141},12.1},{{61.5,-44,149},13.3},{{55,-53,155},12.4},{{53,-57,162},10.9}}, {.03,-1,.53}}
};
double field(V p,Row b){
 double d=palm(p,b);
 if(p.z<70||p.y>27)return d;
 for(int i=0;i<5;i++){
 auto &fing=fingers[i];if(p.z<fing.key[0].p.z-23 || p.z>max(fing.key[5].p.z,fing.key[7].p.z)+18|| p.x<min(fing.key[3].p.x,fing.key[0].p.x)-24 || p.x>max(fing.key[5].p.x,fing.key[7].p.x)+21)continue;
 if(i==4&&(p.x<0||p.z>195))continue;
 double f=fingers[i].dist(p);
 d=sm(d,f,i==4?11:.5+10*sat((p.y+22)/17)*sat((175-p.z)/18));
 }
 return d;
}
vector<V> pts;
vector<array<int,3>> faces;
void mesh(){
 int nx=234,ny=190;
 const int S=nx*ny;
 vector<float> a(S*375);vector<int> id(a.size());
 double step=.658;
 int D[]={1,nx,S};
 for(int k=0;k<375;k++){
 double z=k*step-1.23;Row b=section(z);
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
 int l=k*S+j*nx+i;
 V p{i*step-69.15,j*step-83.17,z};
 a[l]=field(p,b);
 }}
 // Band-limit the field before sampling the surface.
 for(int r=0;r<4;r++){
 vector<float> b=a;
 for(int l=S;l<int(a.size())-S;l++){
 if(abs(a[l])>3)continue;
 double h=0;
 for(int d:D)h+=a[l+d]+a[l-d];
 b[l]=.25*a[l]+h*.125;}
 a.swap(b);}
 for(int r=0;r<5;r++){
 bool changed=false;
 for(int l=S+nx+1;l<int(a.size());l++){
 if(abs(a[l])>1)continue;
 for(int u=0;u<3;u++){
 int b=D[u],c=D[(u+1)%3];
 if((a[l]<0)==(a[l-b-c]<0)&&(a[l]<0)!=(a[l-b]<0)&&(a[l]<0)!=(a[l-c]<0)){
 int ix=l;for(int m:{l-b,l-c,l-b-c})if(a[m]>0&&(a[ix]<0||a[m]<a[ix]))ix=m;
 a[ix]=-.1;changed=true;}
 }}
 if(!changed)break;}
 for(int k=1;k<375;k++)for(int j=1;j<ny;j++)for(int i=1;i<nx;i++){
 int l=k*S+j*nx+i;
 V p{i*step-69.15,j*step-83.17,k*step-1.23};
 V E[]={{step,0,0},{0,step,0},{0,0,step}};
 int count=0;V sum;
 for(int t=0;t<3;t++){
 int u=(t+1)%3,v=(t+2)%3;
 for(int h=0;h<4;h++){
 int m=l-D[u]*(h%2)-D[v]*(h/2);
 double r=a[m],s=a[m-D[t]];
 if((r<0)==(s<0))continue;
 sum=sum+p-E[u]*(h%2)-E[v]*(h/2)-E[t]*(r/(r-s));count++;
 }}
 if(!count)continue;
 id[l]=pts.size();pts.push_back(sum*(1./count));
 for(int t=0;t<3;t++){
 int u=D[(t+1)%3],v=D[(t+2)%3];
 int m=l-u-v;if((a[m]<0)==(a[m-D[t]]<0))continue;
 if(a[m]<0)swap(u,v);
 faces.push_back({id[l],id[l-u],id[l-u-v]});
 faces.push_back({id[l],id[l-u-v],id[l-v]});
 }
 }
}
void smooth(int n){
 vector<V> b(pts.size());vector<int> deg(pts.size());
 for(auto f:faces)for(int i:f)deg[i]++;
 while(n--){
 fill(b.begin(),b.end(),V{});
 for(auto f:faces)for(int j=0;j<3;j++)b[f[j]]=b[f[j]]+pts[f[(j+1)%3]];
 for(int i=0;i<int(pts.size());i++)pts[i]=pts[i]*.3+b[i]*(.7/deg[i]);
 }}
// Local longitudinal, transverse and dorsal coordinates for each nail
void nails(V &p){
 for(int i=0;i<5;i++){
 auto &f=fingers[i];V q=p-f.key.back().p;
 if(q.sq()>450)continue;
 V a=(f.key.back().p-f.key[5].p).unit(),w=a.cross(f.nail).unit(),n=w.cross(a);
 double r=f.key.back().r,s=q.dot(a)/r,t=q.dot(w)/r,h=q.dot(n)/r;
 if(h<.22||s< -1.5){p=p-n*(.82*ga((h+.84)/.48)*ga((s-.12)/.89)*ga(t/.84));continue;}
 double u=(s+.019)/.837,v=t/(.643+.015*u);
 double d=(pow(pow(abs(u),2.7)+pow(abs(v),2.7),1/2.7)-1)*r*.68;
 double plate=1.018-.178*s-.183*s*s-.43*t*t;
 double blend=ramp((2.5-d)/3.25)*ramp((h-.22)/.37);
 double relief=(plate-h)*r*blend-.46*ga(d/.41)+.1*ga((d-.7)/.57);
 p=p+n*relief;
 }}
// Curves are specified in the XZ plane. The third coordinate stores
// the local width of a ridge. A negative height forms a crease.
struct Stroke{
 vector<V> path;
 double depth,fold;
 Stroke(V a,V b,V c,V d,double h,double f=0):depth(h),fold(f){
 for(int i=0;i<=28;i++){
 double t=i/28.,s=1-t;
 path.push_back(a*(s*s*s)+b*(3*s*s*t)+c*(3*s*t*t)+d*(t*t*t));}}
 double sample(double x,double z)const{
 double best=1e6,w=1,u=0;
 for(int j=0;j<28;j++){
 V p=path[j],v=path[j+1]-p;
 double a=x-p.x,b=z-p.y;
 if(a*a+b*b>best+100)continue;
 double t=sat((a*v.x+b*v.y)/max(.00001,v.x*v.x+v.y*v.y));
 double r=sq(a-t*v.x)+sq(b-t*v.y);
 if(r<best){best=r;u=(j+t)/28;w=p.z+t*v.z;}
 }
 double s=best/(w*w);if(s>34)return 0;
 return depth*ramp(u*4)*ramp((1-u)*4)*(exp(-s)+fold*(exp(-s/8)-.53*exp(-s/27)));
 }};
vector<Stroke> front={
 // Thenar and hypothenar borders, palmar flexion lines
 {{36,144,1.2},{37,133,.84},{51,128,.7},{67,134,1},-.93,.71},
 {{37,148,1.3},{39,139,.76},{48,133,.68},{63,136,1.2},-.85,.65},
 {{33,135,1.1},{40,126,.69},{47,122,.7},{61,123,1},-.75,.68},
 {{32,130,.8},{43,120,.66},{55,120,.75},{54,113,1.3},-.49,.55},
 {{23,124,.9},{32,115,.68},{48,110,.7},{49,100,1.2},-.31,.6},
 {{11,111,1},{19,101,.64},{39,102,.78},{43,92,.96},-.29,.6},
 {{10,105,1},{20,98,.66},{39,96,.81},{39,88,.93},-.29,.6},
 {{-31,88,1.1},{-19,77,.72},{-7,87,.76},{-4,98,1.2},-.49,.63},
 {{-22,138,.9},{-12,141,.66},{4,153,.67},{15,158,1.1},-.52,.6},
 {{22,151,1.2},{-3,133,1},{-8,78,.8},{20,71,1.6},-1.12,.98},
 {{16,155,1.2},{-7,142,.83},{-20,118,.88},{-52,110,1.2},-1.28,1},
 {{17,147,1.4},{-9,129,1.1},{-19,102,.73},{-39,89,1.1},-.85,.86},
 {{-21,146,.8},{-16,128,.7},{-21,87,1.1},{-31,76,1.6},-.5,.7},
 {{-27,129,1.1},{-19,134,.65},{-10,128,.65},{-7,164,1.2},-.49,.64},
 {{-18,141,1},{-9,121,.7},{6,85,.76},{-13,70,1},-.59,.64},
 {{-15,118,1},{-6,106,.67},{3,87,1},{7,73,1.3},-.54,.6},
 {{-32,76,1.7},{-17,59,.87},{14,80,1.1},{29,86,1.2},-1.06,.87},
 {{-30,69,1.7},{-19,54,.85},{9,71,1.1},{29,74,1.4},-.75,.88},
 {{-29,58,1.4},{-15,55,.9},{-4,56,.8},{23,66,1.1},-.28,.58},
 {{-40,84,1.7},{-31,76,.8},{-20,79,.8},{-11,86,1.1},-.68,.6},
 {{5,84,1},{16,79,.92},{30,82,1.1},{42,99,1.6},-.63,.86},
 {{31,137,1.5},{33,129,.87},{38,123,.81},{53,112,1.1},-.48,.65},
 {{28,132,1},{34,122,.7},{40,118,1},{50,106,1.5},-.36,.6},
 {{21,125,1.3},{31,112,.72},{38,108,.72},{42,97,1.2},-.45,.6},
 {{-56,124,1},{-44,117,.78},{-34,120,1},{-30,133,1.1},-.78,.7},
 {{-57,117,1},{-47,109,.8},{-38,116,.8},{-25,123,1},-.74,.6},
 // wrist
 {{5,20,3},{6,52,2.8},{4,56,2.6},{2,67,3.8},2.42},
 {{13,21,3},{13,54,2.6},{12,53,2.5},{14,67,3},1.78},
 {{-22,24,4},{-20,39,3},{-23,48,3},{-27,63,4},1.04}
};
vector<Stroke> back={
 {{4,61,5},{5,83,3.5},{5,114,3},{4,161,5},2.55},
 {{-5,68,5},{-10,91,3.1},{-15,117,3.1},{-19,154,4.8},2.75},
 {{-10,67,4},{-19,97,3.3},{-32,115,3.1},{-37,147,4},2.2},
 {{-17,63,4},{-24,87,3.2},{-42,111,2.8},{-47,132,4.5},1.82},
 {{11,62,5},{26,91,3.4},{40,101,3.8},{51,126,5},2.5},
 {{15,27,4},{12,51,3},{14,61,3.3},{21,87,4},1.48},
 {{-6,17,4},{-6,39,3.2},{-3,67,3.7},{-5,82,5},1.43},
 {{-24,24,4},{-18,37,3.4},{-15,60,3},{-16,81,4},1.1},
 {{-28,73,2},{-21,73,1.1},{5,75,1.2},{25,81,2},-.27,.6}
};
vector<V> normals(){
 vector<V> ns(pts.size());
 for(auto f:faces){
 V n=(pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[0]]);
 for(int i:f)ns[i]=ns[i]+n;}
 for(auto &n:ns)n=n.unit();
 return ns;
}
void carve(){
 auto ns=normals();
 for(int j=0;j<int(pts.size());j++){
 V &p=pts[j],n=ns[j];double x=p.x,y=p.y,z=p.z;
 if(z<15||z>178)continue;
 double h=0;
 if(y<0&&n.y<0){
 double psi=z+11*ga((z-72)/33)+1.5*ga((z-116)/28)+.26*sin(x*.38+z*.28)+.14*sin(.55*x-.28*z);
 for(auto &c:front)h+=.79*c.sample(x,psi);
 h*=ramp((-y-6)/11)*ramp((-n.y+.08)/.8)*ramp((y+52)/10);
 }
 if(n.y>0&&y>-21){
 for(auto &c:back)h+=c.sample(x,z);
 for(int i=0;i<4;i++){
 auto q=fingers[i].key[0].p;
 h+=4.1*ga((x-q.x)/8)*ga((z-q.z-5)/9);
 }
 h+=2.4*ga((x+27)/6)*ga((z-62)/9);
 h*=ramp((y+21)/18)*ramp(n.y/.76);
 }
 p=p+n*h;
 }}
// The bending plane determines which side of a joint is compressed.
void joints(){
 auto ns=normals();
 for(int j=0;j<int(pts.size());j++){
 V &p=pts[j],n=ns[j];
 if(p.z<102)continue;
 double h=0;
 for(int i=0;i<5;i++){
 auto &k=fingers[i].key;
 for(int m:{3,5}){
 if(i==4&&m==3)continue;
 V q=p-k[m].p;double r=k[m].r;
 if(q.sq()>sq(r*1.95))continue;
 V first=(k[m].p-k[m-1].p).unit(),second=(k[m+1].p-k[m].p).unit();
 V axis=(first+second).unit(),out=(first-second).unit(),side=axis.cross(out);
 
 double s=q.dot(axis),u=q.dot(side)/r,v=q.dot(out)/r;
 double fade=ramp((q.dot(n)/r-.22)/.55)*ramp((1.85-q.len()/r)/.5);
 double back=ramp((v+.19)/.8),inner=ramp((.06-v)/.88);
 double a=s+2.24*u*u+.67*sin(4*u+i)+.23*sin(7*u+1.3*i);
 double f=1.1*ga((a+1)/4.3)*(.62+.46*ga((abs(u)-.48)/.31));
 f-=.42*ga((a+2.5)/.69)+.49*ga((a-.3+.61*u)/.57)+.36*ga((a-3.1+.7*u)/.62);
 f-=.29*ga((a+5.2-u)/.8);
 double b=s-.97*u*u+.36*sin(4*u+i);
 double g=-1.17*ga(b/.9)-.54*ga((b+2.8+.7*u)/.8)-.23*ga((b+5.4-1.3*u)/.63)+.47*ga((b-2.6)/2.1);
 h+=fade*(back*f+inner*g+.39*ga((s+1)/3.6)*ga((abs(u)-1)/.21));
 }
 V q=p-k[1].p;
 if(q.sq()>490)continue;
 V axis=(k[2].p-k[0].p).unit();
 double s=q.dot(axis)+.12*q.x+.55*sin(q.x*.43);
 h+=ramp((-n.y+.08)/.7)*ramp((q.dot(n)-5)/5)*ramp((22-q.len())/4)*
 (-1.02*ga((s-11)/.96)-.68*ga((s-8+.17*q.x)/.86)+.36*ga((s-12)/2.8));
 }
 p=p+n*h;
 }}
#include <map>
bool nearNail(V p){
 for(auto &f:fingers){
 V q=p-f.key.back().p;if(q.sq()>395)continue;
 V a=(f.key.back().p-f.key[5].p).unit(),w=a.cross(f.nail).unit(),n=w.cross(a);
 double r=f.key.back().r,s=q.dot(a)/r,t=q.dot(w)/r,h=q.dot(n)/r;
 if(h<.46)continue;
 double u=(s+.019)/.837,v=t/(.643+.015*u);
 double d=(pow(pow(abs(u),2.7)+pow(abs(v),2.7),1/2.7)-1)*r*.68;
 if(abs(d)<1.46)return true;
 }
 return false;
}
void refine(){
 map<pair<int,int>,int> mids;
 vector<array<int,3>> next;
 for(auto f:faces){
 int m[3],count=0;
 for(int j=0;j<3;j++){
 int a=f[j],b=f[(j+1)%3];V q=(pts[a]+pts[b])*.5;
 if(!nearNail(q)){m[j]=-1;continue;}
 count++;auto &idx=mids[minmax(a,b)];
 if(!idx){idx=pts.size();pts.push_back(q);}
 m[j]=idx;
 }
 if(!count){next.push_back(f);continue;}
 if(count==3){
 for(int j=0;j<3;j++)next.push_back({f[j],m[j],m[(j+2)%3]});
 next.push_back({m[0],m[1],m[2]});continue;}
 int j=0;while(m[j]<0||m[(j+2)%3]>=0)j++;
 int a=f[j],b=f[(j+1)%3],c=f[(j+2)%3],d=m[j],e=m[(j+1)%3];
 next.push_back({a,d,c});
 if(count==1)next.push_back({d,b,c});
 else {next.push_back({d,b,e});next.push_back({d,e,c});}
 }
 faces.swap(next);
}
// When an isosurface visits one cube twice, give each fan its own
// vertex so that the two sheets can be smoothed independently.
void splitFans(){
 vector<vector<int>> incident(pts.size());
 for(int i=0;i<int(faces.size());i++)for(int a:faces[i])incident[a].push_back(i);
 for(int a=0;a<int(incident.size());a++){
 auto &list=incident[a];int start=0;
 while(start<int(list.size())){
 int end=start+1;
 for(int j=start;j<end;j++){
 int b=0;auto f=faces[list[j]];
 for(int t=0;t<3;t++)if(f[t]==a)b=f[(t+1)%3];
 for(int m=end;m<int(list.size());m++){
 auto g=faces[list[m]];
 if(g[0]==b||g[1]==b||g[2]==b){swap(list[m],list[end++]);break;}
 }}
 if(start){
 int idx=pts.size();pts.push_back(pts[a]);
 for(int j=start;j<end;j++)for(int &t:faces[list[j]])if(t==a)t=idx;
 }
 start=end;
 }
 }}
// Blend adjustments over neighbouring sections to preserve the
// continuity of the web, the pads and the wrist.
void shape(){
 for(auto &p:pts){
 double x=p.x,y=p.y,z=p.z;
 double web=ga((x-36)/12)*ga((z-138)/18)*ga((y+18)/25);
 p.z-=8.5*web;
 p.x-=3.6*ga((x-20)/11)*ga((z-148)/14)*ga((y+9)/22);
 double low=ramp((y+36)/14);
 p.x+=low*(2.3*ga((x+41)/11)*ga((z-152)/19)-1.6*ga((x+20)/8)*ga((z-160)/18));
 p.x+=1.2*ga((x-12)/11)*ga((z-185)/13);
 p.x-=1.9*ga((x+27)/11)*ga((z-196)/12);
 p.z+=3.3*ga((x+23)/14)*ga((y+28)/13)*ga((z-193)/18);
 p.x+=1.1*ga((x+50)/10)*ga((z-147)/16);
 p.z+=1.5*ga((x+40)/12)*ga((z-177)/14);
 p.x+=1.3*ga((x+56)/12)*ga((z-113)/12);
 p.x-=2.2*ga((x-49)/13)*ga((z-86)/16);
 p.x+=.57*ga(z/25);
 // Round the radial web and taper the palm below the thumb.
 p.z+=9.3*ga((x-20)/10)*ga((z-135)/18)*ga((y+15)/23);
 p.x+=3.3*ga((x-20)/11)*ga((z-139)/12)*ga((y+14)/25);
 p.x-=2.9*ga((x-49)/16)*ga((z-97)/15);
 p.x+=2.0*ga((x-60)/23)*ga((z-148)/26);
 p.x-=2.9*ga((x-14)/13)*ga((z-173)/10)*ga((y+10)/20);
 p.x-=1.7*ga((x-1)/12)*ga((z-188)/11)*ga((y+18)/20);
 p.x+=1.7*ga((x-49)/10)*ga((z-220)/14);
 p.z+=2.7*ga((x+22)/12)*ga((z-208)/12)*ga((y+31)/13);
 p.x-=2.6*ga((x+27)/9)*ga((z-156)/14)*ga((y+10)/13);
 p.x+=2.1*ga((x+35)/12)*ga((z-156)/17)*ga((y+28)/12);
 p.x+=1.6*ga((x-16)/15)*ga((z-185)/12)*ga((y+65)/15);
 p.x+=1.4*ga((x+4)/14)*ga((z-157)/11)*ga((y+63)/14);
 p.x+=1.4*ga((x+23)/12)*ga((z-134)/11)*ga((y+55)/12);
 p.x+=1.0*ga((x+42)/12)*ga((z-91)/17);
 p.x-=.85*ga((x+29)/10)*ga((z-57)/10);
 }
}
int main(){
 mesh();
 splitFans();
 smooth(9);
 carve();
 joints();
 smooth(2);
 refine();
 for(auto &p:pts)nails(p);
 smooth(2);
 shape();
 double high=0;
 for(auto p:pts)high=max(high,p.z);
 for(auto p:pts)printf("v %.5f %.5f %.5f\n",p.x,p.y,max(0.,p.z)*230/high);
 for(auto f:faces)printf("f %d %d %d\n",f[0]+1,f[1]+1,f[2]+1);
}
