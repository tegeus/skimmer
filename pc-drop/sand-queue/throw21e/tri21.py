import sys,numpy as np
sys.path.insert(0,'/tmp/t21e');sys.path.insert(0,'/tmp/p23');sys.path.insert(0,'/tmp/g21b');sys.path.insert(0,'/tmp/hl')
import off2,hl,offtri,grains_hlsl21e as G,off3
from PIL import Image
NQ=80000
def run(V,cam,kv,TT=100.0,dig=1.5,depth=150.0):
    kv=dict(G.KV,**(kv or {}));pk=dict(G.PK);Vc=V*100
    prm=dict(VX=Vc,VY=0.0,WZ=-depth,WD=depth,DRY=1.0,TT=TT,CS=TT-dig,LD=TT,PS=-50,PE=-49,HX=0.0,HY=-1500.0,HZ=-depth,HD=depth,HVX=Vc,HVY=0.0,PX=0,PY=0,PZ=0,PD=0,PVX=0,PVY=0,QW=float(__import__("os").environ.get("QW","1.5")))
    base=dict(D=off2.Dq,E=off2.Eq,P=np.tile(np.array((0,0,1.5))*100,(NQ,1)),CP=np.tile(np.array(cam)*100,(NQ,1)),W0=np.zeros((NQ,3)))
    cs=offtri.corners(hl,G.fill(G.fillp(G.WPO,pk),kv,off2.SUN),G.INS,prm,base,NQ)
    pix=dict(base,U=np.full((NQ,2),0.5,np.float32))
    Q=hl.run(G.fill(G.fillp(G.INFO3,pk),kv,off2.SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,:3]
    sd=hl.run(G.fill(G.fillp(G.DBG_Q,pk),kv,off2.SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,1]
    return cs,np.c_[Q,sd],pk
if __name__=="__main__":
    V=float(sys.argv[1]);out=sys.argv[2];kv=eval(sys.argv[3]) if len(sys.argv)>3 else {}
    cam,look=off3.gamecam();cs,Q,pk=run(V,cam,kv)
    sh=[[4,-7,1.5],[4,7,1.5],[-8,7,1.5],[-8,-7,1.5]]
    offtri.render(cs,Q,pk,cam,look,off2.opa,off2.GS,fov=45,tag=f"{V:.0f} m/s triangles {kv}",ship=sh).save(out,quality=85)
