import p9
R=[("float xl=l/(Wb*(1.0+0.08*nz));","float xl=l/(Wb*(1.0+0.04*nz));"),(" float Wb=lerp(620.0,320.0,kb)*(0.6+0.4*pc)*mv;float dmax=lerp(95.0,150.0,kb)*sqrt(pc)*mv;",
    " float Wb=lerp(620.0,320.0,kb)*(0.6+0.4*pc)*mv;float dmax=lerp(35.0,150.0,kb)*sqrt(pc)*mv;"),
("float c=lerp(0.32,0.5,kb);float ex=lerp(4.0,1.15,kb);float ht=0.5*lerp(0.6,1.0,kb);float hi=0.5*lerp(1.3,1.0,kb);",
 "float c=lerp(0.32,0.5,kb);float ex=lerp(2.5,1.15,kb);float ht=0.5*lerp(0.6,1.0,kb);float hi=0.5*lerp(1.3,1.0,kb);float xt=0.8*dmax/(0.62*Wb);float Ac=dmax*Wb*(ht+hi+2.0*xt)*0.55*BK*lerp(0.9,0.45,saturate(V/10000.0));ht+=xt;hi+=xt;"),
("if(ax<hh){float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))*(1.0+0.12*nz)*dry;",
 "if(ax<hh){float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))*(1.0+0.05*nz)*dry;tg=max(tg,-0.62*(hh-ax)*Wb*(1.0+0.03*nz))*smoothstep(150.0,-50.0,s);"),
("float bw2=lerp(150.0,120.0,kb)+0.5*dmax;","float As=Ac*(xl<c?0.73:0.27);float bw2=max(220.0,sqrt(As/0.11));"),
("float h=min(0.4*dmax*bb*(xl<c?1.3:0.8)*(0.75+0.25*nz),120.0)*dry;",
 "float h=min(min(As/(0.5*bw2)*bb*(0.9+0.1*nz),min(0.7*dmax,160.0)),0.62*max(bw2-ed,0.0))*dry*smoothstep(150.0,-50.0,s);"),
("float dg=i>=4?1.41421:1.0;float kw=i>=4?0.5:0.75;","float dg=i>=4?1.41421:1.0;float kw=i>=4?0.65:0.75;"),
(" float hl=frac(sin(dot(mid*1.3+tb*0.71,float2(91.7,47.3)))*43758.5453);"," float hl=frac(sin(dot(mid*1.3+tq*0.71,float2(91.7,47.3)))*43758.5453);"),("if(hl<0.25*scd)Fl=max(Fl,sn.g*0.85);","if(hl<0.4*scd)Fl=max(Fl,sn.g*0.9);if(nn-hn0>0.613*cs*dg&&sn.g>0.3&&frac(sin(dot(mid*0.7+tq*1.13,float2(17.3,61.9)))*43758.5453)<0.4*scd*(i>=4?0.7:1.0))Fs=max(Fs,sn.g*0.995);"),
("float Fl=0.0;","float Fl=0.0;float Fs=0.0;float tq=floor(T*120.0)+UP*0.37;"),
("float fl=Bd/scd;","float fl=Bd/scd;fl=max(fl,Fs*3.0);"),
("max(min(saturate(iS/scd*0.6*(0.15+1.7*lob)),Fin*0.98),Fl));","max(max(min(saturate(iS/scd*0.6*(0.15+1.7*lob)),Fin*0.98),Fl),Fs*saturate((lob-0.25)*4.0)));")]
def patch(c,bk=1.0):
    c=p9.patch(c)
    for a,b in R:
        assert c.count(a)==1,a;c=c.replace(a,b)
    return c.replace("*BK*","*%.3f*"%bk)
