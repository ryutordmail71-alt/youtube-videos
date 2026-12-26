// 風船5万個用の軽い3D描画（レイと図形の交点を、画面の小さい四角の中だけで計算する）
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);}
static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V nrm(V a){return mul(a,1.f/(len(a)+1e-9f));}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float hsh(int x,int y){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);
 return mixf(mixf(hsh(i,j),hsh(i+1,j),f),mixf(hsh(i,j+1),hsh(i+1,j+1),f),g);}
static int W,H,S;static float *Z;static float *C;static V E,X,Y,F;static float K;static V SUN;
#define SM 2048
static float sm[SM*SM];static V sc,sx,sy;static float sr;
static V skyc(V d){float t=cl(d.y);V a=v(.42f,.68f,.96f),b=v(.05f,.22f,.68f);V c=mixv(a,b,sqrtf(t));float g=cl(dot(d,SUN));c=add(c,mul(v(1,.85f,.6f),.25f*powf(g,24)+.08f*powf(g,4)));return c;}
static int shon;
static float shadow(V p,int soft){if(!shon)return 1;V q=sub(p,sc);float u=(dot(q,sx)/sr*.5f+.5f)*SM,w=(dot(q,sy)/sr*.5f+.5f)*SM,d=dot(q,SUN);
 if(u<4||w<4||u>SM-5||w>SM-5)return 1;int r=soft?2:1,st=soft?2:1;float s=0;int n=0;for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++){s+=sm[((int)w+j*st)*SM+(int)u+i*st]<d+.06f;n++;}return s/n;}
static inline int proj(V p,float*u,float*w,float*z){V q=sub(p,E);*z=dot(q,F);if(*z<.05f)return 0;*u=W*S*.5f+dot(q,X)/ *z*K;*w=H*S*.5f-dot(q,Y)/ *z*K;return 1;}
static inline V ray(float px,float py){return nrm(add(F,add(mul(X,(px-W*S*.5f)/K),mul(Y,-(py-H*S*.5f)/K))));}
static float hazeK;
static V haze(V c,V p){float d=len(sub(p,E));float h=1-expf(-d*hazeK);return mixv(c,v(.50f,.72f,.95f),h);}
static inline void put(int i,float z,V c){Z[i]=z;C[i*3]=c.x;C[i*3+1]=c.y;C[i*3+2]=c.z;}
static V lit(V c,V n,V d,float sh,float ao,float gloss,float trans){
 float nl=dot(n,SUN),nv=cl(-dot(n,d));float df=cl((nl+.22f)/1.22f)*mixf(.18f,1,sh);
 V am=mixv(v(.30f,.34f,.26f),v(.62f,.76f,1.0f),n.y*.5f+.5f);
 V o=had(c,add(mul(v(1.55f,1.42f,1.2f),df),mul(am,.62f*ao)));
 if(trans>0){float e=powf(1-nv,2);V s=had(c,mixv(c,v(1,1,1),.35f));o=add(o,mul(s,trans*(.35f*e+.22f*cl(-nl)*1.2f+.1f)*ao));}
 if(gloss>0){V r=sub(d,mul(n,2*dot(d,n)));float rl=cl(dot(r,SUN));float fr=.04f+.96f*powf(1-nv,5);
  o=add(o,mul(v(1,.97f,.9f),gloss*sh*(1.6f*powf(rl,220)+.16f*powf(rl,24))));o=add(o,mul(skyc(v(r.x,fabsf(r.y),r.z)),gloss*fr*.6f*ao));
  V L2=nrm(add(mul(X,-.5f),add(mul(Y,.75f),mul(F,-.6f))));float r2=cl(dot(r,L2));o=add(o,mul(v(1,1,1),gloss*.30f*ss(.955f,.975f,r2)*ao));}
 return o;}
