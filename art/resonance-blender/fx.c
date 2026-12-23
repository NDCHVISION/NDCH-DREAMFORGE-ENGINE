#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define PI 3.14159265f
typedef struct{float p[3],R[9],f;}Cam; // R: cam->world columns; f px focal
static uint32_t rs=1234567; static inline float rn(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs>>8)*(1.f/16777216);} static inline float rg(){return (rn()+rn()+rn()+rn()-2)*1.73f;}
static inline float hsh(uint32_t i){i=(i^61)^(i>>16);i*=9;i^=i>>4;i*=0x27d4eb2d;i^=i>>15;return (i>>8)*(1.f/16777216);}
static inline int proj(const Cam*c,const float*P,int W,int H,float*x,float*y,float*z){
 float d[3]={P[0]-c->p[0],P[1]-c->p[1],P[2]-c->p[2]};const float*R=c->R;
 float a=R[0]*d[0]+R[3]*d[1]+R[6]*d[2],b=R[1]*d[0]+R[4]*d[1]+R[7]*d[2],e=-(R[2]*d[0]+R[5]*d[1]+R[8]*d[2]);
 *z=e; if(e<.15f)return 0; *x=W*.5f+c->f*a/e;*y=H*.5f-c->f*b/e;return 1;}
static inline void ray(const Cam*c,float x,float y,int W,int H,float*d){ // z-normalised dir
 float a=(x-W*.5f)/c->f,b=-(y-H*.5f)/c->f;const float*R=c->R;for(int i=0;i<3;i++)d[i]=R[i*3]*a+R[i*3+1]*b-R[i*3+2];}
