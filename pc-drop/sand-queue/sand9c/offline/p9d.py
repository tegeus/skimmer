VN='#define VH(c) frac(sin(dot(c,float2(127.1,311.7)))*43758.5453)\n#define VN(p) lerp(lerp(VH(floor(p)),VH(floor(p)+float2(1,0)),smoothstep(0.0,1.0,frac(p).x)),lerp(VH(floor(p)+float2(0,1)),VH(floor(p)+float2(1,1)),smoothstep(0.0,1.0,frac(p).x)),smoothstep(0.0,1.0,frac(p).y))\n'
R=[("tg=max(tg,-0.62*(hh-ax)*Wb*(1.0+0.03*nz));","tg=max(tg,-0.55*(hh-ax)*Wb*(1.0+0.03*nz));"),
("0.62*max(bw2-ed,0.0)","0.55*max(bw2-ed,0.0)"),
("F=max(F,0.6*e);","F=max(F,0.5*e);"),
("Fs*saturate((lob-0.15)*2.5)","Fs"),
("F=max(F*pow(0.99,scd),","F=max(F*pow(0.993,scd),"),
("float bl=bk0*(1.0-smoothstep(900.0,1600.0,length(mq-BC)));","float bl=bk0*(1.0-smoothstep(500.0,1100.0,length(mq-BC)))*saturate((VN(mq/300.0+float2(2.2,9.1))-0.45)*4.0);"),
("if(hl<0.4*scd)Fl=max(Fl,sn.g*0.9);","if(hl<0.2*scd)Fl=max(Fl,sn.g*0.8);"),
("float fd=smoothstep(0.25,0.6,max(Fh,bl))","float fd=smoothstep(0.45,0.75,max(Fh,bl))"),
("float2 o8[8]=",VN+"float2 o8[8]="),
("float vn=frac(sin(dot(floor(mid/12.0),float2(269.5,183.3)))*43758.5453);","float vn=VN(mq/150.0+float2(3.1,7.7));"),
("float Wb=lerp(620.0,320.0,kb)*","float Wb=lerp(450.0,600.0,kb)*"),
("float bw2=max(220.0,sqrt(As/0.11));","float bw2=max(260.0,sqrt(As/0.07));"),
("if(nn-hn0>0.613*cs&&sn.g>0.55&&","if(nn-hn0>0.613*cs&&sn.g>0.55&&(sn.r>-5.0||VN(z/350.0+float2(11.3,4.9))>0.5)&&"),
("<0.4*scd*(i>=4?0.5:1.0))Fs=max(Fs,sn.g*0.995);","<0.55*scd*lerp(0.45,1.35,VN(z/520.0+float2(8.7,3.3)))*(i>=4?0.45:1.0))Fs=max(Fs,sn.g*lerp(0.988,0.997,VN(z/420.0+float2(5.3,1.7)))*(i>=4?0.975:1.0));")]
NEAR=[("float m=smoothstep(0.0,0.45,abs(s.b))*inn;","float m=smoothstep(0.03,0.6,abs(s.b))*inn;"),
("float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.35*wsim);","float dmp=1.0-smoothstep(-800.0,-550.0,WP.z);float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.35*wsim);c*=lerp(float3(1,1,1),float3(0.62,0.58,0.53),saturate(-s.r/25.0)*dmp*inn);"),
("c*=lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3)*(1.0-wsim));","c*=lerp(float3(1,1,1),float3(0.60,0.54,0.48),saturate(tk.g*1.5)*(1.0-wsim));")]
WPO=[("max(g+s,min(g,-812.0))","max(g+s,min(g,-800.0))")]
FAR=[("return c*lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3));","return c*lerp(float3(1,1,1),float3(0.60,0.54,0.48),saturate(tk.g*1.5));")]
def ap(c,R):
    for a,b in R:
        assert c.count(a)==1,a;c=c.replace(a,b)
    return c
NRM=[("nw=normalize(lerp(nw,ng,0.85*m));nw=normalize(nw+float3(-gx*kr,-gy*kr,0));","nw=normalize(lerp(nw,ng,0.6*m));nw=normalize(nw+float3(-gx,-gy,0)*kr*saturate(nw.z));"),
("float3 n2=normalize(lerp(nb,ng,0.85*m));return normalize(n2+float3(-gx*kr,-gy*kr,0));","float3 n2=normalize(lerp(nb,ng,0.6*m));return normalize(n2+float3(-gx,-gy,0)*kr*saturate(n2.z));"),
("float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;","float m=smoothstep(0.03,0.6,abs(SD(q).b))*inn;")]