static float rc(V p,float r1,float r2,float h,V*n){ // 風船のしずく形（軸は-y）
 float y=-p.y,q=sqrtf(p.x*p.x+p.z*p.z);float b=(r1-r2)/h,a=sqrtf(1-b*b);float k=-b*q+a*y;
 if(k<0){float l=sqrtf(q*q+y*y);*n=mul(p,1/(l+1e-9f));return l-r1;}
 if(k>a*h){float yy=y-h,l=sqrtf(q*q+yy*yy);*n=mul(v(p.x,-yy,p.z),1/(l+1e-9f));return l-r2;}
 float iq=1/(q+1e-9f);*n=v(p.x*iq*a,-b,p.z*iq*a);return q*a+y*b-r1;}
void init(int w,int h,int s,float sxx,float syy,float szz){W=w;H=h;S=s;free(Z);free(C);Z=malloc(sizeof(float)*w*h*s*s);C=malloc(sizeof(float)*3*w*h*s*s);SUN=nrm(v(sxx,syy,szz));}
void cam(float*e,float*t,float fov,float hz){E=v(e[0],e[1],e[2]);F=nrm(sub(v(t[0],t[1],t[2]),E));X=nrm(cross(F,v(0,1,0)));Y=cross(X,F);K=H*S*.5f/tanf(fov*.5f);hazeK=hz;}
void shbegin(float*c,float r){sc=v(c[0],c[1],c[2]);sr=r;sx=nrm(cross(SUN,v(0,1,0)));sy=cross(sx,SUN);for(int i=0;i<SM*SM;i++)sm[i]=-1e9f;shon=1;}
void shsph(const float*b,int n,int st){for(int k=0;k<n;k++){const float*q=b+k*st;float r=q[3]*.15f;if(st==8)r=q[3];V p=sub(v(q[0],q[1],q[2]),sc);float u=(dot(p,sx)/sr*.5f+.5f)*SM,w=(dot(p,sy)/sr*.5f+.5f)*SM,d=dot(p,SUN),R=r/sr*.5f*SM;if(R<.7f)R=.7f;
 for(int j=fmaxf(0,w-R);j<=w+R&&j<SM;j++)for(int i=fmaxf(0,u-R);i<=u+R&&i<SM;i++){float e=(i-u)*(i-u)+(j-w)*(j-w);if(e<=R*R){float z=d-r*.3f;if(z>sm[j*SM+i])sm[j*SM+i]=z;}}}}
void shbox(const float*q){ // cx cy cz hx hy hz ay
 V c=v(q[0],q[1],q[2]);float ca=cosf(q[6]),sa=sinf(q[6]);int n=60;float st=sr*2/SM*.8f;
 for(int f=0;f<3;f++)for(int s=-1;s<=1;s+=2){int a=(f+1)%3,b=(f+2)%3;float hh[3]={q[3],q[4],q[5]};int na=fminf(1500,2*hh[a]/st)+2,nb=fminf(1500,2*hh[b]/st)+2;
  for(int i=0;i<=na;i++)for(int j=0;j<=nb;j++){float l[3];l[f]=s*hh[f];l[a]=-hh[a]+2*hh[a]*i/na;l[b]=-hh[b]+2*hh[b]*j/nb;V p=v(c.x+l[0]*ca+l[2]*sa,c.y+l[1],c.z-l[0]*sa+l[2]*ca);p=sub(p,sc);int u=(dot(p,sx)/sr*.5f+.5f)*SM,w=(dot(p,sy)/sr*.5f+.5f)*SM;if(u<0||w<0||u>=SM||w>=SM)continue;float d=dot(p,SUN);if(d>sm[w*SM+u])sm[w*SM+u]=d;}}}
