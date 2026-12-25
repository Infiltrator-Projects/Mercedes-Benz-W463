#include<bits/stdc++.h>
using namespace std;
struct V{float x,y,z,n,m,k,r,g,b;};
int main(int argc,char**argv){
 int I=atoi(argv[1]),W=atoi(argv[2]),H=atoi(argv[3]);float L=atof(argv[4]);
 vector<float> z(W*H,1e6);vector<unsigned char> out(W*H*3);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int p=y*W+x;float u=float(x)/W,v=float(y)/H;out[p*3]=175-33*v;out[p*3+1]=194-32*v;out[p*3+2]=188-25*v;}
 V v[3];
 while(cin.read((char*)v,sizeof(v))){
  for(auto&t:v){
   float x=t.x,y=t.y,s=t.z,u=0,h=0,d=0;
   if(I<2){
    float sign=I?-1:1;d=I?4.30+L-s:s-1.24;
    h=(y-1.215+.055*d)/.64;u=.5+sign*(x+.128*d)/(1.72-.09*h);
   }else{
    float sign=I==2?1:-1;d=.845-sign*x;
    h=(y-1.215+.053*d)/.64;
    u=(s-.187*d-(1.41+.16*h))/(2.65+L-.22*h);
    if(I==3)u=1-u;
   }
   t.x=W*u;t.y=H*(1-h);t.z=d;
  }
  auto a=v[0],b=v[1],c=v[2];float i=b.x-a.x,j=b.y-a.y,k=c.x-a.x,m=c.y-a.y,det=i*m-j*k;if(abs(det)<1e-6)continue;
  for(int y=max(0,int(min({a.y,b.y,c.y})));y<=min(H-1,int(max({a.y,b.y,c.y})));y++)for(int x=max(0,int(min({a.x,b.x,c.x})));x<=min(W-1,int(max({a.x,b.x,c.x})));x++){
   float p=((x+.5f-a.x)*m-(y+.5f-a.y)*k)/det,q=(i*(y+.5f-a.y)-j*(x+.5f-a.x))/det,r=1-p-q;
   if(min({p,q,r})<0)continue;
   int pos=y*W+x;float depth=r*a.z+p*b.z+q*c.z;if(depth<.154||z[pos]<=depth)continue;z[pos]=depth;
   float nx=r*a.n+p*b.n+q*c.n,ny=r*a.m+p*b.m+q*c.m,nz=r*a.k+p*b.k+q*c.k;
   float shade=.51+.075*ny+.32*max(0.f,.51f*nx+.79f*ny-.34f*nz)+.054*abs(nx)+.065*abs(nz);
   shade*=1.0f-.092*depth;
   for(int l=0;l<3;l++)out[pos*3+l]=clamp(float(shade*(&a.r)[l]),0.f,255.f);
  }
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int pos=y*W+x;float u=float(x)/W,v=float(y)/H;
  float bands=.06f*exp(-powf((v-.31+.14*u)/.24f,2))+.045f*exp(-powf((u-.095+.19*v)/.095f,2));
  float edge=clamp(min({u*60,(1-u)*60,v*19,(1-v)*20}),0.f,1.f);
  for(int k=0;k<3;k++){
   int t=pos*3+k;float raw=out[t],a=(k==0?130:k==1?170:185);
   out[t]=clamp(((.69f*raw+a*(.12f+bands))*(1-.10f*v))* (.43f+.57f*edge),0.f,255.f);
  }
 }
 cout.write((char*)out.data(),out.size());
}
