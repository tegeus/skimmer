import numpy as np,sys,math
sys.path.insert(0,'/tmp/p23');sys.path.insert(0,'/tmp/g21')
import hl4 as hl;hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
import plume_hlsl23 as G,turn
from PIL import Image,ImageDraw
from off2 import SUN,GS
from off2 import opa as opa_g
NQ=64000
def opa(u,v,q,pk):
    md=np.floor(q[3]);sdw=q[3]-md
    if md>25:
        vv=(v-0.5)*2;w=np.exp(-3*vv*vv);st=0.75+0.25*np.sin(vv*7+sdw*40);a1=np.clip((1-u)/0.45,0,1);a2=np.clip(u/0.25,0,1);tp=a1*a1*(3-2*a1)*a2*a2*(3-2*a2);return q[0]*w*tp*np.clip(st,0,1)
    if md>15:
        an=np.arctan2(v-0.5,u-0.5);r=np.hypot(u-0.5,v-0.5)*2*(1+0.28*np.sin(an*3+sdw*31)+0.18*np.sin(an*5+sdw*57));gx=np.floor(u*36);gy=np.floor(v*36);g=(np.sin(gx*12.9898+gy*78.233+sdw*97)*43758.55)%1
        g2=(np.sin(np.floor(u*11)*39.3+np.floor(v*11)*11.7+sdw*13)*24634.6)%1;t=np.clip((1-r)/0.85,0,1);sm=t*t*(3-2*t)
        return q[0]*sm*(0.4+0.6*(g>=0.4))*(0.7+0.3*g2)
    return opa_g(u,v,q,pk)
rg=np.random.default_rng(5);h=rg.random((NQ,3)).astype(np.float32)
Dq=h[:,:2];Eq=np.stack([h[:,2],(np.arange(NQ)+0.5)/NQ],-1).astype(np.float32)
def run(prm,ship,cam,vel,kv=None,pk=None):
    kv=dict(G.KV,**(kv or {}));pk=dict(G.PK,**(pk or {}))
    prm=dict(prm,VX=vel[0]*100,VY=vel[1]*100)
    base=dict(D=Dq,E=Eq,P=np.tile(np.array(ship)*100,(NQ,1)),CP=np.tile(np.array(cam)*100,(NQ,1)),W0=np.zeros((NQ,3)))
    cs=[]
    for u in ((0,0),(1,0),(1,1),(0,1)):
        cs.append(hl.run(G.fill(G.fillp(G.WPO,pk),kv,SUN),G.INS,{},prm,pix=dict(base,U=np.tile(np.array(u,np.float32),(NQ,1))),npix=NQ)[:,:3]/100)
    pix=dict(base,U=np.full((NQ,2),0.5,np.float32))
    Q=hl.run(G.fill(G.fillp(G.INFO3,pk),kv,SUN),G.INS,{},prm,pix=pix,npix=NQ)[:,:3]
    sd=hl.run(G.fill(G.fillp(G.DBG_Q,pk),kv,SUN),G.INS,{},prm,pix=pix,npix=NQ)
    return np.stack(cs,1),np.c_[Q,sd[:,1]],pk,sd[:,2]
def render(cs,Q,pk,cam,look,ship,shipf,W=960,H=540,fov=32,tag=""):
    cam=np.array(cam,float);fwd=np.array(look)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd);tf=np.tan(np.radians(fov))
    yy,xx=np.mgrid[0:H,0:W];dx=(xx-W/2)/(W/2)*tf;dy=-(yy-H/2)/(W/2)*tf
    ray=fwd+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gm=ray[...,2]<0
    gp=cam+ray*tg[...,None];img=np.zeros((H,W,3),np.float32);img[:]=[0.70,0.74,0.80]
    g=gp[gm];rip=np.sin(g[:,0]/0.35+np.sin(g[:,1]/3)*2)*0.025+np.sin(g[:,0]/1.3+g[:,1]/2.1)*0.02
    img[gm]=GS*(1+rip[:,None])
    def proj(p):
        v=p-cam;z=v@fwd;return np.stack([W/2+(v@rt)/z/tf*W/2,H/2-(v@up)/z/tf*W/2],-1),z
    sf=np.array([shipf[0],shipf[1],0.0]);sr=np.array([-shipf[1],shipf[0],0.0]);sp=np.array(ship,float)
    c3=np.array([sp+sf*6+sr*7,sp+sf*6-sr*7,sp-sf*8-sr*7,sp-sf*8+sr*7]);q,zs=proj(c3)
    vis=(Q[:,0]>0.002)&(cs[:,0,2]>-500)
    idx=np.where(vis)[0];cen=cs[idx].mean(1);_,z=proj(cen);idx=idx[np.argsort(-z)]
    n=0;shipdone=False;zship=zs.mean()
    import PIL.ImageDraw
    for i in list(idx)+[None]:
        if i is not None:
            p,zz=proj(cs[i])
        if (i is None or zz.mean()<zship) and not shipdone and zs.min()>2:
            im0=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8));PIL.ImageDraw.Draw(im0).polygon([tuple(v) for v in q],fill=(45,45,50));img=np.asarray(im0).astype(np.float32)/255;shipdone=True
        if i is None:break
        if zz.min()<2:continue
        x0=int(p[:,0].min());x1=int(p[:,0].max())+2;y0=int(p[:,1].min());y1=int(p[:,1].max())+2
        if x1<0 or y1<0 or x0>=W or y0>=H or (x1-x0)*(y1-y0)>60000:continue
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,W);y1=min(y1,H)
        gy,gx=np.mgrid[y0:y1,x0:x1]+0.5
        a=p[1]-p[0];b=p[3]-p[0];det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-9:continue
        rx=gx-p[0,0];ry=gy-p[0,1];u=(rx*b[1]-ry*b[0])/det;v=(a[0]*ry-a[1]*rx)/det
        m=(u>=0)&(u<=1)&(v>=0)&(v<=1)
        al=np.where(m,opa(u,v,Q[i],pk),0).astype(np.float32)
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-al[...,None])+(GS*Q[i,2]).astype(np.float32)*al[...,None];n+=1
    im=Image.fromarray((np.clip(img,0,1)**(1/1.15)*255).astype(np.uint8));d=ImageDraw.Draw(im)
    d.text((6,6),tag+f"  ({n} streaks drawn)",fill=(255,255,0));return im
