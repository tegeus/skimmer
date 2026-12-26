COMMON="""
float s1=D.x;float s2=D.y;float s3=E.y;
float2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);
float sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;
float L=s1<0.65?0.35:0.9;float a=frac(T/L+s3)*L;
float sv=saturate((V-3000.0)/27000.0);
float amt=saturate((WD-5.0)/40.0)*saturate(DRY)*saturate((V-2500.0)/12000.0);
float h4=frac(sin(s1*71.3+s3*19.7)*43758.5);float h5=frac(sin(s2*37.1+s3*91.3)*24634.6);
float vz0=lerp(4500.0,16000.0,sv*sv*(3.0-2.0*sv))*(0.45+1.1*s2*s2);
float c=6.0+3.0*h5;float ex=exp(-c*a);float e=1.0-ex;
float2 vh0=0.35*vel+r*sd*vz0*(0.02+0.07*h4)+f*(h5-0.5)*500.0;
"""
WPO=COMMON+"""
float2 hor=-vel*a+vh0*e/c;
float z=(vz0+980.0/c)*e/c-980.0*a/c;
float3 C=float3(WX,WY,WZ+max(WD,0.0))+float3(hor,max(z,20.0));
float3 vw=float3(vh0*ex-vel,(vz0+980.0/c)*ex-980.0/c);
float young=saturate(1.0-a/0.25);
float sz=lerp(120.0,700.0,saturate(a/0.5))*(0.6+0.8*frac(s1*7.3+s2*3.1))*(0.6+0.4*sv)*step(0.001,amt);
float3 d=normalize(C-CP);
float3 ax=vw-d*dot(vw,d);ax=length(ax)>1.0?normalize(ax):normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));
float3 ay=normalize(cross(ax,d));
float2 q=U-0.5;
float3 X=C+(q.x*ax*(1.0+1.8*young)+q.y*ay)*sz;
return X-W0;
"""
CARD=COMMON+"""
float lf=saturate(a/0.06)*(1.0-saturate((a/L-0.45)/0.55));
float ground=saturate((a-0.02)/0.12);
return amt*lf*lerp(0.55,0.16,saturate(a/0.6))*lerp(0.2,1.0,ground);
"""
SHAPE="""
float2 q=U-0.5;
float s1=D.x;float s2=D.y;float s3=E.y;
float2 o1=float2(frac(s1*13.7)-0.5,frac(s2*7.9)-0.5)*0.36;float2 o2=float2(frac(s2*5.3)-0.5,frac(s3*11.1)-0.5)*0.36;float2 o3=float2(frac(s3*3.7)-0.5,frac(s1*9.4)-0.5)*0.36;
float b=exp(-dot(q-o1,q-o1)*40.0)+0.8*exp(-dot(q-o2,q-o2)*60.0)+0.6*exp(-dot(q-o3,q-o3)*90.0);
float g=frac(sin(dot(floor(U*22.0)+s1*31.0,float2(12.9898,78.233)))*43758.55);
float edge=saturate(1.0-2.0*length(q));
return saturate(b)*(0.55+0.45*g)*sqrt(edge);
"""
COL="""
float s1=D.x;return lerp(float3(0.66,0.53,0.39),float3(0.80,0.67,0.51),s1);
"""
NRM="""
float2 q=(U-0.5)*2.0;float rr2=saturate(dot(q,q));
float3 d=-C;float3 ax=normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,d));
float3 n=normalize(q.x*ax+q.y*ay-d*sqrt(1.0-rr2));
return normalize(lerp(float3(0,0,1),n,0.4));
"""
