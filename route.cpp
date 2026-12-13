#include <cmath>
#include <numbers>
#include <algorithm>
#ifdef NATIVE_GEO
#include <GeographicLib/Geodesic.hpp>
#endif
using namespace std;
constexpr double rad=numbers::pi/180, R=6371008.8;
struct P { double lat,lon; bool operator==(const P&) const = default; };
struct Leg {double m,a,b;};
using Solver=void(*)(int,double,double,double,double,double*);
#define API extern "C" __declspec(dllexport)
static thread_local Solver solve;
API int nativeGeo(){
#ifdef NATIVE_GEO
 return 1;
#else
 return 0;
#endif
}
API void init(Solver s){solve=s;}
Leg inv(P x,P y){
#ifdef NATIVE_GEO
 Leg v;
 GeographicLib::Geodesic::WGS84().Inverse(x.lat,x.lon,y.lat,y.lon,v.m,v.a,v.b);
 return v;
#else
 double r[3];solve(0,x.lat,x.lon,y.lat,y.lon,r);return {r[0],r[1],r[2]};
#endif
}
P at(P x, double a,double d){
#ifdef NATIVE_GEO
 P y;GeographicLib::Geodesic::WGS84().Direct(x.lat,x.lon,a,d,y.lat,y.lon);return y;
#else
 double r[3];solve(1,x.lat,x.lon,a,d,r);return {r[0],r[1]};
#endif
}
double psi(double p){return asinh(tan(p));}
API double merc(double lat){return .5-psi(clamp(lat,-85.0511287798066,85.0511287798066)*rad)/(2*numbers::pi);}
API double path(P x,P y,int kind,int n,P* out){
 auto [d,a,b]=inv(x,y);
 double p=x.lat*rad,q=y.lat*rad,l=remainder(y.lon-x.lon,360.)*rad;
 double u=cos(q)*sin(l),v=cos(p)*sin(q)-sin(p)*cos(q)*cos(l);
 double angle=atan2(hypot(u,v),sin(p)*sin(q)+cos(p)*cos(q)*cos(l));
 double az=atan2(u,v),dp=psi(q)-psi(p);
 if(kind==1)d=angle*R;
 if(kind==2)d=R*hypot(q-p,l*(abs(dp)>1e-12?(q-p)/dp:cos(p)));
 out[0]=x;out[n]=y;
 for(int i=1;i<n;i++){
  double t=double(i)/n;
  if(!kind)out[i]=at(x,a,t*d);
  if(kind==1){
   double s=sin(angle*t),c=cos(angle*t);
   double z=sin(p)*c+cos(p)*s*cos(az);
   out[i]={asin(clamp(z,-1.,1.))/rad,x.lon+atan2(s*sin(az),cos(p)*c-sin(p)*s*cos(az))/rad};
  }
  if(kind==2)out[i]={atan(sinh(psi(p)+t*dp))/rad,x.lon+t*l/rad};
 }
 return d;
}
// time in minutes, wind direction FROM true north
API void analyze(P* p,int count,double tas,double gs,double wind,double from,double altitude,double* out){
 auto base=inv(p[0],p[count-1]);
 for(int i=0;i<count;i++,out+=6){
  fill_n(out,6,0.);
  if(i){
   auto x=p[i-1],y=p[i];auto g=inv(x,y);
   out[0]=g.m;out[1]=g.a;out[2]=g.b;
   int steps=gs||!wind?1:int(ceil(g.m/150000))+1;
   for(int j=0;j<steps && g.m>0;j++){
    double speed=gs?gs:tas;
    if(!gs && wind){
     P m=at(x,g.a,g.m*(j+.5)/steps);
     double h=(from-inv(m,y).a)*rad;
     double sq=tas*tas-pow(wind*sin(h),2);
     speed=sq<0?-1:sqrt(sq)-wind*cos(h);
    }
    if(speed<=0){out[3]=-1;break;}
    out[3]+=60*g.m*(1+altitude*.3048/R)/(1852*steps*speed);
   }
  }
  if(i && i+1<count){
   out[4]=max(0.,out[0]+inv(p[i],p[i+1]).m-inv(p[i-1],p[i+1]).m);
   // Only endpoints and this fix affect the cross-track measurement.
   struct Entry{ P start,finish,fix; double distance; bool valid; };
   static thread_local Entry cache[1024]{};
   auto& e=cache[i%1024];
   if(e.valid && e.start==p[0] && e.finish==p[count-1] && e.fix==p[i]){
    out[5]=e.distance;
    continue;
   }
   auto dist=[&](double m){return inv(p[i],at(p[0],base.a,m)).m;};
   double lo=0,hi=base.m;
   constexpr double ratio=0.61803398874989485;
   double a=hi-ratio*hi,b=ratio*hi,da=dist(a),db=dist(b);
   for(int k=0;k<43 && hi-lo>0.001;k++){
    if(da<db){hi=b;b=a;db=da;a=hi-ratio*(hi-lo);da=dist(a);}
    else{lo=a;a=b;da=db;b=lo+ratio*(hi-lo);db=dist(b);}
   }
   out[5]=min({dist(0),dist(base.m),dist((lo+hi)/2)});
   e={p[0],p[count-1],p[i],out[5],true};
  }
 }
}

