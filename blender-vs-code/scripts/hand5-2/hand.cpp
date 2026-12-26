#include <algorithm>
#include <cmath>
#include <vector>
#include <array>
#include <cstdio>
using namespace std;
struct V{
 double x=0,y=0,z=0;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(double a)const{return{x*a,y*a,z*a};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double len()const{return sqrt(dot(*this));}
 V unit()const{return *this*(1/len());}
};
double sq(double x){return x*x;}
double g(double x){return exp(-x*x);}
double sm(double a,double b,double k){return min(a,b)-.25/k*sq(max(0.,k-abs(a-b)));}
struct Ball{V p;double r;};
vector<vector<Ball>> paths={
{{{ -8,6,146},12},{{-8,-2,166},11.7},{{1,-21,193},12.8},{{14,-50,204.5},10.7},{{35,-67,208},9}},
{{{-26,5,145},12},{{-30.4,-2,167},11.6},{{-30,-21,193},12.6},{{-14,-54,195},11},{{2,-69,184},9.45}},
{{{-41,2,137},11},{{-43,-10,150},10.6},{{-44.6,-31,170},11.2},{{-30,-55,169},10},{{-14,-67,154},8.7}},
{{{-50,-4,119},9.7},{{-52,-15,131},9.3},{{-50,-35,142},9.5},{{-44,-53,140},8.6},{{-30,-62,129},7.4}},
{{{15,-11,90},16},{{32,-19,107},15},{{44,-29,121},13.45},{{52,-43,146},13.45},{{43,-56,159},11.3}}
};
struct Seg{
 V a,t;double l,r,s;
 Seg(Ball A,Ball B){a=A.p;t=(B.p-a).unit();l=(B.p-a).len();r=A.r;s=(B.r-r)/l;}
 double dist(V p)const{
 V v=p-a;double u=v.dot(t),d=max(0.,v.dot(v)-u*u);
 double w=clamp(u+s*sqrt(d/(1-s*s)),0.,l);
 return sqrt(d+sq(w-u))-r-s*w;}
};
vector<Seg> seg[5];
void prepare(){
 for(int i=0;i<5;i++){
 auto b=paths[i];
 // Extra sections between joints for shaft and volar pad
 vector<Ball> mid{b[0],b[1]};
 for(int j=1;j<=3;j++){
 auto A=b[j],B=b[j+1];
 double u=j==1?.65:j==2?.48:.42;
 double dr=j==1?-.74:j==2?-.74:-.35;
 mid.push_back({A.p*(1-u)+B.p*u,A.r*(1-u)+B.r*u+dr});
 mid.push_back(B);
 }
 b=mid;
 for(int k=0;k<2;k++){
 vector<Ball> more{b[0]};
 for(int j=1;j<b.size();j++)for(double t:{.17,.83})more.push_back({b[j-1].p*(1-t)+b[j].p*t,b[j-1].r*(1-t)+b[j].r*t});
 more.push_back(b.back());b=more;}
 for(int j=1;j<b.size();j++)seg[i].emplace_back(b[j-1],b[j]);
 }}
struct Slice{double z,x,y,w,h;};
Slice rows[]={{-10,0,0,35,31},{0,0,0,34.5,30},{32,-1,0,31,27},{57,-3,0,30.6,25},{68,-3,0,31.4,26},{80,-4,-1,35,25.9},{95,-7,-2,41,24.8},{110,-12,-2,41,22},{126,-20,0,39,20.6},{138,-21,1,36,18.6},{148,-19,1,31,16},{157,-15,-1,23,11},{163,-11,-2,14,7},{167,-6,-3,1,.5},{174,-6,-3,0,0}};
Slice getSlice(double z){
 int i=1;while(rows[i+1].z<z)i++;
 auto f=[&](double Slice::*m){auto a=rows[i-1],b=rows[i],c=rows[i+1],d=rows[i+2];double h=c.z-b.z,t=(z-b.z)/h;
 return b.*m+(c.*m-b.*m)*t*t*(3-2*t)+t*(1-t)*h*((1-t)*(c.*m-a.*m)/(c.z-a.z)-t*(d.*m-b.*m)/(d.z-b.z));};
 return{z,f(&Slice::x),f(&Slice::y),f(&Slice::w),f(&Slice::h)};
}
double palm(V p,Slice a){
 double x=p.x,z=p.z,y=p.y;
 double u=(x-a.x)/a.w;
 double offset=g((z-125)/33)*(-6*sq(u)+3*u);
 double v=(y-a.y-offset)/a.h;
 double n=2.25+.45*g((z-125)/38);
 double d=(pow(pow(abs(u),n)+pow(abs(v),n),1/n)-1)*a.h;
 if(y<0)d+=clamp(-v,0.,1.)*(7*g((x+12)/18)*g((z-112)/19)-6*g((x+32)/16)*g((z-96)/24)-5*g((x+16)/24)*g((z-77)/10));
 return d;
}
double ell(V p,V c,V r,double angle){
 V q=p-c;double a=cos(angle),b=sin(angle);
 return (sqrt(sq((q.x*a-q.z*b)/r.x)+sq(q.y/r.y)+sq((q.z*a+q.x*b)/r.z))-1)*min({r.x,r.y,r.z});
}
double field(V p,Slice a){
 double d=p.z>167?30:palm(p,a);
 if(p.z<60)return max(d,-p.z);
 d=sm(d,ell(p,{19,-19,101},{22,17,35},.44),7);
 d=sm(d,ell(p,{14,-11,126},{27,11,13},-.58),11);
 for(int i=4;i>=0;i--){
 if(p.z<paths[i][0].p.z-27||p.z>paths[i][2].p.z+65)continue;
 if(p.x<paths[i][2].p.x-38||p.x>max(paths[i][0].p.x,paths[i][4].p.x)+32)continue; double f=100;
 for(auto &s:seg[i])f=min(f,s.dist(p));
 d=sm(d,f,i==4?13:clamp((paths[i][0].p.z+26-p.z)*.5,1.25,9.));
 }
 return d;
}
vector<V> P,N; vector<array<int,4>> F;
void mesh(){
 const double h=.64;
 const int X=230,Y=200,Z=365,L=X*Y;
 vector<float>D(L*Z,30);vector<int>I(L*Z);
 int e[]={1,X,L};
 for(int k=0;k<Z;k++){
 double z=(k-1.5)*h;auto a=getSlice(clamp(z,0.,167.));
 for(int j=0;j<Y;j++)for(int i=0;i<X;i++){
 int m=i+j*X+k*L; V p{(i-110)*h,(j-135)*h,z};
 if(z<60&&p.y<-30||z>170&&p.y>12)continue;
 D[m]=field(p,a);
 }}
 // Resolve diagonally opposed signs on lattice faces before contouring.
 for(int pass=0;pass<7;pass++){
 auto R=D;
 for(int m=L+1;m<L*(Z-1);m++)if(abs(D[m])<3&&m>L*100){
 R[m]=.28*D[m]+.12*(D[m+1]+D[m-1]+D[m-X]+D[m+X]+D[m-L]+D[m+L]);}
 D.swap(R);
 }
 for(int pass=0;pass<6;pass++){
 int count=0;
 for(int m=L+X+1;m<L*Z;m++)if(abs(D[m])<2)
 for(int l=0;l<3;l++){
 int a=m-e[l],b=m-e[(l+1)%3],c=a+b-m;
 if((D[m]<0)==(D[c]<0)&&(D[a]<0)==(D[b]<0)&&(D[m]<0)!=(D[a]<0)){
 int q=D[m]>0?(D[m]<D[c]?m:c):(D[a]<D[b]?a:b);
 D[q]=-.08;count++;
 }}
 if(!count)break;
 }
 for(int k=1;k<Z;k++)for(int j=1;j<Y;j++)for(int i=1;i<X;i++){
 int m=i+j*X+k*L;
 int b[]={0,1,X,X+1,L,L+1,L+X,L+X+1};
 bool diff=false;for(int v:b)if((D[m]<0)!=(D[m-v]<0)){diff=true;break;}
 if(!diff)continue;
 V p{};int n=0;
 for(int t=0;t<8;t++)for(int l=0;l<3;l++)if(!(t>>l&1)){
 double a=D[m-b[t]],c=D[m-b[t]-e[l]];
 if((a<0)==(c<0))continue;
 V q{double(t&1),double(t>>1&1),double(t>>2&1)};
 (l==0?q.x:l==1?q.y:q.z)+=a/(a-c);p=p+q;n++;}
 I[m]=P.size();P.push_back((V{double(i-110),double(j-135),k-1.5}-p*(1./n))*h);
 for(int l=0;l<3;l++)if((D[m-1-X-L+e[l]]<0)!=(D[m-1-X-L]<0)){
 int a=e[(l+1)%3],c=e[(l+2)%3];if(D[m-1-X-L+e[l]]<0)swap(a,c);
 F.push_back({I[m],I[m-a],I[m-a-c],I[m-c]});}
 }
}
void relax(int steps){
 vector<int>C(P.size());for(auto f:F)for(int i:f)C[i]+=2;
 for(int t=0;t<steps;t++){
 vector<V>A(P.size());
 for(auto f:F)for(int l=0;l<4;l++){int i=f[l];A[i]=A[i]+P[f[(l+1)%4]]+P[f[(l+3)%4]];}
 for(int i=0;i<P.size();i++)if(P[i].z>.001)P[i]=P[i]*.35+A[i]*(.65/C[i]);}
 N.assign(P.size(),{});
 for(auto f:F){V n=(P[f[2]]-P[f[0]]).cross(P[f[3]]-P[f[1]]);for(int i:f)N[i]=N[i]+n;}
 for(auto &n:N)n=n.unit();
}
double sat(double a){return clamp(a,0.,1.);}
double stroke(double x,double z,V a,V b,V c,double w){
 V p{x,0,z}; double t=sat((p-a).dot(c-a)/sq((c-a).len()));
 for(int i=0;i<3;i++){
 V q=a*sq(1-t)+b*(2*t*(1-t))+c*sq(t),v=(b-a)*(2-2*t)+(c-b)*(2*t);
 t=sat(t+(p-q).dot(v)/v.dot(v));}
 V q=a*sq(1-t)+b*(2*t*(1-t))+c*sq(t);
 return g((q-p).len()/w)*pow(4*t*(1-t),1.3);
}
double anatomy(V p,V n){
 double x=p.x,z=p.z,y=p.y,h=0;
 auto line=[&](double x1,double z1,double x2,double z2,double x3,double z3,double w,double height){
 h+=height*stroke(x,z,{x1,0,z1},{x2,0,z2},{x3,0,z3},w);};
 if(n.y<0&&z<165&&y>-48){
 // Thenar fan, heel and intersecting palmar folds
 line(-40,106,-25,117,-8,148,.68,-.57);
 line(-37,87,-18,125,10,143,.57,-.63);
 line(-6,107,-11,131,-4,152,.65,-.55);
 line(-30,77,-18,85,-22,106,.76,-.52);
 line(-33,71,-11,81,-5,102,.65,-.55);
 line(-33,68,-22,69,-10,80,.95,-.35);
 line(-26,60,-7,61,17,73,.5,-.27);
 line(-25,52,-4,49,8,54,.53,-.47);
 line(-20,54,0,47,9,44,.61,-.53);
 line(-25,63,-12,61,18,79,.55,-.18);
 line(-2,84,-16,112,7,129,.64,-.52);
 line(-20,117,-7,104,0,89,.69,-.48);
 line(-21,106,-9,97,-4,80,.51,-.45);
 line(-9,101,1,87,-1,77,.48,-.4);
 line(-54,112,-34,119,-26,124,.65,-.53);
 line(-52,118,-38,122,-35,131,.6,-.63);
 line(-52,128,-48,127,-34,135,.61,-.48);
 line(-34,138,-28,134,-13,139,.65,-.62);
 line(-16,149,-6,144,6,147,.75,-.83);
 line(-19,111,-1,127,9,142,.6,-.62);
 line(-7,119,6,134,25,128,.8,-.73);
 line(-5,118,9,129,21,126,.55,-.52);
 line(2,112,14,124,26,123,.58,-.53);
 line(19,133,30,124,36,113,.57,-.51);
 for(int j=0;j<7;j++){
 double a=4+j*3.86+sin(j),b=95+j*3.8+1.2*cos(j);
 line(a-5,b+5*sin(j),a+8,b-11,a+17,b-17+3*cos(j),.58+.1*sin(j),-.26-.14*cos(j));
 }
 h+=2.1*g((x+23)/12)*g((z-83)/12)+1.5*g((x+15)/14)*g((z-70)/6);
 h+=1.5*g((x-17)/14)*g((z-93)/14)-.85*g((x-4)/9)*g((z-71)/5);
 line(14,73,-15,108,7,144,2.45,-1.8);
 line(14,73,-15,108,7,144,.74,-.8);
 line(-42,88,-19,124,12,148,1.18,-1.08);
 line(-55,105,-25,119,-10,151,1.68,-1.16);
 line(-55,105,-25,119,-10,151,.55,-.48);
 line(-12,72,-19,94,-13,123,.8,-.5);
 line(-54,115,-40,121,-38,130,.8,-.68);
 line(-52,122,-38,125,-33,138,.7,-.5);
 line(-36,69,-15,54,33,78,1.1,-.7);
 line(-30,63,-14,52,22,67,.75,-.55);
 line(-30,58,-10,48,14,54,.7,-.46);
 line(3,16,6,44,4,69,2.5,1.42);
 line(11,12,15,46,18,76,2.75,1.26);
 line(-17,29,-11,53,-2,59,2,.64);
 line(25,135,31,115,52,109,.85,-.75);
 line(24,129,32,112,47,104,.71,-.51);
 line(-2,96,9,74,27,76,1,-.85);
 for(int i=0;i<4;i++){
 auto q=paths[i][0].p;double a=q.x,b=q.z+7;
 line(a-11,b+1,a,b-3,a+11,b+1,.9,-1.25);
 line(a-10,b+3,a,b,a+9,b+4,.6,-.62);
 h+=2*g((x-a)/9)*g((z-b+6)/5);}
 return h*sat(-n.y*1.65)*sat((y+48)/9)*sat((165-z)/8);
 }
 if(y>-5&&z<173){
 for(int i=0;i<4;i++){
 auto q=paths[i][0].p;double a=q.x,b=q.z+4;
 h+=3.55*g((x-a)/8)*g((z-b)/7)+1.1*g((x-a)/5)*g((z-b+8)/11);
 line(-2-i*5,58,a*.65+3,116,a,b,2.4,1.08);
 line(-2-i*5,58,a*.65+3,116,a,b,5.4,.68);
 for(int j=0;j<3;j++)line(a-7,b+j*1.7,a,b-3+j*1.6,a+7,b+1+j*1.5,.5,-.34);
 }
 line(-2,57,25,95,52,121,3.7,2.95);
 line(-32,82,-18,101,-22,123,1.8,.65);
 line(-22,112,-28,118,-38,127,1.62,.47);
 line(-8,71,-18,98,-18,131,1.6,.8);
 line(-17,69,-10,64,11,73,.7,-.28);
 line(-25,74,-13,69,13,78,.7,-.22);
 line(-25,67,-21,92,-50,130,2,1.2);
 line(-4,22,-1,48,-5,76,2,1.2);
 line(7,29,7,53,10,73,2,.9);
 h+=2.5*g((x+29)/6)*g((z-66)/7);
 return h*sat(n.y*1.6)*sat((y+5)/12);
 }
 return 0;
}
double digit(V p,V n,int i){
 auto &b=paths[i];double h=0;
 V tip=b[4].p,t=(tip-b[3].p).unit();
 V normals[]={{-.51,-.68,.76},{-.17,-.84,.66},{-.11,-.79,.68},{-.1,-.8,.64},{.61,-.73,.08}};
 V d=(normals[i]-t*t.dot(normals[i])).unit(),s=t.cross(d);
 V q=p-tip; double r=b[4].r,u=q.dot(t),v=q.dot(s),w=q.dot(d);
 if(w>1&&w<r+3&&u>-19&&abs(v)<r){
 double width=r*(i==4?.63:.666);
 double a=(u+.076*r)/(1.008*r),c=v/width;
 double edge=(pow(pow(abs(a),3.32)+pow(abs(c),3.32),1/3.32)-1)*width;
 double nail=r*1.004-.044*sq(v)-.029*sq(max(0.,u+3));
 h+=clamp(nail-w,-.85,.85)*sat(.57-edge/1.3)-.57*g(edge/.425)+.14*g((edge-1)/.7);
 h*=sat((w-1)/3)*sat((r+3-w)/2);
 }
 // Volar fat pads and flattening at the nail
 if(q.len()<2*r){
 double mask=sat((2*r-q.len())/(.62*r));
 h+=mask*(.71*g((u+3)/7)*sat(-w/r)-.72*sat(w/r)*g((u-1)/10));
 }
 if(i!=4){
 auto a=b[2].p,c=b[3].p;V axis=(c-a).unit(),mid=(a+c)*.5;
 V v=p-mid;
 h+=1.03*g(v.dot(axis)/8)*sat(-n.z)*sat((17-v.len())/4);
 }
 for(int j=2;j<=3;j++){
 V joint=b[j].p,axis=(b[j+1].p-b[j-1].p).unit();
 V out=((joint-b[j-1].p).unit()-(b[j+1].p-joint).unit()).unit();
 V a=p-joint; double l=a.dot(axis),R=b[j].r;
 if(a.len()>R+9)continue;
 double fade=sat((R+9-a.len())/5); double f=n.dot(out)*fade,k=l+.018*sq(a.dot(axis.cross(out)));
 h+=fade*(i==4&&j==2?.52:1)*sat(f+.35)*(1.38*g(l/5)+.34*g(l/2));
 for(int m=-2;m<=2;m++)h-=fade*(i==4&&j==2?.36:1)*sat(f+.22)*(.52-.085*abs(m))*g((k-m*1.65-.38*sin(.68*a.dot(axis.cross(out))+m*1.7))/.52);
 h-=fade*sat(-f+.15)*(.98*g(l/1.1)+.55*g((l+2.4)/.66)+.45*g((l-2.2)/.63));
 }
 return h;
}
void detail(){
 for(int k=0;k<P.size();k++){
 V p=P[k],n=N[k];double h=anatomy(p,n);
 for(int i=0;i<5;i++)if(p.z>paths[i][2].p.z-24&&p.y<0)h+=digit(p,n,i)*sat(-p.y/6);
 // Subtle changes of section around web and finger pads
 p.z-=11.1*g((p.x-30)/10)*g((p.z-135)/15)*g((p.y+17)/23);
 p.x+=8.8*g((p.x-12)/13)*g((p.z-138)/12);
 p.x-=1.5*g((p.x-32)/8)*g((p.z-84)/10);
 p.x+=1.22*g((p.x+53)/8)*g((p.z-113)/9);
 // Final silhouette corrections, kept local to each phalanx.
 p.z-=2.7*g((p.x+14)/11)*g((p.z-196)/13)*g((p.y+54)/17);
 p.z+=1.45*g((p.x-32)/12)*g((p.z-200)/8)*g((p.y+65)/15);
 p.x-=2.3*g((p.x-52)/9)*g((p.z-158)/8)*g((p.y+54)/16);
 p.x-=1.45*g((p.x+1)/11)*g((p.z-177)/13)*g((p.y+9)/17);
 p.x+=1.75*g((p.x-11)/10)*g((p.z-142)/8);
 p.z-=1.7*g((p.x-28)/7)*g((p.z-133)/9);
 p.x-=1.3*g((p.x+59)/9)*g((p.z-128)/6);
 p.x+=1.05*g((p.x+51)/10)*g((p.z-108)/9);
 p.x+=.95*g((p.x-41)/9)*g((p.z-104)/10);
 p.x-=.8*g((p.x-32)/9)*g((p.z-90)/8);
 P[k]=p+n*h;
 }
 relax(1);
}
int main(){
 prepare();mesh();relax(6);detail();
 double top=0;for(auto p:P)top=max(top,p.z);
 for(auto p:P){p=p*(230/top);if(p.z<.00001)p.z=0;printf("v %.6f %.6f %.6f\n",p.x,p.y,p.z);}
 for(auto f:F)printf("f %d %d %d %d\n",1+f[0],1+f[1],1+f[2],1+f[3]);
}
