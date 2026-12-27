import sys,numpy as np
sys.path.insert(0,'/tmp/p23');sys.path.insert(0,'/tmp/t21d')
import hl4 as hl
hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
import plume_hlsl23 as P,grains_hlsl21f as Gb
for name,M,code in (("t21f FLIGHT",Gb,Gb.UE_FLIGHT),):
    c="float4 INFO=float4(0,0,0,0);\n"+code
    c=M.fill(M.fillp(c,M.PK),M.KV,(0.4,0.5,0.6))
    n=1000;pix=dict(D=np.random.rand(n,2).astype(np.float32),E=np.random.rand(n,2).astype(np.float32),P=np.zeros((n,3)),CP=np.ones((n,3)),W0=np.zeros((n,3)),U=np.full((n,2),0.5,np.float32))
    prm={k:0.0 for k in M.INS if k not in pix}
    try:r=hl.run(c,M.INS,{},prm,pix=pix,npix=n);print(name,"compiles",r.shape)
    except Exception as e:print(name,"FAIL",str(e)[:600])

c=Gb.fill(Gb.fillp("float3 Q=float3(0.5,4.0,1.0);float4 Qw=float4(0.5,4.0,1.0,3.3);\n"+Gb.OPA.replace("Q.w","Qw.w").replace("Q.y","Qw.y").replace("Q.x","Qw.x"),Gb.PK),Gb.KV,(0.4,0.5,0.6))
print(c[:120])
