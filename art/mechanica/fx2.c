/* Atmosphere and particles for the MECHANICA films. fx.c (RESONANCE film) supplies the camera, blob, disk and finish code. */
#include "../resonance-blender/fx.c"
/* exponential height fog with drifting noise. p: dens hfall h0 far noise nscale windx windz | base rgb | glow rgb | dir xyz pow */
void fog(float*I,const float*Z,const Cam*c,int W,int H,const float*nz,int M,float t,const float*p){
 float dl=sqrtf(p[14]*p[14]+p[15]*p[15]+p[16]*p[16])+1e-6f;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float*q=I+3*(j*W+i),d[3];ray(c,i+.5f,j+.5f,W,H,d);float L=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);float z=Z[j*W+i];if(!(z<p[3]))z=p[3];
  float h0=c->p[2]-p[2],dz=d[2]*z,k=p[1];float a=k*dz,in;float e0=expf(-k*(h0<-20/k?-20/k:h0));if(e0>3)e0=3;in=fabsf(a)<1e-3f?e0:e0*(1-expf(-(a<-12?-12:a)))/a;if(in>3)in=3;if(in<0)in=0;
  float n=0;for(int s=0;s<3;s++){float zz=z*(s==0?.2f:s==1?.5f:.9f);if(zz>p[3]*.6f)zz=p[3]*.6f;float X=c->p[0]+d[0]*zz,Y=c->p[1]+d[1]*zz,Q=c->p[2]+d[2]*zz;float u=(X*.8f+Y*.45f+t*p[6])*p[5]*M*.01f,v=(Q*1.5f-Y*.35f+X*.1f+t*p[7])*p[5]*M*.01f;u-=M*floorf(u/M);v-=M*floorf(v/M);int A=u,b=v;if(A>=M)A=0;if(b>=M)b=0;float fu=u-A,fv=v-b;int a1=(A+1)%M,b1=(b+1)%M;n+=.3333f*((nz[b*M+A]*(1-fu)+nz[b*M+a1]*fu)*(1-fv)+(nz[b1*M+A]*(1-fu)+nz[b1*M+a1]*fu)*fv);}
  float N=1+p[4]*(n-.5f)*2;if(N<0)N=0;float am=1-expf(-p[0]*z*L*in*N);
  float cs=(d[0]*p[14]+d[1]*p[15]+d[2]*p[16])/(L*dl);cs=cs>0?powf(cs,p[17]):0;
  for(int s=0;s<3;s++)q[s]=q[s]*(1-am)+(p[8+s]+p[11+s]*cs)*am*(.7f+.6f*n);}}
/* light scattered in air around a point: integral of 1/(1+(d/r)^2) along the ray, stopped by the depth */
void glow(float*I,const float*Z,const Cam*c,int W,int H,const float*P,float r,const float*col,float cut){
 float o[3]={P[0]-c->p[0],P[1]-c->p[1],P[2]-c->p[2]};float x,y,ze;int vis=proj(c,P,W,H,&x,&y,&ze);int x0=0,x1=W,y0=0,y1=H;if(vis){float R=c->f*r*cut/ze;x0=x-R;x1=x+R+1;y0=y-R;y1=y+R+1;if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W)x1=W;if(y1>H)y1=H;}else if(o[0]*o[0]+o[1]*o[1]+o[2]*o[2]>r*r*cut*cut)return;
 for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){float d[3];ray(c,i+.5f,j+.5f,W,H,d);float L=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);float s=(o[0]*d[0]+o[1]*d[1]+o[2]*d[2])/L;float b2=o[0]*o[0]+o[1]*o[1]+o[2]*o[2]-s*s;if(b2<0)b2=0;
  float w=sqrtf(r*r+b2),zz=Z[j*W+i]*L;if(!(zz<1e6f))zz=1e6f;float a=r/w*(atanf((zz-s)/w)-atanf(-s/w));float f=1-sqrtf(b2)/(r*cut);if(f<=0)continue;f*=f*(3-2*f);a*=f;float*q=I+3*(j*W+i);for(int k=0;k<3;k++)q[k]+=col[k]*a;}}
