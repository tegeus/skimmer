import sys,re
sys.path.insert(0,'/tmp/t21b')
import grains_hlsl as G
sys.path.insert(0,'/tmp/p23');import tri
L=G.COMMON.strip('\n').split('\n')
c1=re.search(r"float c1=[^;]*;",G.COMMON).group(0);c3=re.search(r"float c3=[^;]*;",G.COMMON).group(0)
cl=[l for l in L if l.startswith('float c1=') or l.startswith('float c4=') or l.startswith('float c7=')]
assert len(cl)==3
rest_c='\n'.join(cl).replace(c1,'').replace(c3,'')
out=[]
for l in L:
    if l in cl:continue
    if l.startswith('float gi='):
        out.append("float gi=floor(E.y*80000.0);float okq=1.0;\n@BR@if(gi>NGV-0.5)RET_HIDE");continue
    if l.startswith('float ci='):
        out.append(l+"\n"+c1);continue
    if l.startswith('float on='):
        a,b=l.split(';float nS=')
        out.append(c3+"\n@BR@if(c3>saturate(I*RKV)||I<0.0005)RET_HIDE\nfloat on=1.0;float nS="+b+"\n"+rest_c);continue
    out.append(l)
BODY='\n'.join(out)+'\n'
BODY=BODY.replace('float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY);','float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*saturate((abs(QW)-TW0V)/TWRV));',1)
assert 'TK0V' in BODY
BODY=BODY+'al*=saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV);\n'
HIDE="return float3(P.x,P.y,P.z-100000.0)-W0;"
END_W=G.WPO[len(G.COMMON):]
assert END_W.startswith("\nif(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;")
END_W=tri.wpo21(END_W.replace("if(vis*al<0.002)"+HIDE,"if(vis*al<0.002)RET_HIDE"))
INFOX="float4(vis*min(al,1.0),Lp/Rw,Fc,min(nS+floor(3.0*kB+0.5),8.0)+0.9*h5)"
def mk(rh,tail,ue):return (BODY+tail).replace("RET_HIDE",rh).replace("@BR@","[branch]" if ue else "")
def codes(ue):
    H0="{INFO=float4(0,0,0,0);"+HIDE+"}"
    return dict(FLIGHT=mk(H0,"INFO="+INFOX+";"+END_W.replace("RET_HIDE",H0),ue),WPO=mk(HIDE,END_W.replace("RET_HIDE",HIDE),ue),
    INFO=mk("return float4(0,0,0,0);","return "+INFOX+";\n",ue),INFO3=mk("return float3(0,0,0);","return float3(vis*min(al,1.0),Lp/Rw,Fc);\n",ue),
    DBG_Q=mk("return float3(0,0,0);","return float3(Lp/Rw,min(nS+floor(3.0*kB+0.5),8.0)+0.9*h5,0);\n",ue))
src=open('/tmp/t21b/grains_hlsl.py').read()
o=src+"\n# ---- 21b: early-out, one node\n"
for k,v in codes(False).items():o+=f"{k}={v!r}\n"
for k,v in codes(True).items():o+=f"UE_{k}={v!r}\n"
o+="INS=INS+['QW']\nPK.update(SBW=1.0,SBL=4.0)\n"
o+="OPA="+repr(tri.opa21(G.OPA))+"\nKV.update(FWLV=0.45,FWHV=0.45,UPLV=0.5,UPHV=0.45,NCK0V=0.42,NCKWV=0.15,TK0V=0.35,TW0V=0.25,TWRV=1.05)\n"
open('/tmp/t21b/grains_hlsl21b.py','w').write(o);print("ok",len(codes(True)['FLIGHT']))
