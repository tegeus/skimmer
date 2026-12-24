R=[(" if(s>=-swl-150.0&&s<=150.0){\n  float hh=xl<c?ht:hi;float ax=abs(xl-c);"," if(s>=-swl-900.0&&s<=900.0){\n  float hh=xl<c?ht:hi;float so=max(s,0.0)+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));"),
("*smoothstep(150.0,-50.0,s);if(tg<-1.0)",";if(tg<-1.0)"),
("float ed=(xl<c?(c-ht)-xl:xl-(c+hi))*Wb;","float ed=(ax-hh)*Wb;"),
("*dry*smoothstep(150.0,-50.0,s);","*dry*saturate(1.0-so/150.0);"),
("if(nn-hn0>0.613*cs*dg&&sn.g>0.3&&","if(nn-hn0>0.613*cs&&sn.g>0.55&&"),
("<0.4*scd*(i>=4?0.7:1.0))Fs=","<0.4*scd*(i>=4?0.5:1.0))Fs="),
("Fs*saturate((lob-0.25)*4.0)","Fs*saturate((lob-0.15)*2.5)"),
("float dmax=lerp(35.0,150.0,kb)*sqrt(pc)*mv;","float dmax=lerp(35.0,150.0,kb*kb)*sqrt(pc)*mv;")]
NEAR=[("float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*wsim);","float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.35*wsim);"),
("c*=lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g)*(1.0-wsim));","c*=lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3)*(1.0-wsim));")]
WPO=[("float z=g<-820.0?min(g+s,max(g,-832.0)):g+s;","float z=g<-820.0?min(g+s,max(g,-832.0)):max(g+s,min(g,-812.0));")]
FAR=[("return c*lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g));","return c*lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3));")]
TRK=[("float2 o4[4]={float2(50,50),float2(-50,50),float2(50,-50),float2(-50,-50)};","float2 o4[4]={float2(100,100),float2(-100,100),float2(100,-100),float2(-100,-100)};")]
def ap(c,R):
    for a,b in R:
        assert c.count(a)==1,a;c=c.replace(a,b)
    return c