static V ground(V p,float d){float r=sqrtf(p.x*p.x+p.z*p.z);float fd=expf(-d*.02f);
 V g=v(.20f,.42f,.09f);float st=ss(-.15f,.15f,sinf(p.x*1.05f));g=mul(g,mixf(1,mixf(.86f,1.14f,st),fd));
 float n=vn(p.x*9,p.z*9)*.5f+vn(p.x*31,p.z*31)*.5f;g=mul(g,1+(n-.5f)*.55f*expf(-d*.05f));g=mul(g,1+(vn(p.x*.5f,p.z*.5f)-.5f)*.3f);
 float cx=p.x/46.f+100,cz=p.z/34.f+100;cx+=.18f*vn(cz*.4f,3);int i=floorf(cx),j=floorf(cz);float h=hsh(i,j),h2=hsh(j,i+77);
 V q=h<.3f?v(.27f,.46f,.12f):h<.5f?v(.55f,.50f,.18f):h<.68f?v(.16f,.36f,.10f):h<.85f?v(.40f,.55f,.18f):v(.42f,.31f,.18f);
 float row=sinf((h2<.5f?p.x:p.z)*2.2f);q=mul(q,1+.10f*row*expf(-d*.006f));q=mul(q,.92f+.16f*vn(p.x*.11f,p.z*.11f));
 float ex=fminf(cx-i,1-(cx-i))*46,ez=fminf(cz-j,1-(cz-j))*34,e=fminf(ex,ez);q=mixv(v(.62f,.58f,.48f),q,ss(1.2f,1.9f,e));
 float rv=fabsf(p.z+70+28*sinf(p.x*.013f)+9*sinf(p.x*.041f));q=mixv(v(.16f,.36f,.55f),q,ss(6.f,7.5f,rv));
 return mixv(g,q,ss(21,23,fmaxf(fabsf(p.x)*(p.z>0?.55f:1.f),p.z>0?p.z*.32f:-p.z)));}
void bg(void){ // 背景は画面1画素ごとに1回
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V d=ray((x+.5f)*S,(y+.5f)*S);V c;float z=1e8f;if(d.y<-1e-4f){float t=-E.y/d.y;if(t<4000){V p=add(E,mul(d,t));V g=ground(p,t);float s=shadow(v(p.x,0,p.z),1);
   c=had(g,add(mul(v(1.55f,1.42f,1.2f),.80f*mixf(.16f,1,s)),mul(v(.5f,.62f,.85f),.55f)));c=haze(c,p);z=t*dot(d,F);}else c=v(.50f,.72f,.95f);}
  else{c=skyc(d);c=mixv(v(.50f,.72f,.95f),c,ss(0,.10f,d.y));}
  for(int j=0;j<S;j++)for(int i=0;i<S;i++)put((y*S+j)*W*S+x*S+i,z,c);}}
static float cx0,cy0,cz0,cR;
void clus(float x,float y,float z,float R){cx0=x;cy0=y;cz0=z;cR=R;}
// 風船 x y z 大きさ r g b 傾きx 傾きz（9個ずつ）
void balloons(const float*b,int n){for(int k=0;k<n;k++){const float*q=b+k*9;V p=v(q[0],q[1],q[2]);float s=q[3];if(s<.01f)continue;float u,w,z;if(!proj(p,&u,&w,&z))continue;float R=s*.27f/z*K+1;if(u+R<0||w+R<0||u-R>W*S||w-R>H*S)continue;
  V col=v(q[4],q[5],q[6]);int big=s*.14f/z*K>9;V ax=nrm(v(q[7],1,q[8])),bx=nrm(cross(ax,v(0,0,1))),bz=cross(bx,ax);
  int y0=fmaxf(0,w-R),y1=fminf(H*S-1,w+R),x0=fmaxf(0,u-R),x1=fminf(W*S-1,u+R);float br=s*.30f;
  float ddc=cR>0?(cR-len(sub(p,v(cx0,cy0,cz0)))):0;
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){int id=j*W*S+i;if(Z[id]<z-br)continue;V d=ray(i+.5f,j+.5f);V o=sub(E,p);V N;float t;
   if(big){float B=dot(o,d),c=dot(o,o)-br*br,D=B*B-c;if(D<0)continue;t=-B-sqrtf(D);if(t<0)t=0;V O=v(dot(o,bx)/s,dot(o,ax)/s,dot(o,bz)/s),Dd=v(dot(d,bx),dot(d,ax),dot(d,bz));t/=s;int hit=0;float te=t+.62f;V nn;
     for(int a=0;a<40;a++){V m=add(O,mul(Dd,t));float e=rc(m,.14f,.012f,.200f,&nn);V n2;float yy=m.y+.214f;float e2=sqrtf(m.x*m.x+m.z*m.z+yy*yy)-.017f;if(e2<e){e=e2;nn=mul(v(m.x,yy,m.z),1/(e2+.017f));}if(e<.0006f){hit=1;break;}t+=e;if(t>te)break;}
     if(!hit)continue;t*=s;N=add(add(mul(bx,nn.x),mul(ax,nn.y)),mul(bz,nn.z));}
   else{float r=.143f*s;float B=dot(o,d),D=B*B-dot(o,o)+r*r;if(D<0)continue;t=-B-sqrtf(D);if(t<0)continue;N=mul(add(o,mul(d,t)),1/r);}
   V P=add(E,mul(d,t));float zz=t*dot(d,F);if(zz>=Z[id])continue;float sh=shadow(add(P,mul(N,.05f)),0);float ao=1;if(cR>0){float dd=cR-len(sub(P,v(cx0,cy0,cz0)));ao=1-.62f*ss(.05f,.6f,dd);}
   put(id,zz,haze(lit(col,N,d,sh,ao,1,.9f),P));}}}
