HEAD="""float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;
int ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));
const int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};
float vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];
float2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);
float gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);
#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)
#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))
float nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);
float fw=FWEXPR;
"""
STONES="""float cl=0.55*SFV(WP.xy+float2(37.0,11.0),240.0)+0.3*SFV(WP.xy+float2(5.0,71.0),700.0)+0.15*SFV(WP.xy,90.0);
float bare=smoothstep(0.16,0.4,cl);
float cov=saturate(smoothstep(0.15,0.9,m.r)*bare*(0.6+0.9*cl));
float S0=vi>2.5?1.0:0.45;
float sh=0.0;float2 sn=float2(0,0);float3 scol=float3(0,0,0);float ao=0.0;float stone=0.0;float df=0.0;float sr=0.6;
if(gr>0.001){
[unroll] for(int o=0;o<3;o++){
 float s=S0*(o==0?7.0:(o==1?22.0:60.0));
 float dfo=1.0-smoothstep(s*0.18,s*0.7,fw);
 df=max(df,dfo*(o==1?1.0:0.6));
 if(dfo>0.01){
 float dens=o==0?(0.35+0.6*cov):(o==1?(0.12+0.85*cov):(0.02+0.4*cov*cl));
 float2 q=WP.xy/s+float2(o*17.3,o*5.1);float2 ip=floor(q);float2 fp=q-ip;
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
  float2 g=float2(i,j);float2 c=ip+g;
  float4 k=frac(sin(float4(dot(c,float2(127.1,311.7)),dot(c,float2(269.5,183.3)),dot(c,float2(419.2,371.9)),dot(c,float2(97.3,157.1)))+o*3.7)*43758.5453);
  float k5=frac(k.x*71.3+k.w*13.1);
  if(k5<dens){
   float2 r=g+0.2+0.6*k.xy-fp;float an=k.z*6.2832;float ca=cos(an);float sa=sin(an);
   float2 rr=float2(ca*r.x+sa*r.y,-sa*r.x+ca*r.y);
   float rad=lerp(0.16,o==2?0.3:0.42,k.w*k.w);float asp=lerp(1.0,1.6,frac(k.z*37.1));
   float2 e=rr/float2(rad*asp,rad);float d=length(e);
   if(d<1.0){float h=sqrt(1.0-d*d)*rad*s*0.55+o*0.01;
    if(h>sh){sh=h;float2 tl=e/float2(rad*asp,rad)/max(sqrt(1.0-d*d),0.25)*0.35;sn=float2(ca*tl.x-sa*tl.y,sa*tl.x+ca*tl.y)*dfo;
     float t=frac(k.w*53.7+k.x*7.3);
     float3 c0=t<0.35?float3(0.045,0.032,0.024):(t<0.6?float3(0.15,0.075,0.04):(t<0.85?float3(0.24,0.17,0.11):float3(0.12,0.11,0.10)));
     scol=c0*(0.75+0.5*frac(k.y*91.3))*(o==0?1.35:1.0);stone=dfo;sr=t<0.35?0.45:0.7;}}
   else ao=max(ao,(1.0-smoothstep(1.0,1.45,d))*dfo*(0.35+0.15*o));
  }}
 }}
}
"""
MIXT="""if(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);
if(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);
if(ON>3.5&&ON<4.5)return float4(stone,cov,ao,1.0);
if(gr+sl<0.001)return float4(Cb,Rb);
float3 mx=lerp(Cb*0.85,float3(0.24,0.17,0.11),0.45)*(1.0-0.4*ao);
float3 avg=lerp(lerp(Cb*0.85,float3(0.24,0.17,0.11),0.45),float3(0.11,0.075,0.052),0.55*cov);
float3 det=lerp(mx,scol,stone);
float3 gc=lerp(avg,det,df);float grr=lerp(0.85,lerp(0.88,sr,stone),df);
float3 c=lerp(Cb,gc,gr);float rr=lerp(Rb,grr,gr);
float2 q2=WP.xy/70.0;float2 i2=floor(q2);float2 f2=q2-i2;float e1=8.0;float e2=8.0;
for(int jj=-1;jj<=1;jj++)for(int ii=-1;ii<=1;ii++){float2 g=float2(ii,jj);float2 h=frac(sin(float2(dot(i2+g,float2(127.1,311.7)),dot(i2+g,float2(269.5,183.3))))*43758.5453);float d=length(g+h-f2);if(d<e1){e2=e1;e1=d;}else if(d<e2)e2=d;}
float fw2=fw/70.0;float ck=(1.0-smoothstep(0.02,0.05+fw2,e2-e1))*(1.0-smoothstep(0.02,0.15,fw2));
float3 st=float3(0.50,0.44,0.35)*(0.92+0.08*sin(e1*9.0))*(0.9+0.2*nz);
st=lerp(st,float3(0.10,0.085,0.07),ck*0.85);
c=lerp(c,st,sl);rr=lerp(rr,0.95,sl);
return float4(c,rr);"""
NRMT="""float3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=-sn*gr;
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
float3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"""
FW="max(length(ddx(WP.xy)),length(ddy(WP.xy)))"
MIX=(HEAD+STONES+MIXT).replace("FWEXPR",FW)
NRM=(HEAD+STONES+NRMT).replace("FWEXPR",FW)