API void satelliteCPU(const unsigned* source,unsigned* image,int w,int h,int globe,double a,double b,double scale){
 const double pi=numbers::pi;
 const double st=sin(b),ct=cos(b);
 for(int y=0;y<h;++y){
  double v=(h*.5-y-.5)/scale;
  double row=atan(sinh((.5-b+v)*2*pi));
  for(int x=0;x<w;++x){
   double u=(x+.5-w*.5)/scale;
   double lon=a+u,lat=row;
   unsigned& pixel=image[y*w+x];
   pixel=0xff281608;
   if(globe){
    double square=1-u*u-v*v;
    if(square<0)continue;
    double f=sqrt(square);
    lon=.5+(a+atan2(u,f*ct-v*st))/(2*pi);
    lat=asin(clamp(v*ct+f*st,-1.,1.));
   }else if(b-v<0||b-v>1)continue;
   int col=clamp(int((lon-floor(lon))*5400),0,5399);
   int line=clamp(int((.5-lat/pi)*2700),0,2699);
   pixel=source[line*5400+col];
  }
 }
}
#include <vector>
#include <array>
namespace outline {
struct Edge {double x,y,u,v;};
static vector<Edge> edges;
static constexpr int N=512;
static array<vector<int>,N> bands;
int band(double y){return clamp(int(y*N),0,N-1);}
API void indexBorders(const Edge* data,int n){
 edges.assign(data,data+n);
 for(auto& b:bands)b.clear();
 for(int i=0;i<n;++i){
  auto [x,y,u,v]=edges[i];
  for(int j=band(min(y,v));j<=band(max(y,v));++j)bands[j].push_back(i);
 }
}
struct Stroke {double x,y,u,v;};
API void renderBorders(unsigned* dst,int w,int h,double ax,double ay,double scale,double dpi,int light){
 const unsigned land=light?0xffcce7f3u:0xff153752u;
 const unsigned ink=light?0xff2677a1u:0xff65bfdbu;
 const double top=h*.5-ay*scale,left=w*.5-ax*scale;
 const double radius=.575*dpi+.5;
 const int first=band((-top-radius)/scale),last=band((h-top+radius)/scale);
 static thread_local vector<vector<int>> rows;
 static thread_local vector<Stroke> lines;
 static thread_local vector<unsigned char> mask;
 rows.resize(h);mask.assign(w*h,0);lines.clear();
 for(int k=int(floor((-left-radius)/scale));k<=int(floor((w-left+radius)/scale));++k){
  double origin=left+k*scale;
  for(auto& row:rows)row.clear();
  for(int j=first;j<=last;++j)for(int id:bands[j]){
   auto [x,y,u,v]=edges[id];
   if(j>first && band(min(y,v))<j)continue;
   y=y*scale+top-.5;v=v*scale+top-.5;
   if(max(y,v)<-radius||min(y,v)>h+radius)continue;
   x=x*scale+origin-.5;u=u*scale+origin-.5;
   if(min(x,u)<=w+radius&&max(x,u)>=-radius)lines.push_back({x,y,u,v});
   // Half-open crossings preserve even/odd fill, including holes and shared borders.
   int a=max(0,int(ceil(min(y,v)))),b=min(h,int(ceil(max(y,v))));
   if(a>=b)continue;
   double slope=(u-x)/(v-y);
   for(int r=a;r<b;++r)rows[r].push_back(clamp(int(ceil(x+(r-y)*slope)),0,w));
  }
  for(int r=0;r<h;++r){
   auto& row=rows[r];sort(row.begin(),row.end());
   for(size_t i=1;i<row.size();i+=2)fill(dst+r*w+row[i-1],dst+r*w+row[i],land);
  }
 }
 // Evaluate distance only along the dominant axis, even for long polar edges.
 for(auto [x,y,u,v]:lines){
  bool flip=abs(v-y)>abs(u-x);
  if(flip){swap(x,y);swap(u,v);}
  if(u<x){swap(x,u);swap(y,v);}
  double dx=u-x,dy=v-y,len2=dx*dx+dy*dy;
  double slope=dx?dy/dx:0;
  int end=min((flip?h:w)-1,int(u+radius));
  for(int i=max(0,int(ceil(x-radius)));i<=end;++i){
   double centre=y+clamp(i-x,0.,dx)*slope;
   int hi=min((flip?w:h)-1,int(centre+radius*1.42));
   for(int j=max(0,int(ceil(centre-radius*1.42)));j<=hi;++j){
    double t=len2?clamp(((i-x)*dx+(j-y)*dy)/len2,0.,1.):0.;
    double a=i-x-t*dx,b=j-y-t*dy,s=a*a+b*b;
    if(s>=radius*radius)continue;
    auto& m=mask[flip?i*w+j:j*w+i];
    m=max(m,(unsigned char)min(255.,(radius-sqrt(s))*255+.5));
   }
  }
 }
 for(int i=0;i<w*h;++i)if(unsigned a=mask[i]){
  unsigned b=256-a,p=dst[i];
  dst[i]=(((ink&0xff00ff)*a+(p&0xff00ff)*b)>>8&0xff00ff)
        |(((ink&0x00ff00)*a+(p&0x00ff00)*b)>>8&0xff00)
        |((p?255:a)<<24);
 }
}
}