// 玉（雲・木など） x y z r cr cg cb 種類（0=ふつう 1=雲 2=つや 3=葉）
void spheres(const float*b,int n){for(int k=0;k<n;k++){const float*q=b+k*8;V p=v(q[0],q[1],q[2]);float r=q[3];float u,w,z;V rel=sub(p,E);z=dot(rel,F);if(z<r*1.02f)continue;proj(p,&u,&w,&z);float R=r/z*K*1.25f+1;if(u+R<0||w+R<0||u-R>W*S||w-R>H*S)continue;V col=v(q[4],q[5],q[6]);int ty=q[7];
  int y0=fmaxf(0,w-R),y1=fminf(H*S-1,w+R),x0=fmaxf(0,u-R),x1=fminf(W*S-1,u+R);
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){int id=j*W*S+i;V d=ray(i+.5f,j+.5f);V o=mul(rel,-1);float B=dot(o,d),D=B*B-dot(o,o)+r*r;if(D<0)continue;float t=-B-sqrtf(D);if(t<0)continue;float zz=t*dot(d,F);if(zz>=Z[id])continue;V P=add(E,mul(d,t));V N=mul(sub(P,p),1/r);V c;
   if(ty==1){float nl=dot(N,SUN)*.5f+.5f;c=mixv(v(.66f,.78f,.98f),v(1.75f,1.70f,1.62f),ss(.1f,.8f,nl*.7f+N.y*.15f+.15f));float e=cl(-dot(N,d));float al=ss(.0f,.5f,e);c=mixv(v(C[id*3],C[id*3+1],C[id*3+2]),haze(c,P),al);if(al<.5f){C[id*3]=c.x;C[id*3+1]=c.y;C[id*3+2]=c.z;continue;}}
   else{if(ty==4){float a=atan2f(N.z,N.x)*5+1.2f*vn(N.y*6,3);col=mixv(v(.10f,.36f,.07f),v(.02f,.10f,.03f),ss(-.1f,.35f,sinf(a)));}if(ty==3){float m=.75f+.5f*vn(P.x*7+P.y*5,P.z*7-P.y*6);col=mul(v(q[4],q[5],q[6]),m);}c=haze(lit(col,N,d,shadow(add(P,mul(N,.06f)),1),1,(ty==2||ty==4)?.7f:0,0),P);}
   put(id,zz,c);}}}