/* a cone of light: origin A, unit dir D, length, radius r0..r1 */
void shaft(float*I,const float*Z,const Cam*c,int W,int H,const float*A,const float*D,float len,float r0,float r1,const float*col,const float*nz,int M,float t,float stripe){
 float w0[3]={c->p[0]-A[0],c->p[1]-A[1],c->p[2]-A[2]};
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float d[3];ray(c,i+.5f,j+.5f,W,H,d);float a=d[0]*d[0]+d[1]*d[1]+d[2]*d[2],b=d[0]*D[0]+d[1]*D[1]+d[2]*D[2],dd=d[0]*w0[0]+d[1]*w0[1]+d[2]*w0[2],e=D[0]*w0[0]+D[1]*w0[1]+D[2]*w0[2];float den=a-b*b;if(den<1e-5f)den=1e-5f;float s=(b*e-dd)/den,u=(a*e-b*dd)/den;if(s<0)s=0;float z=Z[j*W+i];if(!(z<1e5f))z=1e5f;
  u=e+b*s;if(u<0||u>len)continue;float X[3];for(int k=0;k<3;k++)X[k]=c->p[k]+d[k]*s-(A[k]+D[k]*u);float r=sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]),w=r0+(r1-r0)*u/len;float g=expf(-1.8f*r*r/(w*w));if(g<.004f)continue;
  float lim=s<z?1:expf(-(s-z)*2.f/w);float side=(X[0]*d[1]-X[1]*d[0])>0?r/w:-r/w;float st=1-stripe+stripe*sinf(side*7.1f+t*.3f)*sinf(side*3.3f-t*.21f+2);
  float uu=(side*.6f+u*.13f+t*.05f)*M*.35f,v=(u*.21f-t*.08f)*M*.35f;uu-=M*floorf(uu/M);v-=M*floorf(v/M);float n=nz[((int)v%M)*M+((int)uu%M)];
  float f=g*lim*st*(.55f+.9f*n)*(1-expf(-u*3/len*4))*(1-u/len*.6f)*w/sqrtf(den/a+.05f)/(r0+r1);float*q=I+3*(j*W+i);for(int k=0;k<3;k++)q[k]+=col[k]*f;}}
/* coloured particles with motion streaks, focus and depth. rad = world radius per particle */
void dust(int n,const float*p,const float*pp,const float*col,const float*rad,const Cam*c,const Cam*c0,const float*Z,int W,int H,float focus,float ap,float bias,float mind,float*o){
 for(int i=0;i<n;i++){float x,y,z,x0,y0,z0;const float*P=p+3*i,*Q=pp+3*i,*K=col+3*i;if(K[0]+K[1]+K[2]<1e-5f)continue;if(!proj(c,P,W,H,&x,&y,&z)||z<mind)continue;if(!proj(c0,Q,W,H,&x0,&y0,&z0)){x0=x;y0=y;}
  if(x<-80||y<-80||x>W+80||y>H+80)continue;int xi=x,yi=y;if(xi>=0&&yi>=0&&xi<W&&yi<H&&Z[yi*W+xi]<z-bias)continue;
  float r=rad[i]*c->f/z,coc=ap*c->f*fabsf(1/focus-1/z),s=sqrtf(r*r+.42f);float dx=(x-x0)*.5f,dy=(y-y0)*.5f,l=sqrtf(dx*dx+dy*dy);if(l>160)continue;
  if(coc>3){float R=coc>64?64:coc,a=r*r*1.6f/(R*R);if(a>.0008f){float C[3]={K[0]*a,K[1]*a,K[2]*a};disk(o,W,H,x,y,R,C);}continue;}
  s=sqrtf(s*s+coc*coc*.3f);if(s>15)s=15;int ns=1+(int)(l/(s*1.1f));if(ns>28)ns=28;float q=r<s?r:s,a=(q*q+.03f)/(s*s)/ns;if(r>15)a*=225/(r*r); /* a speck on the lens is a haze, not a lamp */ float C[3]={K[0]*a,K[1]*a,K[2]*a};for(int k=0;k<ns;k++){float u=ns>1?k/(float)(ns-1):0;blob(o,W,H,x-dx*u,y-dy*u,s,C);}}}
