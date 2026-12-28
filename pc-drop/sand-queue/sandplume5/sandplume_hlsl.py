NS=16;QPC=16;ND=14;NCL=240;QPS=QPC*NCL;NQ=NS*QPS
F=["X0","Y0","DX","DY","VX","VY","W","T0","T1","S","Z","K"]
SLOTIN=[f"a{i}" for i in range(NS*12)]
INS=["U","E","CP","W0","OP","SX","SY","T","PCUR","PCT0","PCT1","FILL","SPON"]+SLOTIN
MPCIN=[("SPON","SPOn"),("SX","ShipX"),("SY","ShipY"),("PCUR","PlCur"),("PCT0","PlC_T0"),("PCT1","PlC_T1"),("FILL","PlFill")]+[(f"a{s*12+j}",f"Pl{s}_{k}") for s in range(NS) for j,k in enumerate(F)]
def _sel():
    s="float X0,Y0,DX,DY,VX,VY,W,T0,T1,S,Z,K;\n"
    for i in range(NS):
        s+=("if" if i==0 else "else if")+f"(sl<{i}.5){{"+"".join(f"{f}=a{i*12+j};" for j,f in enumerate(F))+"}\n"
    s+="else{X0=0;Y0=0;DX=0;DY=0;VX=0;VY=0;W=0;T0=0;T1=0;S=0;Z=0;K=0;}\n"
    return s