import boost,grains_hlsl as G21,off2
for _k in ("WPO","INFO3","DBG_Q"):setattr(G21,_k,boost.patch(getattr(G21,_k))[0])
G21.INS=G21.INS+["QS","QK","QT1"]
def t21(V,qs,cam,side):
    r0=off2.hl.run
    def rr(code,ins,tex,prm,**kw):
        prm=dict(prm,QS=qs,QK=0.0,QT1=prm["TT"],HY=1500.0*side);return r0(code,ins,tex,prm,**kw)
    off2.hl.run=rr
    try:cs,Q,pk=off2.run(V,cam)
    finally:off2.hl.run=r0
    return cs,Q
def frame(P,prm,tq,mode,kv=None,dist=None):
    i=int(round(tq/(P["t"][1]-P["t"][0])));i=min(i,len(P["t"])-1)
    sh=np.r_[P["x"][i],1.5];f=P["f"][i];vel=P["V"][i]*f
    if mode=="chase":
        cam=sh+np.r_[-f*70,0]+np.r_[-f[1],f[0],0]*12*P["side"]*0+np.r_[0,0,28];look=sh+np.r_[f*30,0]+np.r_[0,0,2]
    else:
        cs0,Q0,_,_=run(dict(prm,TT=100.0+tq),sh,sh+np.r_[0,0,3000],vel,kv);vv=Q0[:,0]>0.002;cen=cs0[vv].mean(1)[:,:2].mean(0)
        dv=cen-sh[:2];dv/=np.linalg.norm(dv);cam=np.r_[cen-dv*(dist or 500.0),30.0];look=np.r_[cen,50.0]
    TT=100.0+tq;p=dict(prm,TT=TT)
    cs,Q,pk,lnd=run(p,sh,cam,vel,kv)
    if mode=="chase":
        th=math.atan2(f[1],f[0]);c,s_=math.cos(-th),math.sin(-th);Rm=np.array([[c,-s_,0],[s_,c,0],[0,0,1]])
        loc=lambda X:(X-sh)@Rm.T
        cs=loc(cs.reshape(-1,3)).reshape(cs.shape);cam=loc(cam);look=loc(look)
        cur=int(prm["PCUR"]);Sx=prm[f"P{cur}S"] if TT-prm["PCT1"]<1.0 else 0.0;Sx*=max(0.0,1.0-(TT-prm["PCT1"]))
        c2,Q2=t21(float(P["V"][i]),float(Sx),tuple(cam),P["side"])
        cs=np.concatenate([cs,c2]);Q=np.concatenate([Q,Q2]);sh=np.zeros(3);f=np.array([1.0,0.0])
    return render(cs,Q,pk,cam,look,sh,f,tag=f"{mode} t={tq-P['pre']:.1f}s after turn start, ship {P['V'][i]:.0f} m/s"+(f", camera {dist or 500:.0f} m from plume centre" if mode=="back" else ""))
if __name__=="__main__":
    out=sys.argv[1];kv=eval(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2] else None;pa=eval(sys.argv[3]) if len(sys.argv)>3 else dict(V0=300,V1=220,wdeg=80)
    P=turn.path(**pa);prm,info=turn.bp3(P);print(info)
    ims=[frame(P,prm,P["pre"]+0.8,"chase",kv),frame(P,prm,P["pre"]+1.6,"chase",kv),frame(P,prm,P["pre"]+2.0,"back",kv),frame(P,prm,P["pre"]+4.0,"back",kv),frame(P,prm,P["pre"]+6.0,"back",kv),frame(P,prm,P["pre"]+8.0,"back",kv,dist=350.0)]
    S=Image.new('RGB',(1920,1620))
    for k,im in enumerate(ims):S.paste(im,((k%2)*960,(k//2)*540))
    S.save(out,quality=85)
