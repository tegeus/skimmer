COMMON="""
float s1=D.x;float s2=D.y;float s3=E.y;
float2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);
float sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;
float L=s1<0.6?0.45:1.3;float a=frac(T/L+s3)*L;
float sv=saturate((V-1500.0)/30000.0);
float amt=saturate((WD-5.0)/40.0)*saturate(DRY)*saturate((V-1500.0)/6000.0);
"""
WPO=COMMON+"""
float vz0=lerp(6000.0,15000.0,sv)*(0.55+0.9*s2*s2);
float c=6.0+2.0*frac(s1*5.37+s3*2.11);
float e=1.0-exp(-c*a);
float h4=frac(sin(s1*71.3+s3*19.7)*43758.5);
float2 hor=-vel*a+(0.35*vel+r*sd*vz0*(0.04+0.16*h4)+f*(s2-0.5)*900.0)*e/c;
float z=(vz0+980.0/c)*e/c-980.0*a/c;
float3 C=float3(WX,WY,WZ+max(WD,0.0))+float3(hor,max(z,30.0));
float sz=lerp(300.0,900.0,saturate(a/0.6))*(0.7+0.6*frac(s1*7.3+s2*3.1))*step(0.001,amt);
float3 d=normalize(C-CP);float3 rr=normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));float3 up=cross(rr,d);
float ang=s2*6.2832;float2 cs=float2(cos(ang),sin(ang));float2 q=U-0.5;q=float2(q.x*cs.x-q.y*cs.y,q.x*cs.y+q.y*cs.x);
float3 X=C+(q.x*rr+q.y*up)*sz;
return X-W0;
"""
OPA=COMMON+"""
float lf=saturate(a/0.04)*(1.0-saturate((a/L-0.55)/0.45));
float2 q=U-0.5;float rd=length(q)*2.0;
float n=frac(sin(dot(floor(U*5.0)+s1*17.0,float2(12.9898,78.233)))*43758.55);
float disc=saturate(1.0-rd);disc=disc*disc*(0.6+0.4*n);
return amt*lf*disc*lerp(0.6,0.25,saturate(a/0.8));
"""
COL="""
float s1=D.x;return lerp(float3(0.70,0.57,0.42),float3(0.80,0.67,0.51),s1);
"""
