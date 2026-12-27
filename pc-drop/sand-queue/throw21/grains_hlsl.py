COMMON=r'''
float gi=floor(E.y*80000.0);float okq=step(gi,NGV-0.5);
float ci=floor(gi/GPCV);
float c1=frac(sin(ci*12.9898+78.233)*43758.5453);float c2=frac(sin(ci*12.9898+156.466)*43758.5453);float c3=frac(sin(ci*12.9898+234.699)*43758.5453);
float c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);
float c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);
float c10=frac(sin(ci*12.9898+782.33)*43758.5453);float pB=step(PAV,c10);float Lc=pB>0.5?LCBV:LCAV;float ac=frac(TT/Lc+c1)*Lc;float tq=TT-ac;
float gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;
float3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;
float dd=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;
float zg=(gc>0.5&&WD>0.0)?WZ+WD:Hs.z+0.5*max(dd,0.0);
float V=length(hv);float2 f=V>10.0?hv/V:float2(1,0);float2 r=float2(-f.y,f.x);
float sdn=dot(Hs.xy-P.xy,r)>0.0?1.0:-1.0;float2 ow=r*sdn;
float spI=saturate((V-2500.0)/37500.0);float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY);
float on=okq*step(c3,saturate(I*RKV))*step(0.0005,I);float nS=floor(3.0+3.0*saturate((I-0.2)/0.6)+0.5);
float clen=clamp(dd*4.0,150.0,600.0);
float2 lp=Hs.xy+hv*(tq-le)-ow*clen*c2+f*(c9-0.5)*80.0;
float3 L0=float3(lp,zg+10.0);
float kf=saturate((V-KF0V)/KF1V);float fwa=lerp(FWLV,FWHV,kf);float upk=lerp(UPLV,UPHV,kf);
float3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*V*(0.35+0.75*pow(c6,0.7)))*VKV;
float Dc=lerp(2500.0,9000.0,c7);float m0=0.4+0.6*c8;
float u1=D.x;float u2=D.y;float u3=E.x;
float h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);
float h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);
float tau=TAUV;float ts=-tau*log(1.0-u1*(1.0-exp(-Lc/tau)));float tg=ac-ts;
float s0=max(length(v0),1.0);float3 dn=v0/s0;
float wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));
float3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);
float3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));
float xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);
float mm=m0*exp(-ts/0.9);float jr=(15.0+40.0*pow(mm,0.3333))*1.7;
float3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;
float hz=step(u3,0.1);
float Dg=hz>0.5?lerp(30.0,120.0,h4):exp(lerp(6.2146,9.1050,h4));
float3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*340.0;
float sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float xg=wg*max(tg,0.0);float lcg=xg+log(0.5+0.5*exp(-2.0*xg));
float3 pg=pc+jt+dg*Dg*log(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,Dg*lcg);
float3 vg=dg*sg/(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));
float vis=on*step(0.0,tg)*step(zg-50.0,pg.z);
float fin=saturate(tg/0.03)*saturate((Lc-ac)/0.2);float kB=pB*saturate((ac-(LCAV-0.2))/0.2);
float3 SN=SUNV;
float H90=clamp(0.16*V,600.0,6000.0);float zf=saturate((pg.z-zg)/H90);
float3 fw=float3(f,0);float3 ow3=float3(ow,0);
float sf=dot(SN,fw);float so=dot(SN,ow3);float su=SN.z;
float dvf=0.35*(c4-0.5);float dvo=(0.10+0.30*c5)*(0.5+c2)-0.25;float dvu=upk*0.75*(pow(c6,0.7)-0.588);
float ps=(sf*dvf+so*dvo+su*dvu)/max(sqrt(sf*sf*0.0102+so*so*0.01333+su*su*0.00704*(upk*upk/0.1764)),0.01);
float3 off=pg-pcn;float sdv=dot(off,SN)/(50.0+0.8*length(off));
float hp=frac(ci*0.6180339);
float Ts=clamp((TS0V+ZFKV*zf+0.28*clamp(ps,-1.5,1.5)+0.18*tanh(sdv*1.5))*(0.82+0.3*hp),0.15,1.1);
float Fc=(0.38+0.80*Ts)*(hz>0.5?1.05:1.12)/0.913;
float3 rv=vg-float3(VX,VY,0);float3 seg=-rv*SHV;
float dc=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dc;
float Rw=max(hz>0.5?50.0:10.0,dc*PXAV)*(1.0+(WBRV-1.0)*kB);
float3 sp=seg-dv*dot(seg,dv);float Lp=length(sp);float3 ax=Lp>0.01?sp/Lp:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));
float al=(hz>0.5?0.10:0.62)*(1.0+0.8*saturate(1.0-tg/0.25))*min(1.0,Rw/max(Lp,Rw)*1.6+0.3)*fin*(1.0+(WBAV-1.0)*kB);
float3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl=saturate(tr);float pd=length(pg-CP-spp*tl);
al*=lerp(1.0,smoothstep(150.0+250.0*tl,350.0+450.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));
'''
WPO=COMMON+r'''
if(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;
float2 q=U;float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;
return X-W0;
'''
INFO=COMMON+r'''
return float4(vis*min(al,1.0),Lp/Rw,Fc,min(nS+floor(3.0*kB+0.5),8.0)+0.9*h5);
'''
DBG_P=COMMON+"return vis*al<0.002?float3(-1e9,-1e9,-1e9):pg;\n"
DBG_S=COMMON+"return seg;\n"
DBG_I=COMMON+"return float3(Rw,vis*min(al,1.0),Fc);\n"
DBG_Q=COMMON+"return float3(Lp/Rw,min(nS+floor(3.0*kB+0.5),8.0)+0.9*h5,0);\n"
OPA=r'''
float KL=Q.y+3.0+SBL;float t=U.x*KL-1.5;float y=(U.y-0.5)*(3.0+2.0*SBW);float tr=1.0;
float nS=floor(Q.w);float sdw=frac(Q.w);
for(int i=0;i<SBN;i++){float fi=float(i);float o=(frac(sin(sdw*91.7+fi*17.13)*43758.55)*2.0-1.0)*SBW;float sh=frac(sin(sdw*37.3+fi*29.71)*24634.6)*SBL;
float tt=t-sh;float dx=max(max(-tt,tt-Q.y),0.0);float dy=y-o;tr*=1.0-(fi<nS?Q.x:0.0)*exp(-2.2*(dx*dx+dy*dy));}
return 1.0-tr;
'''
INS=["U","D","E","P","CP","W0","VX","VY","WZ","WD","DRY","TT","CS","LD","PS","PE","HX","HY","HZ","HD","HVX","HVY","PX","PY","PZ","PD","PVX","PVY"]
KV=dict(NGV=50000.0,ZFKV=0.12,KF0V=15000.0,KF1V=15000.0,FWLV=0.12,FWHV=0.35,UPLV=0.30,UPHV=0.42,GPCV=96.0,TS0V=0.36,LCAV=0.5,LCBV=1.6,PAV=0.65,WBRV=1.0,WBAV=1.5,RKV=2.5,VKV=1.0,TAUV=0.2,SHV=0.0065,PXAV=0.0013)
def fill(code,kv,sun):
    for k,v in kv.items():code=code.replace(k,f"{float(v):.6f}")
    return code.replace("SUNV",f"float3({sun[0]:.4f},{sun[1]:.4f},{sun[2]:.4f})")
PK=dict(SBN=8,SBW=1.5,SBL=6.0)
def fillp(code,pk):
    for k,v in pk.items():code=code.replace(k,str(int(v)) if k=="SBN" else f"{float(v):.4f}")
    return code
INFO3=COMMON+"return float3(vis*min(al,1.0),Lp/Rw,Fc);\n"
