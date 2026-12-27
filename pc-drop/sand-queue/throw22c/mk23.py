import re,sys
sys.path.insert(0,'/tmp/p23')
import plume_hlsl as G,tri
body=G.COMMON[len(G.ARR):]
L=body.split('\n')
assert L[1].startswith('float gi=') and L[2].startswith('float X0=AX0[sl]') and L[3].startswith('float rr=')
hdr=r'''float gi=floor(E.y*64000.0+0.01);int sl=min(int(gi/QPSV),15);
@BR@if(gi>16.0*QPSV-0.5)RET_HIDE
float X0=0.0;float Y0=0.0;float DXs=0.0;float DYs=0.0;float VXs=0.0;float VYs=0.0;float W=0.0;float T0=0.0;float T1=0.0;float Sx=0.0;float Z=0.0;float KK=1.0;
@BR@switch(sl){
'''+''.join(f"case {s}:X0=P{s}X0;Y0=P{s}Y0;DXs=P{s}DX;DYs=P{s}DY;VXs=P{s}VX;VYs=P{s}VY;W=P{s}W;T0=P{s}T0;T1=P{s}T1;Sx=P{s}S;Z=P{s}Z;KK=P{s}K;break;\n" for s in range(16))+r'''default:break;}
float2 DD=float2(DXs,DYs);float2 V0=float2(VXs,VYs);float sc=saturate((Sx-SMINV)/SRNV);float okq=1.0;
'''
rest='\n'.join(L[3:])
# rr/pf line kept; then early out after pf
rest=rest.replace("float ci=floor(gi/GPV);","@BR@if(pf<0.001||sc<0.02)RET_HIDE\nfloat ci=floor(gi/GPV);",1)
# move c1,c3 first: the c-lines already compute c1..c9 together; early-out after tau/ac/on line
old_on=[l for l in rest.split('\n') if l.startswith('float on=')][0]
new_on=("@BR@if(ac<0.0||ac>LIFEV||tl>T1||c3>0.25+0.75*sc)RET_HIDE\n"
"float dc0=max(length(float3(X0,Y0,Z)-CP),1.0);float kp=clamp(THV*THV/(dc0*dc0),KPMV,1.0);float li=gi-float(sl)*QPSV;\n"
"@BR@if(li>=kp*QPSV)RET_HIDE\nfloat ik=rsqrt(kp);float on=1.0;")
rest=rest.replace(old_on,new_on)
rest=rest.replace("float fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0);","float fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik;")
rest=rest.replace("Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0));","Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0))*ik;")
rest=rest.replace("*pf*bfd;","*pf*bfd*(kc>0.5?min(ik,2.0):1.0);")
assert rest.count("*ik;")==2 and "min(ik,2.0)" in rest
BODY=hdr+rest+'al*=saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV);\n'
END_W=tri.wpo22(G.WPO[len(G.COMMON):]).replace("if(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;","if(vis*al<0.002)RET_HIDE")
INFOX="float4(vis*min(al,1.0),Lp/Rw,Fc,nS+0.9*h5)"
HIDE_W="return float3(P.x,P.y,P.z-100000.0)-W0;"
def mk(ret_hide,tail,ue,pre=""):
    c=pre+BODY+tail
    c=c.replace("RET_HIDE",ret_hide)
    return c.replace("@BR@","[branch]" if ue else "")
def codes(ue):
    return dict(
    FLIGHT=mk("{INFO=float4(0,0,0,0);"+HIDE_W+"}","INFO="+INFOX+";\n"+END_W.replace("RET_HIDE","{INFO=float4(0,0,0,0);"+HIDE_W+"}"),ue),
    WPO=mk(HIDE_W,END_W.replace("RET_HIDE",HIDE_W),ue),
    INFO=mk("return float4(0,0,0,0);","return "+INFOX+";\n",ue),
    INFO3=mk("return float3(0,0,0);","return float3(vis*min(al,1.0),Lp/Rw,Fc);\n",ue),
    DBG_Q=mk("return float3(0,0,0);","return float3(Lp/Rw,nS+0.9*h5,lnd);\n",ue))
src=open('/tmp/p23/plume_hlsl.py').read()
C=codes(False);U=codes(True)
out=src+"\n# ---- 23: early-out, switch slot fetch, distance thinning\n"
for k,v in C.items():out+=f"{k}={v!r}\n"
for k,v in U.items():out+=f"UE_{k}={v!r}\n"
out+="OPA="+repr(tri.opa22(G.OPA))+"\n"
out+="KV.update(THV=35000.0,KPMV=0.5,SMINV=0.25,SRNV=0.6,NCK0V=0.42,NCKWV=0.15)\n"
open('/tmp/p23/plume_hlsl23.py','w').write(out)
print(len(U['FLIGHT']),U['FLIGHT'].count('[branch]'))