static V tex(int m,V l,V n,V h){ // 箱の模様
 if(m==1){float a=fabsf(n.x)>.5f?l.z:l.x;float u=a*11,w=l.y*17;int j=floorf(w);float f=w-j;float s=sinf((u+(j&1)*.5f*2)*3.14159f);float b=.62f+.38f*sqrtf(cl(1-powf(2*f-1,2)))*(.75f+.25f*fabsf(s));V c=mul(v(.72f,.45f,.20f),b);if(l.y>h.y-.09f||l.y<-h.y+.07f)c=mul(v(.45f,.24f,.10f),.85f+.2f*sinf(a*26));return c;}
 if(m==2){V c=v(.90f,.86f,.78f);if(fabsf(n.y)<.5f){float a=fabsf(n.x)>.5f?l.z:l.x,ha=fabsf(n.x)>.5f?h.z:h.x;float y=(l.y+h.y)/3.f;float fy=y-floorf(y);float nx=floorf(ha*2/2.4f);float x=(a+ha)/(2*ha)*nx;float fx=x-floorf(x);
   if(fy<.05f)c=v(.62f,.56f,.50f);else if(fx>.2f&&fx<.8f&&fy>.3f&&fy<.82f){c=v(.18f,.32f,.46f);if(fx<.225f||fx>.775f||fabsf(fx-.5f)<.015f||fy<.33f||fy>.79f)c=v(.95f,.95f,.93f);else c=add(c,mul(v(.25f,.3f,.35f),ss(.4f,.6f,fx*.6f+fy*.7f)));}}else c=v(.55f,.55f,.56f);return c;}
 if(m==3){return v(.93f,.93f,.90f);}
 if(m==4){float a=fabsf(n.x)>.5f?l.z:l.x;return mul(v(.60f,.38f,.20f),.85f+.2f*vn(a*14,l.y*2));}
 if(m==5){V c=v(.86f,.90f,.93f);if(n.z>.5f){if(fabsf(l.y-.22f*h.y)<.012f)c=v(.35f,.38f,.42f);if(fabsf(l.x-h.x*.72f)<.022f&&fabsf(l.y-.22f*h.y)>.07f&&fabsf(l.y-.22f*h.y)<.36f)c=v(.42f,.45f,.5f);}return c;}
 if(m==6){V c=v(.93f,.87f,.72f);if(n.z>.5f){float a=l.x/h.x,b=l.y/h.y;if(fabsf(a)<.62f&&fabsf(b)<.45f)c=v(.80f,.12f,.10f);}return c;}
 if(m==7){float w=(l.y+h.y)*4.5f;V c=v(.98f,.80f,.40f);c=mul(c,.86f+.14f*ss(.05f,.18f,w-floorf(w)));if(n.z>.5f){float ax=fabsf(fabsf(l.x)-h.x*.52f);if(ax<h.x*.22f&&fabsf(l.y-.15f)<.42f){c=ax<h.x*.18f&&fabsf(l.y-.15f)<.35f&&fabsf(l.y-.15f)>.02f&&ax>.02f?v(.22f,.42f,.58f):v(.98f,.98f,.96f);}if(fabsf(l.x)<.36f&&l.y<.35f)c=fabsf(l.x)<.30f&&l.y<.29f?v(.70f,.20f,.16f):v(.98f,.98f,.96f);}return c;}
 return v(.8f,.8f,.8f);}
