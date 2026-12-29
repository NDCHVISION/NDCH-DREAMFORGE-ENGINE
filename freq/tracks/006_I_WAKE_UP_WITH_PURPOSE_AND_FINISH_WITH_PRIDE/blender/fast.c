// gcc -O3 -march=native -ffast-math -shared -fPIC fast.c -o fast.so -lm ; grade() for FREQ 006, same look as grade.py
#include <math.h>
static float vig[4000*4000]; static int vw=0,vh=0;
void grade(unsigned char*a,const float*gl,int h,int w,float gk,float gam,float lift,const signed char*noise,int off){
 if(vw!=w||vh!=h){vw=w;vh=h;for(int y=0;y<h;y++)for(int x=0;x<w;x++){float X=2.f*x/(w-1)-1,Y=2.f*y/(h-1)-1;vig[y*w+x]=1-.30f*powf((X*X+Y*Y)/2,1.3f);}}
 float lut[4097];for(int i=0;i<=4096;i++){float x=i/4096.f;x=x+lift*x*powf(1-x,4);float c=x*x*(3-2*x);lut[i]=powf(x*.55f+c*.45f,gam);}
 const float t[3]={.72f,.92f,1.10f},sh[3]={.030f,.008f,-.012f};
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int i=y*w+x;float p[3];
  for(int c=0;c<3;c++){float g=gl[i*3+c]*t[c]*gk;g=g<0?0:g>1?1:g;float v=1-(1-a[i*3+c]/255.f)*(1-g);p[c]=lut[(int)(v*4096)];}
  float l=.114f*p[0]+.587f*p[1]+.299f*p[2],k=(1-l)*(1-l)*(1-l),n=noise[(i+off)&4194303]*.0027f;
  for(int c=0;c<3;c++){float v=((l+(p[c]-l)*1.28f)+k*sh[c])*vig[i]+n;v=v<0?0:v>1?1:v;a[i*3+c]=(unsigned char)(v*255+.5f);}}
}