/* ---- grains: pos[3n], vel[3n], role[n], en[n] */
void sim(int n,float*p,float*v,float*en,int f,const float*mapv,const float*mapx,const float*mapy,int M,float L,float env,float kick,float ag,int phase){
 const float dt=1.f/30; float t=f*dt;
 for(int i=0;i<n;i++){float*P=p+3*i,*V=v+3*i;float h=hsh(i),h2=hsh(i+7919*13),h3=hsh(i+104729*3);
  if(phase==0){ // on plate
   float u=(P[0]/L*.5f+.5f)*(M-1),w=(P[1]/L*.5f+.5f)*(M-1);int a=u,b=w;a=a<0?0:a>M-2?M-2:a;b=b<0?0:b>M-2?M-2:b;float fu=u-a,fw=w-b;int q=b*M+a;
   #define S(m) ((m[q]*(1-fu)+m[q+1]*fu)*(1-fw)+(m[q+M]*(1-fu)+m[q+M+1]*fu)*fw)
   float s=fabsf(S(mapv)),gx=S(mapx),gy=S(mapy);float th=.05f+.55f*h*h*h2+.16f*h3;float am=s>th?(s-th)/(s-th+.16f):0;
   if(kick>0){V[2]+=kick*(.35f+2.2f*am)*(.35f+rn());V[0]+=rg()*.35f*kick;V[1]+=rg()*.35f*kick;}
   if(P[2]<=.012f&&env>.02f&&rn()<.8f*env){V[2]=(.25f+2.4f*am)*env*rn();}
   float g=sqrtf(gx*gx+gy*gy)+1e-6f,sp=env*2.6f*am;
   V[0]+=(-gx/g*sp-V[0])*.35f;V[1]+=(-gy/g*sp-V[1])*.35f;
   float j=env*(.02f+.5f*am);V[0]+=rg()*j;V[1]+=rg()*j; if(env<.02f&&P[2]<=.012f){V[0]=V[1]=0;}
   V[2]-=9.f*dt;for(int k=0;k<3;k++)P[k]+=V[k]*dt;
   if(P[2]<.01f){P[2]=.01f;if(V[2]<0)V[2]=0;}
   float r=sqrtf(P[0]*P[0]+P[1]*P[1]);if(r>5.f){P[0]*=5.f/r;P[1]*=5.f/r;}if(r<.5f){P[0]*=.5f/(r+1e-3f);P[1]*=.5f/(r+1e-3f);}
   float e=fminf(1,fabsf(V[2])*.5f+.4f*env);en[i]+=(e-en[i])*.3f;
  } else if(phase==1){ // vortex then arch
   float ts=(f-510)/30.f, lt=ts-h*1.7f; float r=sqrtf(P[0]*P[0]+P[1]*P[1])+1e-3f;
   if(lt>0){
    float tz=.3f+h2*8.8f, tr=2.7f+.9f*h*h+1.7f*sinf(tz*.75f+t*1.6f)*sinf(tz*.75f+t*1.6f);
    float arm=floorf(h3*3)*PI*.6667f+(h-.5f)*.75f*h2; float want=arm+tz*.62f-t*2.1f, th=atan2f(P[1],P[0]),dth=want-th;dth-=2*PI*roundf(dth/(2*PI));
    float k=fminf(1,lt*.8f);
    float tx=-P[1]/r,ty=P[0]/r;float vt=-2.1f*tr*.6f+dth*tr*1.5f,vr=(tr-r)*2.2f,vz=(tz-P[2])*1.7f;
    float nx=sinf(P[1]*1.7f+t*2+h*3)*.5f,ny=cosf(P[0]*1.6f-t*1.7f+h*4)*.5f,nz=sinf(P[0]*1.3f+P[1]*1.1f+t)*.5f;
    float gx=tx*vt+P[0]/r*vr+nx,gy=ty*vt+P[1]/r*vr+ny,gz=vz+nz;
    if(i&1){ // arch builders
      float a=h2*PI*.5f; float tm=fabsf(a-.44f)/(PI*.5f-.44f); // reached when ag passes tm
      float go=ag>.004f?(ag-tm+.03f)/.16f:0; if(go>0){go=go>1?1:go; float R=3.53f+.8f*h3,s=(i&2)?1:-1; float A=a;
        float T[3]={s*R*cosf(A),(h-.5f)*.8f,3.67f+R*sinf(A)}; float q=6+10*go; gx=gx*(1-go)+(T[0]-P[0])*q;gy=gy*(1-go)+(T[1]-P[1])*q;gz=gz*(1-go)+(T[2]-P[2])*q;}}
    float c=.10f*k+.04f;V[0]+=(gx-V[0])*c;V[1]+=(gy-V[1])*c;V[2]+=(gz-V[2])*c;
    en[i]+=((.45f+.4f*k)-en[i])*.08f;
   } else {V[0]*=.8f;V[1]*=.8f;V[2]+=(.0f);en[i]*=.97f;}
   for(int k=0;k<3;k++)P[k]+=V[k]*dt; if(P[2]<.01f){P[2]=.01f;V[2]=0;}
  } else { // aftermath dust
   if(kick>0){float d[3]={P[0],P[1]+.0f,P[2]-3.9f};float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+.2f;float s=kick*(3.f+22.f*h*h);
     for(int k=0;k<3;k++)V[k]=V[k]*.2f+d[k]/l*s+rg()*2.2f; V[2]+=2.5f*kick*h3; en[i]=.9f;}
   float nx=sinf(P[1]*.55f+t*.8f+h*2)+.5f*sinf(P[2]*.9f-t),ny=cosf(P[0]*.5f-t*.7f+h2*2),nz=sinf(P[0]*.45f+P[1]*.4f+t*.6f);
   float dr=.075f; V[0]+=(nx*.45f-V[0])*dr;V[1]+=(ny*.45f-V[1])*dr;V[2]+=(nz*.30f-.42f-.25f*h2-V[2])*dr;
   for(int k=0;k<3;k++)P[k]+=V[k]*dt; if(P[2]<.012f&&P[0]*P[0]+P[1]*P[1]<25){P[2]=.012f;V[0]*=.5f;V[1]*=.5f;}
   en[i]+=((h3<.22f?.42f:h3<.4f?.06f:0.f)-en[i])*(h3<.22f?.045f:.075f);
  }}}
static inline void blob(float*o,int W,int H,float x,float y,float s,const float*c){
 int R=(int)ceilf(s*2.3f);if(R>40)R=40;int x0=(int)floorf(x)-R,x1=(int)floorf(x)+R+1,y0=(int)floorf(y)-R,y1=(int)floorf(y)+R+1;if(x1<0||y1<0||x0>=W||y0>=H)return;
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;float k=1/(2*s*s);
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float dx=i-x,dy=j-y,d=(dx*dx+dy*dy)*k;if(d>3.2f)continue;float w=(1-d*.3125f);w*=w;float*q=o+3*(j*W+i);q[0]+=c[0]*w;q[1]+=c[1]*w;q[2]+=c[2]*w;}}
static inline void disk(float*o,int W,int H,float x,float y,float s,const float*c){
 int R=(int)ceilf(s)+1;if(R>70)R=70;for(int j=(int)y-R;j<=y+R;j++)if(j>=0&&j<H)for(int i=(int)x-R;i<=x+R;i++)if(i>=0&&i<W){float d=sqrtf((i-x)*(i-x)+(j-y)*(j-y));float w=s-d+.5f;if(w<=0)continue;if(w>1)w=1;w*=.75f+.35f*d/s;float*q=o+3*(j*W+i);for(int k=0;k<3;k++)q[k]+=c[k]*w;}}
