import g3
HEAD=g3.HEAD.replace("float fw=FWEXPR;","float fw=FWEXPR;float fwg=FWGEXPR;")
PEB="""float cl=0.55*SFV(WP.xy+float2(37.0,11.0),240.0)+0.3*SFV(WP.xy+float2(5.0,71.0),700.0)+0.15*SFV(WP.xy,90.0);
float tC=vi>2.5?0.0:1.0;
float gs=smoothstep(0.03,0.3,m.r);
float thA=saturate(gs*(0.4+0.45*smoothstep(0.1,0.7,m.r))*lerp(0.55+0.7*cl,0.85+0.3*cl,tC));float thB=thA*0.45;
float S0=vi>2.5?1.0:1.25;
float lodA=log2(max(fwg,1e-4)*1024.0/(200.0*S0));
float df=1.0-smoothstep(2.8,5.0,lodA);
float aF=0.8*pow(thA,1.1)+0.35*pow(thB,1.1);
float stone=0.0;float2 tl=float2(0,0);float3 scol=float3(0,0,0);float sr=0.85;
if(gs>0.001&&df>0.01){
 float2 u1=WP.xy/(200.0*S0);float2 u2=float2(0.799*WP.x-0.602*WP.y,0.602*WP.x+0.799*WP.y)/(143.0*S0)+float2(0.31,0.17);
 float la=clamp(lodA-0.5,0.0,3.0);float lb=clamp(lodA+0.485-0.5,0.0,3.0);
 float4 a=Texture2DSampleLevel(Pb,PbSampler,u1,la);float4 b=Texture2DSampleLevel(Pb,PbSampler,u2,lb);
 float va=saturate((thA-a.a)*16.0)*saturate((a.b-0.02)*25.0);float vb=saturate((thB-b.a)*16.0)*saturate((b.b-0.02)*25.0);
 float2 SGN=float2(1.0,-1.0);float2 ta=a.rg*2.0-1.0;float2 tb=b.rg*2.0-1.0;tb=float2(0.799*tb.x+0.602*tb.y,-0.602*tb.x+0.799*tb.y);
 bool ub=vb*b.b>va*a.b;float v=ub?vb:va;float rk=ub?b.a:a.a;float h=ub?b.b:a.b;tl=(ub?tb:ta)*v*v*v*SGN;
 float t=frac(rk*13.7+0.11);float j=frac(rk*71.3);
 float3 c0=t<0.4?float3(0.085,0.064,0.048):(t<0.65?float3(0.15,0.082,0.048):(t<0.85?float3(0.12,0.11,0.1):float3(0.19,0.135,0.09)));
 c0*=1.12+0.5*j;float gl=step(0.8,j)*0.5;
 scol=lerp(c0,float3(0.3,0.22,0.15),gl);stone=saturate(v*1.6);sr=t<0.4?0.82:0.88;
}
"""
MIXT="""if(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);
if(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);
if(ON>3.5&&ON<4.5)return float4(stone,m.r,thA,1.0);
if(gr+sl+gs<0.001)return float4(Cb,Rb);
float3 sand=lerp(Cb,Cb*0.9,gr);
float3 far=lerp(sand,float3(0.125,0.09,0.066),aF);
float3 near=lerp(sand,scol,stone);
float3 c=lerp(far,near,df);float rr=lerp(Rb,lerp(lerp(0.88,0.8,aF),lerp(0.88,sr,stone),df),max(gr,gs));
"""+g3.MIXT[g3.MIXT.index("float2 q2="):]
NRMT="""float3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=tl*0.55*df;
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
float3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"""
FWG="sqrt(max(length(ddx(WP.xy)),0.0001)*max(length(ddy(WP.xy)),0.0001))"
MIX=(HEAD+PEB+MIXT).replace("FWEXPR",g3.FW).replace("FWGEXPR",FWG)
NRM=(HEAD+PEB+NRMT).replace("FWEXPR",g3.FW).replace("FWGEXPR",FWG)
