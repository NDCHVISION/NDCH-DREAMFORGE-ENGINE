#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std; using F=float;
const int W=1080,H=1920,FPS=30,DUR=6; const F TAU=6.2831853f,HOR=1220,SX=540,SY=560,R=150;
struct V{F x,y,z;}; V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} V operator*(V a,F k){return{a.x*k,a.y*k,a.z*k};}
F cl(F x){return x<0?0:x>1?1:x;} F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);} F mix(F a,F b,F u){return a+(b-a)*u;} V mix(V a,V b,F u){return a*(1-u)+b*u;}
F rnd(int x,int y){unsigned h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return((h^(h>>16))&0xffffff)/16777216.f;}
F noise(F x,F y){int i=floorf(x),j=floorf(y);F u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return mix(mix(rnd(i,j),rnd(i+1,j),u),mix(rnd(i,j+1),rnd(i+1,j+1),u),v);}
F fbm(F x,F y){F s=0,a=.5f;for(int i=0;i<4;i++,a*=.5f,x=x*2+17,y=y*2+9)s+=a*noise(x,y);return s;}
F ring(F a,F f,F r){F u=a/TAU+.5f,w=ss(.9f,1,u);return mix(fbm(u*f,r),fbm((u-1)*f,r),w);} // seamless around the disc
// beats: t, moon offset along its path (sun radii), distance of the shadow edge on the salt (m), camera speed (m/s)
const F K[][4]={{0,-.42f,150,7},{1.3f,-.05f,1.2f,5},{2.6f,-.02f,.2f,2.2f},{3.9f,.045f,.2f,2.2f},{4.15f,.075f,900,6},{6,.42f,900,7}};
F key(F t,int c){int i=0;while(i<4&&t>K[i+1][0])i++;F u=cl((t-K[i][0])/(K[i+1][0]-K[i][0]));return c==2?expf(mix(logf(K[i][c]),logf(K[i+1][c]),u)):mix(K[i][c],K[i+1][c],u);}
F travel(F t){F s=0;for(F q=0;q<t;q+=1.f/120)s+=key(q,3)/120;return s;}
F salt(F x,F y,F&id){int i=floorf(x),j=floorf(y);F a=9,b=9;for(int m=-1;m<2;m++)for(int n=-1;n<2;n++){F p=i+m+.15f+.7f*rnd(i+m,j+n)-x,q=j+n+.15f+.7f*rnd(j+n+91,i+m)-y,d=sqrtf(p*p+q*q);if(d<a){b=a;a=d;id=rnd(i+m+7,j+n+3);}else if(d<b)b=d;}return b-a;}
struct S{F t,off,mx,my,sun,edge,z,back,jx,jy,flash;};
V sky(const S&s,F x,F y){
  F up=cl((HOR-y)/HOR),night=1-s.sun,dx=x-SX,dy=y-SY,r=sqrtf(dx*dx+dy*dy)/R,a=atan2f(dy,dx);
  V day=mix({.36f,.205f,.09f},{.016f,.020f,.034f},powf(up,.42f)),dark=mix({.30f,.105f,.028f},{.003f,.004f,.010f},powf(up,.30f)),c=mix(day,dark,night);
  F cloud=fbm(x*.0016f+s.t*.10f,(y-HOR)*.012f)*ss(.55f,0,up); c=c*(1-.55f*cloud*ss(.35f,.7f,cloud+.25f));
  int gx=x/7,gy=y/7;F h=rnd(gx,gy); if(h>.9965f){F px=x-gx*7-3.5f,py=y-gy*7-3.5f;c=c+V{1,.95f,.85f}*(night*night*.8f*rnd(gy,gx)*expf(-(px*px+py*py)*.9f)*(.65f+.35f*sinf(s.t*7+h*9e4f))*ss(.02f,.3f,up));}
  F mr=sqrtf((x-s.mx)*(x-s.mx)+(y-s.my)*(y-s.my))/(R*1.04f),lim=ss(1.008f,.992f,mr);
  if(r>.9f&&r<7){F spin=a+s.t*.05f,st=ring(spin,34,r*.7f-s.t*.22f),br=ring(spin,7,3.7f),q=max(r,1.f);
    F co=(1.15f*powf(q,-7)+.55f*powf(q,-2.7f)*(.25f+1.5f*st)*(.35f+1.5f*br))*ss(7,2.4f,r);
    c=c+V{1,.86f,.64f}*(co*(.12f+.75f*night)*1.05f);
    F pr=ss(.58f,.75f,ring(a,22,1.3f+s.t*.12f))*ss(1.10f,1.02f,r)*night;c=c+V{1.9f,.42f,.22f}*pr;}
  c=mix(c,V{.004f,.004f,.007f}*(1+3*s.sun),lim);
  if(r<1.01f)c=mix(c,V{60,48,30},ss(1.005f,.99f,r)*(1-lim)*ss(.0f,.02f,s.sun));
  F bx=x-(SX-(s.mx-SX)/(fabsf(s.off)+1e-4f)),by=y-(SY-(s.my-SY)/(fabsf(s.off)+1e-4f)),b=sqrtf(bx*bx+by*by)/R; // bead where the sun shows
  F ray=expf(-fabsf(by+.18f*bx)*.05f)*expf(-fabsf(bx)*.0042f)+.5f*expf(-fabsf(bx-.18f*by)*.06f)*expf(-fabsf(by)*.007f);
  return c+V{1,.70f,.36f}*((s.sun*(.13f/(b*b+.10f)+.022f/(b+.4f))+s.flash*(.55f/(b*b+.03f)+2.2f*ray))*(1-.82f*lim));}