void splat(int n,const float*p,const float*pp,const float*en,const float*size,const Cam*c,const Cam*c0,const float*Z,int W,int H,float gain,float rad,float focus,float ap,int mirror,int f,float*o){
 for(int i=0;i<n;i++){float x,y,z,x0,y0,z0;const float*P=p+3*i,*Q=pp+3*i;if(!proj(c,P,W,H,&x,&y,&z))continue;if(!proj(c0,Q,W,H,&x0,&y0,&z0)){x0=x;y0=y;}
  float h=hsh(i*31+5);float tw=sinf(f*(.25f+.5f*h)+h*90);tw=tw>0?tw*tw*tw*tw*tw*tw:0;float e=en[i];
  float b=gain*(.10f*fminf(1,e*12)+.8f*e+fminf(1,e*12)*tw*(.9f+1.2f*e))*(.25f+2.2f*hsh(i*17+3)*hsh(i*13+77));
  float col[3]={1.f,.27f+.12f*h+.08f*e,.030f+.045f*h+.05f*e*e};
  float r=rad*(size?size[i]:(.6f+.8f*h))*c->f/z; float coc=ap*c->f*fabsf(1.f/focus-1.f/z);
  float s=sqrtf(r*r+.5f);
  float dx=(x-x0)*.5f,dy=(y-y0)*.5f,l=sqrtf(dx*dx+dy*dy);if(l>90)continue;int ns=1+(int)(l/(s*1.2f));if(ns>14)ns=14;
  int xi=(int)x,yi=(int)y;
  if(xi>=0&&yi>=0&&xi<W&&yi<H&&Z[yi*W+xi]<z-.10f)goto mir;
  if(xi<-60||yi<-60||xi>W+60||yi>H+60)goto mir;
  if(coc>3.f){float a=b*r*r*1.6f/(coc*coc);if(a>.0015f){float C[3]={col[0]*a,col[1]*a,col[2]*a};disk(o,W,H,x,y,coc>60?60:coc,C);}}
  else{s=sqrtf(s*s+coc*coc*.3f);float a=b*(r*r+.12f)/(s*s)*1.0f/ns;float C[3]={col[0]*a,col[1]*a,col[2]*a};for(int k=0;k<ns;k++){float u=ns>1?(k/(float)(ns-1)):0;blob(o,W,H,x-dx*u,y-dy*u,s,C);}}
  mir:
  if(mirror&&P[2]>.03f){float A[3]={P[0],P[1],-P[2]};if(!proj(c,A,W,H,&x,&y,&z))continue;xi=x;yi=y;if(xi<0||yi<0||xi>=W||yi>=H)continue;
   float d[3];ray(c,x,y,W,H,d);if(d[2]>=0)continue;float zz=-c->p[2]/d[2],X=c->p[0]+d[0]*zz,Y=c->p[1]+d[1]*zz;if(X*X+Y*Y>25||fabsf(Z[yi*W+xi]-zz)>.12f)continue;
   float s2=sqrtf(r*r+.7f+P[2]*P[2]*.9f);float a=b*.20f*(r*r+.12f)/(s2*s2);float C[3]={col[0]*a,col[1]*a*.9f,col[2]*a*.8f};blob(o,W,H,x,y,s2,C);}
 }}
