import g3,g4 as _g4
HEAD=g3.HEAD
PEB="""float cl=0.55*SFV(WP.xy+float2(37.0,11.0),240.0)+0.3*SFV(WP.xy+float2(5.0,71.0),700.0)+0.15*SFV(WP.xy,90.0);
float tC=vi>2.5?0.0:1.0;
float gs=smoothstep(0.03,0.3,m.r);float cov=saturate((0.55+0.45*smoothstep(0.1,0.5,m.r))*lerp(0.45+0.8*cl,0.8+0.3*cl,tC))*gs;
float S0=vi>2.5?1.0:0.5;
float df=1.0-smoothstep(3.0*S0,12.0*S0,fw);
float stone=0.0;float2 tl=float2(0,0);float3 scol=float3(0,0,0);float sr=0.85;
if(gs>0.001&&df>0.01){
 float2 u1=WP.xy/(200.0*S0);float2 u2=float2(0.799*WP.x-0.602*WP.y,0.602*WP.x+0.799*WP.y)/(143.0*S0)+float2(0.31,0.17);
 float4 a=Texture2DSample(Pb,PbSampler,u1);float4 b=Texture2DSample(Pb,PbSampler,u2);
 float fk=1.0+0.35*saturate(fw/(4.0*S0));float va=saturate((cov*0.85*fk-a.a)*14.0)*saturate(a.b*40.0);float vb=saturate((cov*0.45*fk-b.a)*14.0)*saturate(b.b*40.0);
 float2 ta=a.rg*2.0-1.0;float2 tb=b.rg*2.0-1.0;tb=float2(0.799*tb.x+0.602*tb.y,-0.602*tb.x+0.799*tb.y);
 bool ub=vb*b.b>va*a.b;float v=ub?vb:va;float rk=ub?b.a:a.a;float h=ub?b.b:a.b;tl=(ub?tb:ta)*v;
 float t=frac(rk*13.7+0.11);float j=frac(rk*71.3);
 float3 c0=t<0.4?float3(0.06,0.045,0.033):(t<0.65?float3(0.15,0.082,0.048):(t<0.85?float3(0.21,0.15,0.1):float3(0.13,0.12,0.108)));
 c0*=0.8+0.4*j;float gl=1.0-saturate(h*12.0);
 scol=lerp(c0,float3(0.27,0.195,0.125),0.55*gl);stone=v;sr=t<0.3?0.72:0.82;
}
"""
MIXT="""if(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);
if(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);
if(ON>3.5&&ON<4.5)return float4(stone,m.r,cov,1.0);
if(gr+sl+gs<0.001)return float4(Cb,Rb);
float3 base=lerp(Cb*0.85,float3(0.24,0.17,0.11),0.45);
float3 avg=lerp(base,float3(0.11,0.078,0.055),0.6*cov);
float3 c=lerp(Cb,lerp(Cb,avg,1.0-0.6*df),max(gr,0.5*gs));float rr=lerp(Rb,0.86,gr);
c=lerp(c,scol,stone*df);rr=lerp(rr,sr,stone*df);
"""+g3.MIXT[g3.MIXT.index("float2 q2="):]
NRMT="""float3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=tl*0.9*df;
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
float3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"""
OLD4=(_g4.MIX,_g4.NRM)
MIX=(HEAD+PEB+MIXT).replace("FWEXPR",g3.FW)
NRM=(HEAD+PEB+NRMT).replace("FWEXPR",g3.FW)
