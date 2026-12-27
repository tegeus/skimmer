import numpy as np,sys,math
sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/tmp/g21')
import hl;hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
import grains_hlsl as G
from PIL import Image,ImageDraw
EL=math.radians(28);AZ=math.radians(150)
SUN=np.array([math.cos(EL)*math.cos(AZ),math.cos(EL)*math.sin(AZ),math.sin(EL)])
ALB=np.array([0.66,0.50,0.34]);GS=ALB*(0.42+1.05*SUN[2])
NQ=80000
rg=np.random.default_rng(5);h=rg.random((NQ,3)).astype(np.float32)
Dq=h[:,:2];Eq=np.stack([h[:,2],(np.arange(NQ)+0.5)/NQ],-1).astype(np.float32)
def run(V,cam,TT=100.0,dig=1.5,depth=150.0,kv=None,pk=None,ship=(0,0,1.5)):
    kv=dict(G.KV,**(kv or {}));pk=dict(G.PK,**(pk or {}));Vc=V*100
    prm=dict(VX=Vc,VY=0.0,WZ=-depth,WD=depth,DRY=1.0,TT=TT,CS=TT-dig,LD=TT,PS=-50,PE=-49,HX=0.0,HY=-1500.0,HZ=-depth,HD=depth,HVX=Vc,HVY=0.0,PX=0,PY=0,PZ=0,PD=0,PVX=0,PVY=0)
    base=dict(D=Dq,E=Eq,P=np.tile(np.array(ship)*100,(NQ,1)),CP=np.tile(np.array(cam)*100,(NQ,1)),W0=np.zeros((NQ,3)))
    cs=[]
    for u in ((0,0),(1,0),(1,1),(0,1)):
        pix=dict(base,U=np.tile(np.array(u,np.float32),(NQ,1)))
        cs.append(hl.run(G.fill(G.fillp(G.WPO,pk),kv,SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,:3]/100)
    pix=dict(base,U=np.full((NQ,2),0.5,np.float32))
    Q=hl.run(G.fill(G.fillp(G.INFO3,pk),kv,SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,:3]
    sd=hl.run(G.fill(G.fillp(G.DBG_Q,pk),kv,SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,1]
    return np.stack(cs,1),np.c_[Q,sd],pk
def opa(u,v,q,pk):
    KL=q[1]+3+pk["SBL"];t=u*KL-1.5;y=(v-0.5)*(3+2*pk["SBW"]);tr=np.ones_like(u)
    nS=np.floor(q[3]);sdw=q[3]-nS
    for i in range(int(pk["SBN"])):
        o=((np.sin(np.float32(sdw*91.7+i*17.13))*43758.55)%1*2-1)*pk["SBW"];sh=((np.sin(np.float32(sdw*37.3+i*29.71))*24634.6)%1)*pk["SBL"]
        Lr=0.55+0.45*((np.sin(np.float32(sdw*53.1+i*11.3))*31415.9)%1);tt=t-sh;dx=np.maximum(np.maximum(-tt,tt-q[1]*Lr),0);dy=y-o;tr*=1-(q[0] if i<nS else 0)*np.exp(-2.2*(dx*dx+dy*dy))
    return 1-tr
def render(cs,Q,pk,cam,look,W=960,H=540,fov=32,tag=""):
    cam=np.array(cam,float);fwd=np.array(look)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd);tf=np.tan(np.radians(fov))
    yy,xx=np.mgrid[0:H,0:W];dx=(xx-W/2)/(W/2)*tf;dy=-(yy-H/2)/(W/2)*tf
    ray=fwd+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gm=ray[...,2]<0
    gp=cam+ray*tg[...,None];img=np.zeros((H,W,3));img[:]=[0.70,0.74,0.80]
    g=gp[gm];rip=np.sin(g[:,0]/0.35+np.sin(g[:,1]/3)*2)*0.025+np.sin(g[:,0]/1.3+g[:,1]/2.1)*0.02
    img[gm]=GS*(1+rip[:,None])
    def proj(p):
        v=p-cam;z=v@fwd;return np.stack([W/2+(v@rt)/z/tf*W/2,H/2-(v@up)/z/tf*W/2],-1),z
    vis=(Q[:,0]>0.002)&(cs[:,0,2]>-500)
    idx=np.where(vis)[0];cen=cs[idx].mean(1);_,z=proj(cen);idx=idx[np.argsort(-z)]
    n=0
    for i in idx:
        p,zz=proj(cs[i])
        if zz.min()<2:continue
        x0=int(p[:,0].min());x1=int(p[:,0].max())+2;y0=int(p[:,1].min());y1=int(p[:,1].max())+2
        if x1<0 or y1<0 or x0>=W or y0>=H or (x1-x0)*(y1-y0)>60000:continue
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,W);y1=min(y1,H)
        gy,gx=np.mgrid[y0:y1,x0:x1]+0.5
        a=p[1]-p[0];b=p[3]-p[0];det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-9:continue
        rx=gx-p[0,0];ry=gy-p[0,1];u=(rx*b[1]-ry*b[0])/det;v=(a[0]*ry-a[1]*rx)/det
        m=(u>=0)&(u<=1)&(v>=0)&(v<=1)
        al=np.where(m,opa(u,v,Q[i],pk),0)
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-al[...,None])+(GS*Q[i,2])*al[...,None];n+=1
    im=Image.fromarray((np.clip(img,0,1)**(1/1.15)*255).astype(np.uint8));d=ImageDraw.Draw(im)
    c3=[np.array(p) for p in ([4,-7,1.5],[4,7,1.5],[-8,7,1.5],[-8,-7,1.5])];q,_=proj(np.array(c3));d.polygon([tuple(v) for v in q],fill=(45,45,50))
    d.text((6,6),tag+f"  ({n} quads drawn)",fill=(255,255,0));return im
VIEWS=dict(chase=((-70.0,12,30),[0,-6,2]),john=((30.0,34,16),[-28,-12,5]))
if __name__=="__main__":
    V=float(sys.argv[1]);vw=sys.argv[2];out=sys.argv[3];kv=eval(sys.argv[4]) if len(sys.argv)>4 else None;pk=eval(sys.argv[5]) if len(sys.argv)>5 else None
    cam,look=VIEWS[vw];cs,Q,pk=run(V,cam,kv=kv,pk=pk)
    render(cs,Q,pk,cam,look,tag=f"throw21 shader {V:.0f} m/s {vw} {kv or ''} {pk}").save(out,quality=85)