// 箱 cx cy cz hx hy hz 向きy 傾きz 模様 r g b
void boxes(const float*b,int n){for(int k=0;k<n;k++){const float*q=b+k*12;V p=v(q[0],q[1],q[2]),h=v(q[3],q[4],q[5]);float ca=cosf(q[6]),sa=sinf(q[6]),cz=cosf(q[7]),sz=sinf(q[7]);int m=q[8];
  V ax=v(ca*cz,sz,-sa*cz),ay=v(-ca*sz,cz,sa*sz),az=v(sa,0,ca);float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;int bad=0;for(int i=0;i<8;i++){V c=add(p,add(mul(ax,i&1?h.x:-h.x),add(mul(ay,i&2?h.y:-h.y),mul(az,i&4?h.z:-h.z))));float u,w,z;if(!proj(c,&u,&w,&z)){bad=1;continue;}x0=fminf(x0,u);x1=fmaxf(x1,u);y0=fminf(y0,w);y1=fmaxf(y1,w);}
  if(bad){if(x1<x0)continue;x0=0;y0=0;x1=W*S;y1=H*S;}
  V o=sub(E,p);V O=v(dot(o,ax),dot(o,ay),dot(o,az));int Y1=fminf(H*S-1,y1+1),X1=fminf(W*S-1,x1+1);
  for(int j=fmaxf(0,y0-1);j<=Y1;j++)for(int i=fmaxf(0,x0-1);i<=X1;i++){V d=ray(i+.5f,j+.5f);V D=v(dot(d,ax),dot(d,ay),dot(d,az));float t0=-1e9,t1=1e9;V N=v(0,0,0);
   for(int a=0;a<3;a++){float oo=a==0?O.x:a==1?O.y:O.z,dd=a==0?D.x:a==1?D.y:D.z,hh=a==0?h.x:a==1?h.y:h.z;if(fabsf(dd)<1e-7f)dd=1e-7f;float s=dd>0?-1:1;float ta=(s*hh-oo)/dd,tb=(-s*hh-oo)/dd;if(ta>t0){t0=ta;N=a==0?v(s,0,0):a==1?v(0,s,0):v(0,0,s);}if(tb<t1)t1=tb;}
   if(t0>t1||t0<.02f)continue;int id=j*W*S+i;float zz=t0*dot(d,F);if(zz>=Z[id])continue;V l=add(O,mul(D,t0));V c=m==0?v(q[9],q[10],q[11]):tex(m,l,N,h);V nw=add(add(mul(ax,N.x),mul(ay,N.y)),mul(az,N.z));V P=add(E,mul(d,t0));
   float ao=.72f+.28f*cl((l.y+h.y)/.5f);put(id,zz,haze(lit(c,nw,d,shadow(add(P,mul(nw,.07f)),1),ao,m==5?.5f:0,0),P));}}}
// 線 x0 y0 z0 x1 y1 z1 太さ r g b
void lines(const float*b,int n){for(int k=0;k<n;k++){const float*q=b+k*10;float u0,w0,z0,u1,w1,z1;if(!proj(v(q[0],q[1],q[2]),&u0,&w0,&z0)||!proj(v(q[3],q[4],q[5]),&u1,&w1,&z1))continue;V c=v(q[7],q[8],q[9]);float L=hypotf(u1-u0,w1-w0);int m=L+1;if(m>9000)continue;float al=1;
  for(int i=0;i<=m;i++){float t=(float)i/m,u=mixf(u0,u1,t),w=mixf(w0,w1,t),z=1/mixf(1/z0,1/z1,t);float r=q[6]/z*K;al=cl(r*2.f+.12f);if(r<.5f)r=.5f;int R=r+.5f;for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){if(R>1&&x*x+y*y>r*r+.3f)continue;int a=u+x,e=w+y;if(a<0||e<0||a>=W*S||e>=H*S)continue;int id=e*W*S+a;if(z>=Z[id])continue;
    float s=R>1?.75f+.45f*(-x*.5f-y*.8f)/R:1;V o=mul(c,s);if(al>=.99f)put(id,z,o);else{float f=al/(2*R+1);C[id*3]=mixf(C[id*3],o.x,f);C[id*3+1]=mixf(C[id*3+1],o.y,f);C[id*3+2]=mixf(C[id*3+2],o.z,f);}}}}}