# head: slot select and slot-level exit (cheap); EXIT is replaced per output
COMMON=r'''GSMACRO

float gi=floor(E.y*NQV);float sl=floor(gi/QPSV);float li=gi-sl*QPSV;float ci=floor(li/QPCV);float qi=li-ci*QPCV;
'''+_sel()+r'''
if(FILL>0.5){float an=sl*0.3927;X0=SX+30000.0*cos(an);Y0=SY+30000.0*sin(an);DX=0;DY=0;VX=-38000.0*sin(an);VY=38000.0*cos(an);W=1.57;T0=T-1.0-sl*0.5;T1=T0+0.5;S=1.0;Z=-820.0;K=0.0;}
if(T1<=0.0||abs(K)>0.5||SPON<0.5||T-T0>LIFEV+0.6)EXIT
float rr=fmod(PCUR-sl+16.0,16.0);float fR=FILL>0.5?1.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));
float far_=smoothstep(FAR0V,FAR1V,length(float2(X0,Y0)-CP.xy));
if(fR<0.01||(FHALFV>0.5&&far_>0.5&&qi<NDV-0.5&&frac(qi*0.5)>0.25))EXIT
float sd=ci*1.618+sl*7.31+frac(T0*0.1373)*517.0;
float c1=frac(sin(sd*12.9898+78.233)*43758.5453);
float tl=T0+pow(c1,1.5)*0.5;float lk=step(K,-0.1);float bst=0.0;
if(tl>T1+0.0001&&(T-T1)>CLGV&&pow(c1,1.5)*0.5<max(T1-T0,max(MINDV,lk*LMINV))){tl=max(T1-0.03*c1,T0);bst=1.0;}
float a=T-tl;
if(tl>T1+0.0001||a<0.0||a>LIFEV)EXIT
float c2=frac(sin(sd*12.9898+156.466)*43758.5453);float c3=frac(sin(sd*12.9898+234.699)*43758.5453);
float c4=frac(sin(sd*12.9898+312.932)*43758.5453);float c5=frac(sin(sd*12.9898+391.165)*43758.5453);float c6=frac(sin(sd*12.9898+469.398)*43758.5453);
float c7=frac(sin(sd*12.9898+547.631)*43758.5453);float c8=frac(sin(sd*12.9898+625.864)*43758.5453);float c9=frac(sin(sd*12.9898+704.097)*43758.5453);
float tau=tl-T0;float an_=W*tau;float ca=cos(an_),sa=sin(an_);
float V=length(float2(VX,VY));float spf=clamp(pow(V/30000.0,0.75),0.6,1.4);float gl=smoothstep(GL0V,GL1V,V);float2 f0=float2(VX,VY)/max(V,1.0);float2 fw=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 inn=float2(-fw.y,fw.x)*(W>=0.0?1.0:-1.0)*SIDEV;float lth=6.2832*frac(c7*3.71+c8*1.37);float2 lrd=fw*cos(lth)*LFWV+float2(-fw.y,fw.x)*sin(lth);
float2 pa=abs(W)<1e-4?float2(VX,VY)*tau:(float2(VX,VY)*sa+float2(-VY,VX)*(1.0-ca))/W;
float2 src=float2(X0,Y0)+pa+float2(DX*ca-DY*sa,DX*sa+DY*ca)-float2(DX,DY)+inn*(c2-0.5)*300.0+fw*(c3-0.5)*300.0;
if(GS(src)<WETZV)EXIT
float fgi=floor((tl-T0)*FRQV+frac(sd*0.0137));float fm=step(frac(sin(fgi*91.31+T0*7.7)*43758.55),FDUV);float fast=step(c4,min(lerp(FFV,LFFV,lk)*lerp(1.0,fm/max(FDUV,0.05),FGV),0.97));float cf=frac(sin(fgi*37.7+T0*3.1)*24634.63);c8=lerp(c8,cf*0.6+c8*0.4,FGV);c5=lerp(c5,0.35+0.65*cf*(0.6+0.4*c5),FGV*fast);
float wb=clamp(0.65+0.35*sin(tl*13.19)+0.25*sin(tl*35.91+1.3)+0.15*sin(tl*86.1+2.1),0.25,1.4);
float up=lerp(1.0,LUPV*(LUP0V+LUPSV*abs(sin(lth))+LUPBV*max(-cos(lth),0.0)),lk)*(1.0+BUPV*bst)*(fast>0.5?(9000.0+5000.0*c5)*FUPV*(0.5+0.5*S)*sqrt(FHKV)*pow(saturate(V/35000.0),TSPV):(2600.0+4600.0*sqrt(c5))*(0.45+0.55*S)*wb*sqrt(HKV))*spf*(0.4+0.6*gl);
float Dc=fast>0.5?(1000.0+1000.0*c6)*FHKV:(20000.0+40000.0*c6)*HKV;Dc*=lerp(1.0,LDCV,lk*fast);
float2 vh=fw*V*(fast>0.5?(FVFV+0.07*c7):0.55+0.30*c7)+inn*(fast>0.5?(1200.0+3800.0*c8)*FWKV*OWKV:(500.0+1500.0*c8)*wb*WKV)*S*spf;if(lk>0.5)vh=fw*V*LRLV*(0.85+0.3*c9)+lrd*(1500.0+3500.0*c8)*LOUTV*(0.5+0.5*S);
float Dh=(fast>0.5?(15000.0+10000.0*c9)*FWKV*FDHV:(2500.0+2500.0*c9)*WKV*DHKV);
float sh=max(length(vh),1.0);float2 dh=vh/sh;float hT=max(fast*FHTV,lk*LHTV)*(0.8+0.4*c9);float hvq=lerp(FHVV,LHVV,lk);float2 oH=vh-fw*dot(vh,fw);float Wq=abs(W)<1e-3?(W<0.0?-1e-3:1e-3):W;float2 nH=float2(-fw.y,fw.x);float aR=W*hT;float2 rv=vh*cos(aR)+float2(-vh.y,vh.x)*sin(aR);float2 dhr=rv/sh;float wc=sqrt(981.0/Dc);float vt=sqrt(981.0*Dc);
#define CLP(t) (float3(src+(fw*sin(Wq*min((t),hT))+nH*(1.0-cos(Wq*min((t),hT))))/Wq*V*hvq+oH*min((t),hT)+dhr*Dh*log(1.0+sh*max((t)-hT,0.0)/Dh),Z+20.0+Dc*log(1.0+up*(t)/Dc)-Dc*(wc*(t)+log(0.5+0.5*exp(-2.0*wc*(t))))))
#define CLV(t) (float3((t)<hT?(fw*cos(Wq*(t))+nH*sin(Wq*(t)))*V*hvq+oH:dhr*sh/(1.0+sh*max((t)-hT,0.0)/Dh),up/(1.0+up*(t)/Dc)-vt*tanh(wc*(t))))
float al;float3 pg;float3 seg;float wdt;
if(qi<NDV-0.5&&qi>(lk>0.5?LNUV:(NUSFV<0.0?NUSEV:lerp(NUSEV,NUSFV,far_)))-0.5)EXIT
if(qi<NDV-0.5){
 float j=qi;
 float h1=frac(sin(sd*3.17+j*12.9898)*43758.55);float h2=frac(sin(sd*5.31+j*78.233)*24634.63);float h3=frac(sin(sd*7.77+j*39.425)*31415.93);
 float h4=frac(sin(sd*2.13+j*51.37)*15731.7);float h5=frac(sin(sd*9.71+j*27.11)*27183.1);
 float q0=(j+h1)/NDV;float ts=-TAUV*log(1.0-q0*(1.0-exp(-TSHV/TAUV)));float tn=-TAUV*log(1.0-min((j+1.0+h1)/NDV,0.999)*(1.0-exp(-TSHV/TAUV)));float tg=a-ts;
 float3 jt=(float3(h3,h4,h5)*2.0-1.0)*float3(150.0,150.0,100.0);float yg;float3 v;
 if(tg<=0.0){float tb=max(a*(1.0-saturate((ts-a)*0.5)),0.0);pg=CLP(tb)+jt*0.6;v=CLV(tb)*0.5;yg=1.0;}
 else{float3 pc=CLP(ts);float3 vc=CLV(ts);
  float Dg=h2<SMFV?300.0+1200.0*h3:(3000.0+9000.0*h3)*DGKV;
  float3 g0=vc*(0.8+0.2*h4)+(float3(h4,h5,h3)*2.0-1.0)*float3(250.0,250.0,150.0);
  float sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float xg=wg*tg;
  pg=pc+jt*min(ts,0.6)/0.6+dg*Dg*log(1.0+sg*tg/Dg)-float3(0,0,Dg*(xg+log(0.5+0.5*exp(-2.0*xg))))+(float3(h5,h3,h4)*2.0-1.0)*float3(1.0,1.0,0.5)*CSPV*min(tg,1.5);
  v=dg*sg/(1.0+sg*tg/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));
  yg=saturate(1.0-ts/0.35)*saturate(1.0-tg/0.25);}
 float sm=step(h2,SMFV);wdt=(sm>0.5?18.0:35.0)+yg*70.0;al=(sm>0.5?0.20:0.32)*DKV*(fast>0.5?FDKV:1.0)*(1.0-0.55*yg)*(1.0+FALV*far_)*(1.0+(LDKV-1.0)*lk)*(1.0+FBKV*saturate((a-2.5)/2.5));
 float3 rope=(CLP(min(tn,max(a,0.0)))-CLP(min(ts,max(a,0.0))));float lr=length(rope);
 seg=(lr>5.0&&lr<700.0)?rope:-v*SHV;
 float dz=Z-pg.z;
 if(dz>0.0){float k=saturate(1.0-dz/1000.0);pg.z=Z+40.0*k;seg=float3(normalize(float2(v.xy)+0.001)*(200.0+300.0*h3),-60.0*k);wdt=110.0;al*=0.7*k*step(dz,1000.0);}
}
else if(qi<NDV+0.5){float3 pc=CLP(max(a,0.0));float hh=max(pc.z-Z,0.0);pg=float3(pc.xy-SUNV.xy/max(SUNV.z,0.2)*hh,Z+30.0);seg=float3(fw*(300.0+0.25*hh),0.0);wdt=350.0+0.12*hh;al=SHKV*(0.5+0.5*S)*saturate(1.0-hh/7000.0)*saturate(a/0.1)*step(a,TSHV+1.5);}
else{float h1=frac(sin(sd*4.1+qi*12.9)*43758.55);float h2=frac(sin(sd*6.3+qi*78.2)*24634.6);float h3=frac(sin(sd*8.9+qi*39.4)*31415.9);
 float hg=(250.0+500.0*h1)*(0.5+0.5*S)*saturate(1.0-a/1.4)*saturate(a/0.08);
 pg=float3(src+(float2(h2,h3)-0.5)*600.0+vh*min(a,0.15)*0.5,Z+hg*(0.3+0.4*h2));seg=float3(fw*(250.0+350.0*h1),-hg*0.25);wdt=160.0;al=0.22*DKV*step(a,1.4)*step(1.0,hg);}
float dc=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dc;
al*=fR*saturate((LIFEV-a)/FOUTV)*lerp(saturate((SLFV-a)/0.6),1.0,fast)*smoothstep(NF0V,NF1V,dc)*gl*(1.0+FOOTV*saturate(1.0-(pg.z-Z)/1500.0))*lerp(1.0,saturate(1.0-(pg.z-Z-HCAPV)/1500.0),far_*step(qi,NDV-0.5))*(1.0+YBV*(1.0-far_)*saturate(1.0-a/YTV));
if(qi<NDV-0.5&&dc<NF1V*2.0&&frac(qi*0.5+c9)>0.5)EXIT
float3 spp=float3(SX,SY,OP.z)-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl2=saturate(tr);float pd=length(pg-CP-spp*tl2);
al*=lerp(1.0,smoothstep(300.0,900.0,pd),step(0.05,tl2)*(1.0-step(1.0+1200.0*rsqrt(ss),tr)));
if(al<0.003)EXIT
float zf=saturate((pg.z-Z)/(3000.0*HKV));float sside=dot(normalize(pg-CLP(max(a,0.0))+float3(0.001,0,0)),SUNV);
float lit=clamp(0.15+0.6*zf+0.35*sside+0.3*(c9-0.5),0.0,1.0);if(qi>NDV-0.5&&qi<NDV+0.5)lit=-1.0;
float fk=fast*step(qi,NDV-0.5)*saturate((pg.z-Z-FTHV)/1500.0);float Rw=max(max(wdt*lerp(1.0,0.45,smoothstep(8000.0,30000.0,dc)),dc*lerp(PXAV,FPXV,fk)),dc*FFPXV*far_*step(qi,NDV-0.5))*(1.0+(FWDV-1.0)*fk);float ft=saturate(1.0-(pg.z-Z)/FTHV)*step(qi,NDV-0.5);Rw*=1.0+WFOOTV*ft;al*=1.0/(1.0+0.5*WFOOTV*ft);al*=min(max(wdt,dc*0.003)/max(Rw,1.0)*0.6+0.4,2.2);
float3 sp=seg-dv*dot(seg,dv);float Lp=min(length(sp),Rw*lerp(LNEARV,LFARV,smoothstep(6000.0,30000.0,dc)));float3 ax=Lp>0.01?sp/Lp:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));
al*=min(1.0,Rw/max(Lp,Rw)*1.6+0.3);
'''
# triangle streak: vertex U = (0,0),(0,1),(1,0.5): wide head at the drop, tapering tail along seg
WPO="INFO=float4(0,0,0,0);\n"+COMMON.replace("EXIT","return float3(OP.x,OP.y,OP.z-100000.0)-W0;")+r'''
float3 X=pg+ax*(-Rw+U.x*(Lp+2.0*Rw))+ay*(U.y-0.5)*3.0*Rw;
INFO=float4(min(al,1.0),Lp/Rw,lit,frac(sd*0.37+qi*0.618));
return X-W0;
#undef CLP
#undef CLV
'''
WPO_NOINFO=WPO.replace("INFO=float4(0,0,0,0);\n","").replace("INFO=float4(min(al,1.0),Lp/Rw,lit,frac(sd*0.37+qi*0.618));\n","")
INFOONLY=COMMON.replace("EXIT","return float4(0,0,0,0);")+"return float4(min(al,1.0),Lp/Rw,lit,frac(sd*0.37+qi*0.618));\n#undef CLP\n#undef CLV\n"
DBG=COMMON.replace("EXIT","return float3(-1e9,-1e9,-1e9);")
DBG_P=DBG+"return pg;\n#undef CLP\n#undef CLV\n"
DBG_I=DBG+"return float3(min(al,1.0),Lp/Rw,lit);\n#undef CLP\n#undef CLV\n"
DBG_S=DBG+"return ax*(Lp+2.0*Rw);\n#undef CLP\n#undef CLV\n"
DBG_W=DBG+"return float3(Rw,0,0);\n#undef CLP\n#undef CLV\n"
DBG_Q=DBG+"return float3(frac(sd*0.37+qi*0.618),0,0);\n#undef CLP\n#undef CLV\n"
OPA=r'''
float2 gfw=max(fwidth(U),float2(1e-5,1e-5));float2 Ng=clamp(exp2(round(log2(1.0/(GPXV*gfw)))),1.0,512.0);
float2 gc=floor(U*Ng);float2 gf=frac(U*Ng)-0.5;
float gh=frac(sin(dot(gc,float2(12.9898,78.233))+Q.w*91.7)*43758.5453);float gh2=frac(gh*17.13+0.31);
float gon=step(gh,GDENV)*step(length(gf+(float2(gh2,frac(gh*7.7))-0.5)*0.3),0.45);
float gfa=saturate(min(Ng.x,Ng.y)/3.0-0.34);float gm=lerp(GDENV*0.6,gon,gfa);

float w=max(1.0-U.x,0.06);float dy=(U.y-0.5)*3.0/w;float L=Q.y+2.0;float t=U.x*L-1.0;
float o=Q.x*exp(-2.2*dy*dy)*saturate(1.0+t)*saturate((L-1.0-t)*0.7+0.3);
float dsh=saturate(1.0-abs(frac(t*0.5+Q.w)*2.0-1.0)*1.6);
return saturate(o*lerp(1.0,dsh*1.6,saturate((L-3.0)*0.25))*lerp(1.0,gm*GBOOSTV,GRAINV*step(0.0,Q.z)));
'''
EMI=r'''
if(Q.z<0.0)return SANDCOL*KSV*SHCV;
float2 gfw=max(fwidth(U),float2(1e-5,1e-5));float2 Ng=clamp(exp2(round(log2(1.0/(GPXV*gfw)))),1.0,512.0);
float2 gc=floor(U*Ng);float2 gf=frac(U*Ng)-0.5;
float gh=frac(sin(dot(gc,float2(12.9898,78.233))+Q.w*91.7)*43758.5453);float gh2=frac(gh*17.13+0.31);
float gon=step(gh,GDENV)*step(length(gf+(float2(gh2,frac(gh*7.7))-0.5)*0.3),0.45);
float gfa=saturate(min(Ng.x,Ng.y)/3.0-0.34);float gm=lerp(GDENV*0.6,gon,gfa);
return SANDCOL*KSV*max(lerp(DARKV,CAPV,Q.z)*lerp(1.0,0.55+0.75*gh2,GRAINV*gfa),FLRV);
'''
KV=dict(HCAPV=1e6,YBV=0.0,YTV=1.0,LDCV=1.0,LFWV=0.6,LUP0V=1.0,LUPSV=0.0,LUPBV=0.0,LRLV=0.5,LOUTV=1.0,LHTV=0.0,LHVV=0.88,LNUV=12.0,LDKV=1.0,LWSV=0.3,LOPV=0.3,FAR0V=34999.0,FAR1V=35000.0,FHALFV=1.0,NUSFV=-1.0,FALV=1.2,FFPXV=0.0,CLGV=0.06,MINDV=0.0,LMINV=0.0,LFFV=0.45,LUPV=1.0,BUPV=0.0,SHCV=0.0,FLRV=0.0,SLFV=99.0,CSPV=0.0,FHTV=0.0,FHVV=0.88,FPXV=0.0011,FWDV=1.0,FVFV=0.9,FDHV=6.0,FDKV=1.0,FRQV=6.0,FDUV=0.4,FGV=0.0,TSPV=0.0,FTHV=1500.0,GPXV=2.0,GDENV=0.55,GBOOSTV=1.8,GRAINV=1.0,WFOOTV=5.0,DHKV=6.0,SIDEV=-1.0,GL0V=15000.0,GL1V=33000.0,FOUTV=2.0,FOOTV=2.0,NUSEV=14.0,SHKV=0.06,DARKV=0.6,CAPV=1.05,NQV=float(NQ),QPSV=float(QPS),QPCV=float(QPC),NDV=float(ND),LIFEV=5.0,FFV=0.45,FUPV=0.9,WETZV=-835.0,LNEARV=6.0,LFARV=10.0,HKV=0.8,WKV=1.0,FHKV=1.2,FWKV=1.3,OWKV=1.0,DKV=6.0,FBKV=1.2,SMFV=0.5,DGKV=1.0,TAUV=0.8,TSHV=2.5,SHV=0.03,NF0V=2500.0,NF1V=7000.0,PXAV=0.0011)
VARS={"base":{},"sp3":dict(FHKV=1.2,FUPV=2.2,FFV=0.55,FGV=0.6,FDUV=0.5,FRQV=9.0,TSPV=0.8,FTHV=2500.0,FHTV=0.35,FHVV=0.88,FVFV=0.5,FDHV=2.0,FDKV=1.2,OWKV=1.3,HKV=0.55,FOOTV=2.5,DKV=6.5,CSPV=700.0,LIFEV=4.0,TSHV=2.4,FOUTV=1.2,NUSEV=12.0,FPXV=0.002,FWDV=1.5,SHCV=0.55,FLRV=0.55,SHKV=0.035,DARKV=0.68,SLFV=2.0,WARM=1.0),"sp3b":dict(FHKV=1.2,FUPV=2.2,FFV=0.55,FGV=0.6,FDUV=0.5,FRQV=9.0,TSPV=0.8,FTHV=2500.0,FHTV=0.35,FHVV=0.88,FVFV=0.5,FDHV=2.0,FDKV=1.2,OWKV=1.3,HKV=0.55,FOOTV=2.5,DKV=6.5,CSPV=700.0,LIFEV=4.0,TSHV=2.4,FOUTV=1.2,NUSEV=12.0,FPXV=0.002,FWDV=1.5,SHCV=0.55,FLRV=0.55,SHKV=0.035,DARKV=0.62,SLFV=2.0,WARM=2.0,CAPV=0.97),"sp2":dict(FHKV=0.9,FUPV=2.4,FFV=0.55,FGV=0.6,FDUV=0.5,FRQV=9.0,TSPV=0.8,FTHV=2500.0,FHTV=0.35,FHVV=0.88,FVFV=0.5,FDHV=2.0,FDKV=1.2,OWKV=1.3,HKV=0.55,FOOTV=2.5,DKV=6.5,CSPV=700.0,LIFEV=3.3,TSHV=2.0,FOUTV=1.0,NUSEV=12.0),"lite":dict(NUSEV=8.0,DKV=6.0),"dense":dict(DKV=7.0,FOOTV=3.0),"short":dict(LIFEV=3.0,TSHV=1.5,FOUTV=1.2),"long":dict(LIFEV=8.0,TSHV=4.0,FOUTV=3.0),"fingers":dict(FFV=0.62,DKV=5.2),"tall":dict(FHKV=2.5,FUPV=1.4,FFV=0.6,FGV=1.0,FDUV=0.4,FRQV=7.0,TSPV=0.8,FTHV=2500.0,FHTV=0.35,FHVV=0.88,FVFV=0.5,FDHV=2.0,FDKV=1.8,FPXV=0.004,FWDV=3.0,OWKV=1.6,HKV=1.2,FOOTV=2.5,DKV=6.5),"fan":dict(FHKV=2.5,FWKV=1.0,OWKV=4.0,HKV=1.5,WKV=1.3)}
VARS["sp4"]=dict(VARS["sp3b"],FAR0V=15000.0,FAR1V=30000.0,FHALFV=0.0,NUSEV=10.0,NUSFV=14.0,FALV=1.6,FFPXV=0.0025,FPXV=0.0012,FWDV=1.2,MINDV=0.25,LMINV=0.4,LUPV=1.6,BUPV=0.25,LNUV=16.0,LDKV=1.5,LFWV=0.6,LUP0V=0.6,LUPSV=1.0,LUPBV=0.3,LDCV=1.0,LFFV=0.65,LRLV=0.5,LOUTV=5.0,LHTV=0.5,LHVV=0.9)
SANDCOL='float3(0.62,0.40,0.22)'
SANDCOL3='float3(0.66,0.40,0.18)'
SANDCOL4='float3(0.715,0.376,0.162)'
def fill(code,kv,sun,ks=1.0,k1=0.3):
    for k,v in sorted(kv.items(),key=lambda x:-len(x[0])):code=code.replace(k,f"{float(v):.6f}")
    return code.replace("SANDCOL",SANDCOL4 if kv.get("WARM",0.0)>1.5 else (SANDCOL3 if kv.get("WARM",0.0)>0.5 else SANDCOL)).replace("SUNV",f"float3({sun[0]:.4f},{sun[1]:.4f},{sun[2]:.4f})").replace("KSV",f"{ks:.4f}").replace("K1V",f"{k1:.4f}")