V ground(const S&s,F x,F y){
  F d=(y-HOR)/W,z=.62f*1.25f/d,wx=(x-W/2)/W*z/.62f*.8f,wz=z+s.z,foot=z*z*.0011f,id=0;
  F jx=.30f*fbm(wx*2.3f,wz*2.3f)+.05f*noise(wx*13,wz*13),jz=.30f*fbm(wx*2.3f+40,wz*2.3f),id2=0,e=salt(wx*.8f+jx,wz*.8f+jz,id),e2=salt(wx*3.1f+jx*2,wz*3.1f+jz*2,id2),far=ss(.10f,.9f,foot),wd=.012f+.022f*fbm(wx*5,wz*5)+foot*.55f;
  F ridge=ss(wd+.035f,wd*.4f,e)*(1-far*.75f),fine=ss(.05f,.0f,e2)*(1-ss(.01f,.12f,foot)),lip=ss(.03f,.07f,e)*ss(.24f,.08f,e)*(1-far)+.55f*fine,gr=mix(.18f*(noise(wx*61+wz*37,wz*61-wx*37)+noise(wx*83-wz*49,wz*83+wx*49))+.75f*fbm(wx*11+wz*6,wz*11-wx*6)*(.6f+.8f*fbm(wx*2.1f,wz*2.1f))+.10f,.5f,ss(.004f,.05f,foot));
  F edge=s.edge*(1+.35f*(noise(wx*.12f+3,s.t)-.5f)),lit=s.back?ss(s.back*.8f,s.back*1.25f,z):ss(edge*1.25f,edge*.7f,z);
  F glint=expf(-powf((x-SX)/(140+d*620),2)),dust=fbm(wx*.35f+s.t*1.1f,wz*.09f-s.t*2.6f);
  V sun=V{.50f,.31f,.155f}*(.20f+.12f*id+.30f*gr-.16f*lip+.62f*ridge)+V{1.2f,.72f,.33f}*(glint*(.10f+.75f*ridge)*(.3f+gr));
  V dk=V{.020f,.019f,.025f}*(.35f+.35f*id+.8f*gr-.4f*lip)+V{.26f,.115f,.042f}*(ridge*.42f+.035f)+V{.50f,.36f,.22f}*(glint*(.05f+.60f*ridge)*(.5f+gr));
  V c=mix(dk,sun,lit)+V{.9f,.55f,.27f}*(s.flash*.35f*glint*(.3f+gr));
  F front=s.back?0:expf(-powf(logf(z/edge)*2.6f,2))*ss(0,.4f,s.edge); c=mix(c,V{.55f,.33f,.17f}*(.3f+1.1f*dust),front*.55f*ss(.3f,.65f,dust+.12f));
  c=c+V{.5f,.3f,.16f}*(ss(.5f,.8f,dust)*.16f*(.25f+lit)*ss(.6f,6,z));
  return mix(c,sky(s,x,HOR-2),ss(25,320,z)*.7f);}
void frame(F t,unsigned char*o){
  S s;s.t=t;s.off=key(t,1);s.mx=SX+s.off*R*.92f;s.my=SY-s.off*R*.39f;s.sun=powf(cl((fabsf(s.off)-.042f)/.30f),.55f);s.z=travel(t);
  s.edge=t<4?key(t,2):900;s.back=t>3.95f&&t<5?60*expf(-(t-3.95f)*5.2f)+.01f:0;s.flash=ss(3.90f,4.0f,t)*expf(-max(0.f,t-4.0f)*2.4f);
  F k=16*expf(-fabsf(t-1.25f)*6)+13*(t>3.95f?expf(-(t-3.95f)*5):0);s.jx=k*sinf(t*61);s.jy=k*cosf(t*47)+3*sinf(t*5);
  F zo=1+.035f*ss(1.2f,3.9f,t)-.035f*ss(3.95f,6,t),ex=1.02f+1.0f*ss(1.2f,2.2f,t)*(1-ss(3.9f,4.05f,t));
  auto run=[&](int id,int n){for(int y=id;y<H;y+=n)for(int x=0;x<W;x++){F X=(x-SX)/zo+SX+s.jx,Y=(y-900)/zo+900+s.jy;
    V c=(Y<HOR+1.5f?sky(s,X,Y):ground(s,X,Y))*ex;F v=1-.42f*(powf((x-540)/760.f,2)+powf((y-900)/1500.f,2)),g=(rnd(x+int(t*30)*131,y)-.5f)*.018f;F p[3]={c.x*v,c.y*v,c.z*v};
    for(int i=0;i<3;i++){F q=p[i];q=q*(2.51f*q+.03f)/(q*(2.43f*q+.59f)+.14f);o[(y*W+x)*3+i]=255*cl(powf(cl(q),1/2.2f)+g);}}};
  vector<thread>T;int n=max(1u,thread::hardware_concurrency());for(int i=0;i<n;i++)T.emplace_back(run,i,n);for(auto&q:T)q.join();}
int main(int c,char**v){vector<unsigned char>b(W*H*3);int n=c>1?c-1:FPS*DUR;for(int i=0;i<n;i++){frame(c>1?atof(v[i+1]):F(i)/FPS,b.data());fwrite(b.data(),1,b.size(),stdout);if((i+1)%60==0)fprintf(stderr,"frame %d/%d\n",i+1,n);}}
