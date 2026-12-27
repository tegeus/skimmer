NS=8
NS=16
F=['X0', 'Y0', 'DX', 'DY', 'VX', 'VY', 'W', 'T0', 'T1', 'S', 'Z', 'K']
ARR='float AX0[16]={P0X0,P1X0,P2X0,P3X0,P4X0,P5X0,P6X0,P7X0,P8X0,P9X0,P10X0,P11X0,P12X0,P13X0,P14X0,P15X0};float AY0[16]={P0Y0,P1Y0,P2Y0,P3Y0,P4Y0,P5Y0,P6Y0,P7Y0,P8Y0,P9Y0,P10Y0,P11Y0,P12Y0,P13Y0,P14Y0,P15Y0};float ADX[16]={P0DX,P1DX,P2DX,P3DX,P4DX,P5DX,P6DX,P7DX,P8DX,P9DX,P10DX,P11DX,P12DX,P13DX,P14DX,P15DX};float ADY[16]={P0DY,P1DY,P2DY,P3DY,P4DY,P5DY,P6DY,P7DY,P8DY,P9DY,P10DY,P11DY,P12DY,P13DY,P14DY,P15DY};float AVX[16]={P0VX,P1VX,P2VX,P3VX,P4VX,P5VX,P6VX,P7VX,P8VX,P9VX,P10VX,P11VX,P12VX,P13VX,P14VX,P15VX};float AVY[16]={P0VY,P1VY,P2VY,P3VY,P4VY,P5VY,P6VY,P7VY,P8VY,P9VY,P10VY,P11VY,P12VY,P13VY,P14VY,P15VY};float AW[16]={P0W,P1W,P2W,P3W,P4W,P5W,P6W,P7W,P8W,P9W,P10W,P11W,P12W,P13W,P14W,P15W};float AT0[16]={P0T0,P1T0,P2T0,P3T0,P4T0,P5T0,P6T0,P7T0,P8T0,P9T0,P10T0,P11T0,P12T0,P13T0,P14T0,P15T0};float AT1[16]={P0T1,P1T1,P2T1,P3T1,P4T1,P5T1,P6T1,P7T1,P8T1,P9T1,P10T1,P11T1,P12T1,P13T1,P14T1,P15T1};float AS[16]={P0S,P1S,P2S,P3S,P4S,P5S,P6S,P7S,P8S,P9S,P10S,P11S,P12S,P13S,P14S,P15S};float AZ[16]={P0Z,P1Z,P2Z,P3Z,P4Z,P5Z,P6Z,P7Z,P8Z,P9Z,P10Z,P11Z,P12Z,P13Z,P14Z,P15Z};float AK[16]={P0K,P1K,P2K,P3K,P4K,P5K,P6K,P7K,P8K,P9K,P10K,P11K,P12K,P13K,P14K,P15K};'
COMMON=ARR+r'''
float gi=floor(E.y*64000.0+0.01);int sl=min(int(gi/QPSV),15);float okq=step(gi,16.0*QPSV-0.5);
float X0=AX0[sl];float Y0=AY0[sl];float2 DD=float2(ADX[sl],ADY[sl]);float2 V0=float2(AVX[sl],AVY[sl]);float W=AW[sl];float T0=AT0[sl];float T1=AT1[sl];float sc=saturate(AS[sl]);float Z=AZ[sl];float KK=AK[sl];
float rr=fmod(PCUR-float(sl)+16.0,16.0);float pf=(T1<=0.0||KK>0.5)?0.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));
float ci=floor(gi/GPV);
float c1=frac(sin(ci*12.9898+78.233)*43758.5453);float c2=frac(sin(ci*12.9898+156.466)*43758.5453);float c3=frac(sin(ci*12.9898+234.699)*43758.5453);
float c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);
float c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);
float tau_=c1*DMXV;float tl=T0+tau_;float ac=TT-tl;
float on=okq*step(0.001,pf)*step(0.02,sc)*step(0.0,ac)*step(ac,LIFEV)*step(tl,T1)*step(c3,0.25+0.75*sc);
float V=max(length(V0),1.0);float aa=W*tau_;float sa=sin(aa);float ca=cos(aa);
float2 pa=abs(W)<1e-4?V0*tau_:(V0*sa+float2(-V0.y,V0.x)*(1.0-ca))/W;
float2 cpt=float2(X0,Y0)+pa+float2(DD.x*ca-DD.y*sa,DD.x*sa+DD.y*ca)-DD;
float2 f0=V0/V;float2 f=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 ow=float2(-f.y,f.x)*(W>=0.0?1.0:-1.0);
float3 L0=float3(cpt-ow*CLNV*c2+f*(c9-0.5)*300.0,Z+20.0);
float upk=UPKV*(0.55+0.45*sc);
float3 v0=float3(f*V*(FW0V+FW1V*c4)+ow*V*(OW0V+OW1V*c5)*(0.5+c2),upk*V*(0.45+0.65*pow(c6,0.6)));
float Dc=exp(lerp(log(DCLV),log(DCHV),c7));float m0=0.4+0.6*c8;
float u1=D.x;float u2=D.y;float u3=E.x;
float h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);
float h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);
float kc=step(u3,BDV);float vl=(1.0-kc)*step(u3,BDV+VLV);
float ts=kc>0.5?0.0:-TAUV*log(1.0-u1*(1.0-exp(-LIFEV/TAUV)));float tg=ac-ts;
float s0=max(length(v0),1.0);float3 dn=v0/s0;
float wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));
float3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);
float3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));
float xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);
float mm=m0*exp(-ts/2.0);float jr=(60.0+140.0*pow(mm,0.3333))*(kc>0.5?(1.0+0.6*min(ac,3.0)):1.0);
float3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;
float Dg=kc>0.5?Dc*(0.85+0.15*h4):Dc*exp(lerp(log(GDLV),0.0,h4));
float3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*300.0;
float sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float tgc=max(tg,0.0);float xg=wg*tgc;float lcg=xg+log(0.5+0.5*exp(-2.0*xg));
float3 pg=pc+jt+dg*Dg*log(1.0+sg*tgc/Dg)-float3(0,0,Dg*lcg);
float3 vg=dg*sg/(1.0+sg*tgc/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));
float tld=(Z-pg.z)/max(-vg.z,100.0);float lnd=step(pg.z,Z);float pat=lnd*saturate(1.0-tld/PATV);
if(lnd>0.5){pg.z=Z+10.0;vg=float3(vg.xy*0.3,0.0)+float3(ow*200.0,0.0);}
float vis=on*step(0.0,tg)*(lnd>0.5?step(tld,PATV):1.0);
float fin=saturate(tg/0.06)*saturate((LIFEV-ac)/1.5);
float3 SN=SUNV;
float zf=saturate((pg.z-Z)/6000.0);
float3 fw=float3(f,0);float3 ow3=float3(ow,0);
float ps=dot(SN,fw)*(c4-0.5)*2.0+dot(SN,ow3)*(c5-0.5)*2.0+SN.z*(c6-0.5)*2.0;
float3 off=pg-pcn;float sdv=dot(off,SN)/(150.0+0.8*length(off))*(1.0-0.7*saturate((length(pg-CP)-FS0V)/FS1V));
float hp=frac(ci*0.6180339);
float3 pcol=float3(L0.xy,Z+HCV*(0.4+0.6*sc)*saturate(ac/2.5));float sv=dot(normalize(pg-pcol+float3(0,0,1)),SN);float core=1.0-saturate(length(pg-pcn)/(jr*3.0+300.0));
float Ts=clamp((TS0V+ZFKV*zf+0.15*ps+0.15*tanh(sdv*1.5)+SVKV*sv-COKV*core*(1.0-max(sv,0.0))*(1.0-0.6*kc)-0.12*vl+0.06*kc)*(0.85+0.25*hp),0.03,1.0);
float Fc=(0.22+0.95*Ts)*1.12/0.913;
float3 rv=vg-CRKV*float3(VX,VY,0);float3 seg=-rv*SHV;
float dcm=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dcm;
float fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0);
float hz=max(pg.z-Z,0.0);
if(kc>0.5){Rw=(BRV+BGV*min(ac,4.0))*(0.7+0.6*h4);seg=float3(0,0,0);}
float bfd=kc>0.5?saturate((5.0-ac)/2.0)*saturate((hz-800.0)/1500.0)*saturate(ac/0.4):1.0;
if(vl>0.5){seg=float3(0,0,-1.0)*hz*VLKV*saturate(ac/1.2);Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0));}
float3 sp=seg-dv*dot(seg,dv);float spl=length(sp);float Lp=kc>0.5?0.0:(vl>0.5?spl:min(spl,Rw*LCPV));float3 ax=spl>0.01?sp/spl:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));
float al=(kc>0.5?ABV:(vl>0.5?AVLV*(vg.z<0.0?1.0:0.5):ALV))*(kc+vl>0.5?1.0:min(1.0,Rw/max(Lp,Rw)*1.6+0.3))*fin*(lnd>0.5?(vl+kc>0.5?0.0:0.8*pat):1.0)*saturate((dcm-NF0V)/NF1V)*pf*bfd;
float3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl2=saturate(tr);float pd=length(pg-CP-spp*tl2);
al*=lerp(1.0,smoothstep(150.0+250.0*tl2,350.0+450.0*tl2,pd),smoothstep(0.05,0.25,tl2)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));
float nS=kc>0.5?20.0:(vl>0.5?30.0:4.0);
'''
WPO=COMMON+r'''
if(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;
float2 q=U;float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;
if(kc>0.5){float3 bx=normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 by=normalize(cross(bx,dv));X=pg+(bx*(q.x-0.5)+by*(q.y-0.5))*Rw*2.0;}
if(vl>0.5){X=pg+ax*(q.x*Lp)+ay*(q.y-0.5)*Rw*2.0;}
return X-W0;
'''
INFO=COMMON+"return float4(vis*min(al,1.0),Lp/Rw,Fc,nS+0.9*h5);\n"
INFO3=COMMON+"return float3(vis*min(al,1.0),Lp/Rw,Fc);\n"
DBG_Q=COMMON+"return float3(Lp/Rw,nS+0.9*h5,lnd);\n"
INS=["U","D","E","P","CP","W0","VX","VY","TT","PCUR","PCT0","PCT1"]+[f"P{i}{f}" for i in range(16) for f in F]
KV=dict(QPSV=4000.0,GPV=48.0,LIFEV=10.0,DMXV=0.5,VSV=30000.0,CLNV=500.0,UPKV=0.5,DCLV=6000.0,DCHV=30000.0,GDLV=0.15,BDV=0.07,VLV=0.16,HCV=4000.0,SVKV=0.45,COKV=0.50,BRV=300.0,BGV=250.0,ABV=0.30,VLKV=1.0,VWV=350.0,VWPV=0.006,AVLV=0.085,TAUV=1.2,PATV=0.4,TS0V=0.45,ZFKV=0.15,CRKV=0.0,SHV=0.25,PXAV=0.0009,ALV=0.55,RCV=35.0,RGV=14.0,FS0V=15000.0,FS1V=30000.0,FSKV=1.5,FW0V=0.05,FW1V=0.18,OW0V=0.06,OW1V=0.15,KCWV=2.5,LCPV=6.0,NF0V=4000.0,NF1V=6000.0)
PK=dict(SBN=8,SBW=1.5,SBL=6.0)
OPA=r'''
float md=floor(Q.w);float sdw=frac(Q.w);
if(md>25.0){float u=U.x;float v=(U.y-0.5)*2.0;float w=exp(-3.0*v*v);float st=0.75+0.25*sin(v*7.0+sdw*40.0);float tp=smoothstep(1.0,0.55,u)*smoothstep(0.0,0.25,u);return Q.x*w*tp*saturate(st);}
if(md>15.0){float2 c=U-0.5;float an=atan2(c.y,c.x);float r=length(c)*2.0*(1.0+0.28*sin(an*3.0+sdw*31.0)+0.18*sin(an*5.0+sdw*57.0));float2 gc=floor(U*36.0);float g=frac(sin(dot(gc,float2(12.9898,78.233))+sdw*97.0)*43758.55);float g2=frac(sin(dot(floor(U*11.0),float2(39.3,11.7))+sdw*13.0)*24634.6);return Q.x*smoothstep(1.0,0.15,r)*(0.4+0.6*step(0.4,g))*(0.7+0.3*g2);}
float KL=Q.y+3.0+SBL;float t=U.x*KL-1.5;float y=(U.y-0.5)*(3.0+2.0*SBW);float tr=1.0;
float nS=md;
for(int i=0;i<SBN;i++){float fi=float(i);float o=(frac(sin(sdw*91.7+fi*17.13)*43758.55)*2.0-1.0)*SBW;float sh=frac(sin(sdw*37.3+fi*29.71)*24634.6)*SBL;
float tt=t-sh;float dx=max(max(-tt,tt-Q.y),0.0);float dy=y-o;tr*=1.0-(fi<nS?Q.x:0.0)*exp(-2.2*(dx*dx+dy*dy));}
return 1.0-tr;
'''
def fillp(code,pk):
    for k,v in pk.items():code=code.replace(k,str(int(v)) if k=="SBN" else f"{float(v):.4f}")
    return code
def fill(code,kv,sun):
    for k in sorted(kv,key=len,reverse=True):code=code.replace(k,f"{float(kv[k]):.6f}")
    return code.replace("SUNV",f"float3({sun[0]:.4f},{sun[1]:.4f},{sun[2]:.4f})")