GSM_REAL='static const float TVM[25]={0,1,2,1,3,2,3,0,2,1,1,0,3,1,2,3,2,1,0,1,1,3,2,3,0};\n#define TVC(a) (floor((a)/204800.0+0.5))\n#define TVK(a) ((int)(TVC(a)-5.0*floor(TVC(a)/5.0)))\n#define GS(q) Texture2DSampleLevel(G,GSampler,float2((frac((q).x/204800.0+0.5)+0.000244140625+TVM[TVK((q).y)*5+TVK((q).x)])*0.25,frac((q).y/204800.0+0.5)-0.000244140625),0).r'
GSM_STUB='#define GS(q) (0.0)'
USE_G=False
INS_G=INS+['G']
_fill0=fill
def fill(code,kv,sun,ks=1.0,k1=0.3):
    return _fill0(code.replace('GSMACRO',GSM_REAL if USE_G else GSM_STUB),kv,sun,ks,k1)
VARS["sp4lite"]=dict(VARS["sp4"],NUSEV=9.0,NUSFV=12.0,LNUV=14.0,LDKV=1.4,MINDV=0.15)
VARS["sp5"]=dict(VARS["sp3b"],SHKV=0.0,FAR0V=15000.0,FAR1V=30000.0,MINDV=0.2,HCAPV=2500.0,YBV=0.6,YTV=1.0,NUSEV=8.0)
VARS["sp5lite"]=dict(VARS["sp5"],MINDV=0.15,NUSEV=7.0)