/* depth reprojection of neighbours a,b to camera t */
void interp(const float*Ia,const float*Za,const Cam*ca,const float*Ib,const float*Zb,const Cam*cb,const Cam*ct,int W,int H,float*O,float*ZO,float*tmp){
 int N=W*H;for(int i=0;i<N;i++)tmp[i]=1e12f;
 for(int s=0;s<2;s++){const float*Z=s?Zb:Za;const Cam*c=s?cb:ca;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float z=Z[j*W+i];if(z>400)z=400;float d[3],P[3],x,y,q;ray(c,i+.5f,j+.5f,W,H,d);for(int k=0;k<3;k++)P[k]=c->p[k]+d[k]*z;
   if(!proj(ct,P,W,H,&x,&y,&q))continue;int X=(int)floorf(x),Y=(int)floorf(y);if(X<0||Y<0||X>=W||Y>=H)continue;if(q<tmp[Y*W+X])tmp[Y*W+X]=q;}}
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float z=tmp[j*W+i];if(z>1e11f){float m=-1;for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++){int X=i+u,Y=j+v;if(X<0||Y<0||X>=W||Y>=H)continue;float q=tmp[Y*W+X];if(q<1e11f&&q>m)m=q;}z=m>0?m:400;}ZO[j*W+i]=z;float d[3],P[3];ray(ct,i+.5f,j+.5f,W,H,d);for(int k=0;k<3;k++)P[k]=ct->p[k]+d[k]*z;
  float C[3]={0,0,0},w=0,C2[3]={0,0,0},w2=0;for(int s=0;s<2;s++){const float*I=s?Ib:Ia,*Z=s?Zb:Za;const Cam*c=s?cb:ca;float x,y,q;if(!proj(c,P,W,H,&x,&y,&q))continue;x-=.5f;y-=.5f;
   float ed=1;if(x<0||y<0||x>W-1.01f||y>H-1.01f){ed=.001f;x=x<0?0:x>W-1.01f?W-1.01f:x;y=y<0?0:y>H-1.01f?H-1.01f:y;}
   int a=x,b=y;float u=x-a,v=y-b;const float*A=I+3*(b*W+a),*B=A+3*W;float zs=Z[(int)(y+.5f)*W+(int)(x+.5f)];if(zs>400)zs=400;float ok=fabsf(zs-q)<.04f*q+.06f?1:.004f;{int xi=(int)(x+.5f),yi=(int)(y+.5f);float mn=zs;for(int v2=-2;v2<=2;v2++)for(int u2=-2;u2<=2;u2++){int X=xi+u2,Y=yi+v2;if(X<0||Y<0||X>=W||Y>=H)continue;float zz=Z[Y*W+X];if(zz<mn)mn=zz;}if(zs-mn>.05f*zs+.25f)ok*=.06f;}ok*=ed;
   for(int k=0;k<3;k++){float t=(A[k]*(1-u)+A[k+3]*u)*(1-v)+(B[k]*(1-u)+B[k+3]*u)*v;C[k]+=t*ok;}w+=ok;}
  for(int k=0;k<3;k++)O[3*(j*W+i)+k]=w>0?C[k]/w:0;}}
/* atmosphere: height fog + beam, returns fogged image in place */
void atmos(float*I,const float*Z,const Cam*c,int W,int H,const float*nz,int M,float t,float glow,float beam,float dens){
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float z=Z[j*W+i];int sky=z>200;if(sky)z=95;float d[3];ray(c,i+.5f,j+.5f,W,H,d);float*q=I+3*(j*W+i);
  float P[3];for(int k=0;k<3;k++)P[k]=c->p[k]+d[k]*z; float hz=P[2]<0?0:P[2];
  // noise sampled at two depths along the ray
  float n=0;for(int s=0;s<2;s++){float zz=z*(s?.95f:.55f);if(zz>60)zz=60;float X=c->p[0]+d[0]*zz,Y=c->p[1]+d[1]*zz,Q=c->p[2]+d[2]*zz;float u=(X*.8f+Y*.45f+t*.9f)*11.f,v=(Q*1.5f-Y*.35f+X*.1f-t*.35f)*11.f;u-=M*floorf(u/M);v-=M*floorf(v/M);int a=u,b=v;if(a>=M)a=0;if(b>=M)b=0;float fu=u-a,fv=v-b;int a1=(a+1)%M,b1=(b+1)%M;n+=.5f*((nz[b*M+a]*(1-fu)+nz[b*M+a1]*fu)*(1-fv)+(nz[b1*M+a]*(1-fu)+nz[b1*M+a1]*fu)*fv);}
  float am=1-expf(-dens*powf(z*.0165f,1.7f)*(.35f+1.3f*n)*(.30f+.9f*expf(-hz*.10f)));
  float up=expf(-hz*.045f);float gl=(.55f+1.1f*glow)*(.35f+.9f*n);
  float F[3]={.115f*gl*up+.012f,.036f*gl*up+.007f,.021f*gl*up+.007f};
  for(int k=0;k<3;k++)q[k]=q[k]*(1-am)+F[k]*am;
  if(beam>0){ // vertical shaft over the fork
   float A=d[0]*d[0]+d[1]*d[1],B=c->p[0]*d[0]+c->p[1]*d[1];float s=A>1e-6f?-B/A:0;if(s>0){float lim=s<z?1:expf(-(s-z)*1.2f);float X=c->p[0]+d[0]*s,Y=c->p[1]+d[1]*s,Q=c->p[2]+d[2]*s;float r=sqrtf(X*X+Y*Y);
     float w=4.6f-.10f*Q;if(w<1.4f)w=1.4f;if(Q>0){float a=expf(-powf(r/w,2)*1.6f)*lim*(1-expf(-Q*.6f));float side=(X*c->p[1]-Y*c->p[0]);side=side>0?r:-r;float st=.65f+.35f*sinf(side*3.1f+t*.35f)*sinf(side*1.37f-t*.22f+2);a*=st*(.5f+.8f*n)*beam*(.35f+.65f*fminf(1,Q/14.f));q[0]+=a*1.f;q[1]+=a*.60f;q[2]+=a*.32f;}}}
 }}
