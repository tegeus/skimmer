COMMON="""
float s1=D.x;float s2=D.y;float s3=E.y;
float on=step(frac(s2*7.77+s1*3.3),0.58);
float2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);
float sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;
float L=s1<0.75?0.3:0.7;float a=frac(T/L+s3)*L;
float sv=saturate((V-3000.0)/27000.0);
float amt=on*saturate((WD-5.0)/40.0)*saturate(DRY)*saturate((V-2500.0)/12000.0);
float h4=frac(sin(s1*71.3+s3*19.7)*43758.5);float h5=frac(sin(s2*37.1+s3*91.3)*24634.6);
float vz0=lerp(4500.0,20000.0,sv*sv*(3.0-2.0*sv))*(0.5+1.0*s2*s2);
float c=6.0+3.0*h5;float ex=exp(-c*a);float e=1.0-ex;
float2 vh0=0.35*vel+r*sd*vz0*(0.01+0.04*h4)+f*(h5-0.5)*400.0;
"""
WPO=COMMON+"""
float2 hor=-vel*a+vh0*e/c+f*(h4-0.5)*1000.0+r*sd*(h5-0.3)*350.0;
float z=(vz0+980.0/c)*e/c-980.0*a/c;
float3 C=float3(WX,WY,WZ+max(WD,0.0))+float3(hor,max(z,20.0));
float3 vw=float3(vh0*ex-vel,(vz0+980.0/c)*ex-980.0/c);
float young=saturate(1.0-a/0.2);
float dc=length(C-CP);
float sz=lerp(150.0,650.0,saturate(a/0.4))*(0.6+0.8*frac(s1*7.3+s2*3.1))*(0.6+0.4*sv)*step(0.001,amt)*lerp(0.35,1.0,saturate((dc-1500.0)/3500.0));
float3 d=(C-CP)/max(dc,1.0);
float3 sp=P-CP;float ss=max(dot(sp,sp),1.0);float tr=dot(C-CP,sp)/ss;float tl=saturate(tr);float pd=length(C-CP-sp*tl);
sz*=lerp(1.0,smoothstep(200.0+800.0*tl,500.0+1300.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));
float3 ax=vw-d*dot(vw,d);ax=length(ax)>1.0?normalize(ax):normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));
float3 ay=normalize(cross(ax,d));
float2 q=U-0.5;
float3 X=C+(q.x*ax*(1.0+1.2*young)+q.y*ay)*sz;
return X-W0;
"""
CARD=COMMON+"""
float lf=saturate(a/0.08)*(1.0-saturate((a/L-0.45)/0.55));
float ground=saturate((a-0.03)/0.14);
return amt*lf*lerp(0.6,0.2,saturate(a/0.5))*lerp(0.2,1.0,ground);
"""
TUV="""
float s1=D.x;float s2=D.y;float k=floor(frac(s1*17.3+s2*5.1)*4.0);
float2 uv=U;if(frac(s2*9.1)>0.5)uv.x=1.0-uv.x;
return (uv+float2(fmod(k,2.0),floor(k*0.5)))*0.5;
"""
COL="""
float s1=D.x;float s2=D.y;return lerp(float3(0.70,0.57,0.42),float3(0.82,0.69,0.53),s1)*(0.92+0.16*s2);
"""

SUNE="""
float fs=pow(saturate(-dot(CV,LS)),3.0);
return ALB*(K0+K1*fs);
"""