// 絵（いつもカメラを向く板）
void board(const uint8_t*im,int iw,int ih,float px,float py,float pz,float hh,float rot,float sxs,float sys){V p=v(px,py,pz);float u,w,z;if(!proj(p,&u,&w,&z))return;float sc=hh/z*K/ih;float R=hypotf(iw*sxs,ih*sys)*sc*.55f+2;float c=cosf(rot),s=sinf(rot);
 for(int j=fmaxf(0,w-R);j<=w+R&&j<H*S;j++)for(int i=fmaxf(0,u-R);i<=u+R&&i<W*S;i++){float dx=(i+.5f-u)/sc,dy=(j+.5f-w)/sc;float x=(dx*c+dy*s)/sxs+iw*.5f-.5f,y=(-dx*s+dy*c)/sys+ih*.5f-.5f;if(x<0||y<0||x>=iw-1||y>=ih-1)continue;int id=j*W*S+i;if(z>=Z[id])continue;int a=x,b=y;float f=x-a,g=y-b;const uint8_t*q=im+(b*iw+a)*4;float o[4];for(int k=0;k<4;k++)o[k]=mixf(mixf(q[k],q[4+k],f),mixf(q[iw*4+k],q[iw*4+4+k],f),g)/255.f;if(o[3]<.02f)continue;
  for(int k=0;k<3;k++){float l=powf(o[k]/fmaxf(o[3],.01f),2.2f);C[id*3+k]=mixf(C[id*3+k],l*1.30f,o[3]);}if(o[3]>.5f)Z[id]=z;}}
static float tm(float x){x*=.74f;return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);}
void resolve(uint8_t*o){static uint8_t lut[4097];static float tl[4097];static int ok=0;if(!ok){for(int i=0;i<=4096;i++)tl[i]=cl(tm(i/1024.f));for(int i=0;i<=4096;i++)lut[i]=255*powf(cl(i/4096.f),1/2.2f)+.5f;ok=1;}
 float g=1.f/(S*S);for(int y=0;y<H;y++)for(int x=0;x<W;x++)for(int k=0;k<3;k++){float a=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++){float q=C[((y*S+j)*W*S+x*S+i)*3+k];a+=tl[q>=4.f?4096:(int)(q*1024.f)];};o[(y*W+x)*3+k]=lut[(int)(cl(a*g)*4096)];}}
void pack(float*p,int n,int it){ // 風船を玉のように詰める
 float r=.14f,cs=.30f,R=r*cbrtf(n/.60f)*1.02f;int G=(int)(2*(R+1)/cs)+3;int*hd=malloc(sizeof(int)*G*G*G),*nx=malloc(sizeof(int)*n);
 for(int a=0;a<it;a++){for(int i=0;i<G*G*G;i++)hd[i]=-1;for(int i=0;i<n;i++){int x=(p[i*3]+R+1)/cs,y=(p[i*3+1]+R+1)/cs,z=(p[i*3+2]+R+1)/cs;x=x<1?1:x>G-2?G-2:x;y=y<1?1:y>G-2?G-2:y;z=z<1?1:z>G-2?G-2:z;int c=(x*G+y)*G+z;nx[i]=hd[c];hd[c]=i;}
  for(int i=0;i<n;i++){int x=(p[i*3]+R+1)/cs,y=(p[i*3+1]+R+1)/cs,z=(p[i*3+2]+R+1)/cs;x=x<1?1:x>G-2?G-2:x;y=y<1?1:y>G-2?G-2:y;z=z<1?1:z>G-2?G-2:z;
   for(int A=-1;A<2;A++)for(int B=-1;B<2;B++)for(int D=-1;D<2;D++)for(int j=hd[((x+A)*G+y+B)*G+z+D];j>=0;j=nx[j])if(j!=i){float dx=p[i*3]-p[j*3],dy=p[i*3+1]-p[j*3+1],dz=p[i*3+2]-p[j*3+2];float d=sqrtf(dx*dx+dy*dy+dz*dz)+1e-6f;if(d<2*r){float k=(2*r-d)*.42f/d;p[i*3]+=dx*k;p[i*3+1]+=dy*k;p[i*3+2]+=dz*k;p[j*3]-=dx*k;p[j*3+1]-=dy*k;p[j*3+2]-=dz*k;}}
   float l=sqrtf(p[i*3]*p[i*3]+p[i*3+1]*p[i*3+1]+p[i*3+2]*p[i*3+2]);float k=1-.0025f;if(l>R)k=R/l;p[i*3]*=k;p[i*3+1]*=k;p[i*3+2]*=k;}}
 free(hd);free(nx);}
