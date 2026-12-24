VN2='\n#define VH2(c) frac(sin(dot(c,float2(127.1,311.7)))*43758.5453)\n#define VN2(p) lerp(lerp(VH2(floor(p)),VH2(floor(p)+float2(1,0)),smoothstep(0.0,1.0,frac(p).x)),lerp(VH2(floor(p)+float2(0,1)),VH2(floor(p)+float2(1,1)),smoothstep(0.0,1.0,frac(p).x)),smoothstep(0.0,1.0,frac(p).y))\n'
R=[("float W=25600.0;float cs=25.0;","float W=25600.0;float cs=25.0;float SLD=0.0;"),
(" float nz=sin(q.x*0.031+sin(q.y*0.027)*2.0)*sin(q.y*0.043+q.x*0.019);",VN2+" float nz=(VN2(q/800.0)+0.5*VN2(q/330.0+float2(5.1,2.3)))/0.75-1.0;"),
(" if(s>=-swl-900.0&&s<=900.0){"," float en=RD(Ap+nI*c*Wb).r<-0.3*dmax?1.0:0.0;float dmq=1.0-smoothstep(-800.0,-550.0,hn0);\n if(s>=-swl-900.0&&s<=900.0){"),
("float so=max(s,0.0)+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));","float so=max(s,0.0)/2.2+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));"),
("tg=max(tg,-0.55*(hh-ax)*Wb*(1.0+0.03*nz))*smoothstep(150.0,-50.0,s);if(tg<-1.0)","tg=max(tg,-lerp(0.62,0.9,dmq)*(hh-ax)*Wb*(1.0+0.03*nz))*lerp(saturate((s+swl)/swl),1.0,en);if(tg<-1.0)"),
("lerp(max(Te,hn0-nn),Td,fd)","lerp(max(Te,hn0-nn),max(Td,hn0-nn),fd)"),
("lerp(max(Te,nn-hn0),Td,fd)","lerp(max(Te,nn-hn0),max(Td,nn-hn0),fd)"),
("(1.0-0.92*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))))","(1.0-0.5*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))))"),
("float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg;","float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg*(1.0+0.45*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))));"),
("if(nn-hn0>0.613*cs&&sn.g>0.55&&","if(SLD>0.5&&nn-hn0>0.613*cs&&sn.g>0.55&&")]
def ap(c,R):
    for a,b in R:
        if b in c and a not in c:continue
        assert c.count(a)==1,a;c=c.replace(a,b)
    return c
R+=[("float3 s0=RD(q);float D=s0.r;float F=s0.g;","float3 s0=RD(q);float D=s0.r;float F=s0.g;float Dc=1e9;float Db=-1e9;"),
("if(tg<-1.0){if(D>tg)D=tg;F=max(F,saturate(-tg/30.0));}","if(tg<-1.0){Dc=min(Dc,tg);F=max(F,saturate(-tg/30.0));}"),
("if(h>0.0&&D>-10.0){D=max(D,h);F=max(F,0.5*bb);}","if(h>0.0&&D>-10.0){Db=max(Db,h);F=max(F,0.5*bb);}"),
("if(de<ew){float tg=-dep*smoothstep(ew,ew*0.3,de);if(D>tg)D=tg;","if(de<ew){float tg=-dep*smoothstep(ew,ew*0.3,de);Dc=min(Dc,tg);"),
("D=clamp(D-oS+iS,-320.0,160.0);","D=clamp(D-oS+iS,-320.0,160.0);D=min(D,Dc);if(D>-10.0)D=max(D,Db);")]
A1="float en=RD(Ap+nI*c*Wb).r<-0.3*dmax?1.0:0.0;"
B1="float s=dot(dxy,u);float l=dot(dxy,nI);"
B2=B1+"float dpv=-RD(Ap+nI*lerp(0.32,0.5,kb)*Wb).r;float en=dpv>0.3*dmax?1.0:0.0;float uu=saturate((s+swl)/swl);float kk=lerp(1.0,lerp(clamp(dpv/max(dmax,1.0),0.3,2.5),1.0,uu),en);dmax*=kk;Wb*=sqrt(kk);"
R=[(a,b.replace(A1,"").replace("*lerp(saturate((s+swl)/swl),1.0,en);","*lerp(uu,1.0,en);")) for a,b in R]+[(B1,B2)]