static inline float smp(const float*I,int W,int H,float x,float y,int k){x=x<0?0:x>W-1.01f?W-1.01f:x;y=y<0?0:y>H-1.01f?H-1.01f:y;int a=x,b=y;float u=x-a,v=y-b;const float*A=I+3*(b*W+a)+k,*B=A+3*W;return (A[0]*(1-u)+A[3]*u)*(1-v)+(B[0]*(1-u)+B[3]*u)*v;}
void finish(const float*I,const float*bl,int bw,int bh,int W,int H,float ex,float cx,float cy,int ns,const float*sr,const float*sa,float ca,float bloom,float sharp,uint32_t seed,const uint8_t*cap,float capa,uint8_t*o){
 rs=seed*2654435761u|1;float asp=1.f/H;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float dx=(i-cx)*asp,dy=(j-cy)*asp,r=sqrtf(dx*dx+dy*dy)+1e-5f,off=0;for(int s=0;s<ns;s++){float e=(r-sr[s])/.045f;if(e*e<9)off+=sa[s]*e*expf(-e*e);}
  float ox=dx/r*off*H,oy=dy/r*off*H;float ux=(i-W*.5f)/(H*.5f),uy=(j-H*.5f)/(H*.5f),r2=ux*ux+uy*uy;float v=1-.34f*r2*r2*.75f-.12f*r2;
  float g=(rn()+rn()-1)*.030f;float c[3];
  for(int k=0;k<3;k++){float m=(k-1)*(ca*r2+off*.35f);float x=i-ox+ux*m*H*.5f,y=j-oy+uy*m*H*.5f;float a=smp(I,W,H,x,y,k);
   if(sharp>0){float b=.25f*(smp(I,W,H,x-1.2f,y,k)+smp(I,W,H,x+1.2f,y,k)+smp(I,W,H,x,y-1.2f,k)+smp(I,W,H,x,y+1.2f,k));float s=a+sharp*(a-b);a=s<0?0:s>a*1.5f?a*1.5f:s;}
   float b=smp(bl,bw,bh,x*bw/W,y*bh/H,k);c[k]=(a+b*bloom)*ex*v;}
  {float l=.3f*c[0]+.5f*c[1]+.2f*c[2];float w=.07f+.11f*l/(l+1.5f);for(int k=0;k<3;k++)c[k]=c[k]*(1-w)+l*w;}
  for(int k=0;k<3;k++){float x=c[k];x=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);x=x<0?0:x>1?1:x;c[k]=powf(x,1/2.2f);}
  float L=.3f*c[0]+.59f*c[1]+.11f*c[2];
  for(int k=0;k<3;k++){float x=c[k]+g*(1.f-L)*(.35f+L*1.5f);
   if(cap&&capa>0){const uint8_t*q=cap+4*(j*W+i);float a=q[3]*capa/255.f;x=x*(1-a)+q[k]*capa/255.f;}
   x=x*255+.5f;o[3*(j*W+i)+k]=x<0?0:x>255?255:(uint8_t)x;}}}
