import sys,math,numpy as np,pandas as pd,os
sys.path.insert(0,'/tmp/sp1');import hl,sandplume_hlsl as H
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
hl.VEC.update({'U':2,'E':2,'CP':3,'W0':3,'OP':3})
d=pd.read_csv('/mnt/project-files/dune350_mpc.csv')
SUN=np.array([-0.723,0.506,0.469]);SUN/=np.linalg.norm(SUN)
BG=(np.asarray(Image.open('/tmp/b3/bg_game.jpg').convert('RGB')).astype(np.float32)/255)**2.2;Hd,Wd=BG.shape[:2]
GC=np.median(BG[300:].reshape(-1,3),0)
NQ=H.NQ;Eq=np.stack([np.zeros(NQ),(np.arange(NQ)+0.5)/NQ],1).astype(np.float32)
BRIDGE=float(os.environ.get('BRIDGE','0.5'))
def slots_at(t):
    st=dict(cur=0,on=0,ws=0.0,lastdig=-9);C=None;sl=[dict(X0=0,Y0=0,DX=0,DY=0,VX=0,VY=0,W=0,T0=0,T1=0,S=0,Z=0,K=0) for _ in range(16)];pv=None
    for j in range(len(d)):
        r=d.iloc[j];T=r.ThrT
        if T>t+1e-9:break
        vx,vy=r.VelX,r.VelY;sp=math.hypot(vx,vy)
        if pv is not None:
            dt=max(r['dt'],1e-3);W=(pv[0]*vy-pv[1]*vx)/max(sp*math.hypot(*pv),1)/dt;W=max(-5,min(5,W));W=st['ws']+(W-st['ws'])*0.35;st['ws']=W
        else:W=0.0
        pv=(vx,vy)
        if r.WingDig>20:st['lastdig']=T
        dug=(T-st['lastdig'])<=BRIDGE
        S=min(max((sp-15000)/20000,0),1)*min(max((abs(W)-0.70)/0.87,0),1)*(1 if dug else 0);q=S>0.05
        cont=C is not None and st['on']>0.5 and q and (T-C['T0'])<0.5 and (T-C['T0']<0.25 or abs(W-C['W'])<0.3*abs(C['W']))
        if q and not cont:
            st['cur']=(st['cur']+1)%16;C=dict(X0=r.WingX,Y0=r.WingY,DX=r.WingX-r.ActShipX,DY=r.WingY-r.ActShipY,VX=vx,VY=vy,W=W,T0=T,T1=T,S=S,Z=r.WingZ+r.WingDig if r.WingDig>0 else C['Z'] if C else r.WingZ,K=0)
        elif q:C['T1']=T;C['S']=max(C['S'],S)
        if C is not None:sl[st['cur']]=dict(C)
        st['on']=1 if q else 0
    return st,C,sl
BRx=float(os.environ.get('BRX','1.0'))
def render(t,kv,name,CAP=1.05,SHK=0.5,DARK=0.5,CAM=None):
    i=int(np.argmin(abs(d.t.values-t)));r=d.iloc[i]
    prm=dict(SPON=1.0,SX=r.ShipX,SY=r.ShipY,T=r.ThrT,PCUR=r.PlCur,PCT0=r.PlC_T0,PCT1=r.PlC_T1,FILL=0.0)
    for s in range(16):
        for j,k in enumerate(H.F):prm[f"a{s*12+j}"]=float(r[f"Pl{s}_{k}"])
    cam=np.array([r.CamX,r.CamY,r.CamZ]);ship=np.array([r.ActShipX,r.ActShipY,r.ShipZ])
    base=dict(E=Eq,CP=np.tile(cam,(NQ,1)),W0=np.zeros((NQ,3)),OP=np.tile(ship,(NQ,1)),U=np.full((NQ,2),0.5,np.float32))
    run=lambda c:hl.run(H.fill(c,kv,SUN),H.INS,{},prm,pix=base,npix=NQ)[:,:3]
    P=run(H.DBG_P);I=run(H.DBG_I);Sg=run(H.DBG_S);Rw=run(H.DBG_W)[:,0];QW=hl.run(H.fill(H.DBG_Q,kv,SUN),H.INS,{},prm,pix=base,npix=NQ)[:,0]
    vis=I[:,0]>0.002;P,I,Sg,Rw,QW=P[vis],I[vis],Sg[vis],Rw[vis],QW[vis]
    cyaw,cpit,cfov=r.CamYaw,r.CamPitch,r.CamFOV
    if CAM is not None:
        cam=np.array(CAM['p'],float);cyaw,cpit,cfov=CAM['yaw'],CAM['pitch'],CAM['fov']
    cy,cp=math.radians(cyaw),math.radians(cpit);f=np.array([math.cos(cp)*math.cos(cy),math.cos(cp)*math.sin(cy),math.sin(cp)]);rt=np.array([-math.sin(cy),math.cos(cy),0]);up=np.array([-math.sin(cp)*math.cos(cy),-math.sin(cp)*math.sin(cy),math.cos(cp)])
    tf=math.tan(math.radians(cfov/2))
    def proj(p):
        q=p-cam;z=q@f;return np.stack([Wd/2+(q@rt)/z/tf*Wd/2,Hd/2-(q@up)/z/tf*Wd/2],-1),z
    gz=np.nanmedian([float(d.iloc[j].Pl0_Z) for j in [i]]) if False else None
    Zg=np.array([prm[f"a{s*12+10}"] for s in range(16)]);Zg=np.median(Zg[Zg!=0]) if (Zg!=0).any() else ship[2]-600
    lit=I[:,2];h=np.clip((P[:,2]-Zg)/3000,0,1)
    col=GC[None]*np.maximum(kv['DARKV']+(kv['CAPV']-kv['DARKV'])*np.clip(lit,0,1),kv.get('FLRV',0.0))[:,None]*BRx;col[lit<0]=GC*kv.get('SHCV',0.0)
    K_=kv
    def splat(Pt,Sgt,od0,cc,Qy=None,Qw=None):
        OD=np.zeros((Hd,Wd),np.float32);LU=np.zeros((Hd,Wd,3),np.float32)
        L=np.linalg.norm(Sgt,axis=1)+1e-3;ax=Sgt/L[:,None];dv=Pt-cam;dv/=np.linalg.norm(dv,axis=1,keepdims=True)
        ay=np.cross(ax,dv);ay/=np.linalg.norm(ay,axis=1,keepdims=True)+1e-6
        A=Pt-ax*Rw[:,None]-ay*1.5*Rw[:,None];B=Pt-ax*Rw[:,None]+ay*1.5*Rw[:,None];C=Pt-ax*Rw[:,None]+Sgt
        (sa,za),(sb,zb),(sc,zc)=proj(A),proj(B),proj(C)
        UV=np.array([[0,0],[0,1],[1,0.5]],float)
        for k in np.where((za>150)&(zb>150)&(zc>150))[0]:
            xs=np.array([sa[k,0],sb[k,0],sc[k,0]]);ys=np.array([sa[k,1],sb[k,1],sc[k,1]])
            x0,x1=int(max(np.floor(xs.min()),0)),int(min(np.ceil(xs.max()),Wd-1));y0,y1=int(max(np.floor(ys.min()),0)),int(min(np.ceil(ys.max()),Hd-1))
            if x1<x0 or y1<y0 or (x1-x0+1)*(y1-y0+1)>400000:continue
            M=np.array([[xs[1]-xs[0],xs[2]-xs[0]],[ys[1]-ys[0],ys[2]-ys[0]]])
            if abs(np.linalg.det(M))<1e-3:continue
            Mi=np.linalg.inv(M);yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
            l1=Mi[0,0]*(xx+0.5-xs[0])+Mi[0,1]*(yy+0.5-ys[0]);l2=Mi[1,0]*(xx+0.5-xs[0])+Mi[1,1]*(yy+0.5-ys[0]);l0=1-l1-l2
            m=(l0>=0)&(l1>=0)&(l2>=0)
            if not m.any():continue
            Ux=l2[m]*1.0;Uy=l1[m]*1.0+l2[m]*0.5
            dU=np.abs(np.array([[0,1],[1,0.5]]).T@Mi)
            fw=np.maximum(dU.sum(1),1e-5)
            Ng=np.clip(2.0**np.round(np.log2(1.0/(K_['GPXV']*fw))),1,512)
            Qy_=Qy[k];Qw_=Qw[k]
            w=np.maximum(1-Ux,0.06);dy=(Uy-0.5)*3/w;Lq=Qy_+2;t=Ux*Lq-1
            o=od0[k]*np.exp(-2.2*dy*dy)*np.clip(1+t,0,1)*np.clip((Lq-1-t)*0.7+0.3,0,1)
            dsh=np.clip(1-np.abs(((t*0.5+Qw_)%1)*2-1)*1.6,0,1);o=o*(1+(dsh*1.6-1)*np.clip((Lq-3)*0.25,0,1))
            gcx=np.floor(Ux*Ng[0]);gcy=np.floor(Uy*Ng[1]);gfx=(Ux*Ng[0])%1-0.5;gfy=(Uy*Ng[1])%1-0.5
            gh=(np.sin(gcx*12.9898+gcy*78.233+Qw_*91.7)*43758.5453)%1;gh2=(gh*17.13+0.31)%1
            gon=(gh<K_['GDENV'])&(np.hypot(gfx+(gh2-0.5)*0.3,gfy+((gh*7.7)%1-0.5)*0.3)<0.45)
            gfa=np.clip(min(Ng)/3-0.34,0,1);gm=K_['GDENV']*0.6*(1-gfa)+gon*gfa
            o=np.clip(o*(1+(gm*K_['GBOOSTV']-1)*K_['GRAINV']),0,0.98)
            br=1+(0.55+0.75*gh2-1)*K_['GRAINV']*gfa
            od=-np.log(1-o);ry,rx=yy[m],xx[m]
            np.add.at(OD,(ry,rx),od);np.add.at(LU,(ry,rx),od[:,None]*cc[k][None]*br[:,None])
        return OD,LU
    hgt=np.maximum(P[:,2]-Zg,0)[:,None];Ps=P-hgt*np.r_[SUN[:2]/SUN[2],1.0][None]*np.array([1,1,1.0]);Ps[:,2]=Zg
    img=BG.copy()
    if CAM is not None:
        yy=np.arange(Hd)[:,None,None];hz=Hd/2-math.tan(cp)/tf*Wd/2
        sky=np.array([0.42,0.55,0.75])*0.9;img=np.where(yy<hz,sky[None,None]*(0.8+0.2*np.clip((hz-yy)/hz,0,1)),GC[None,None]*(0.85+0.15*np.clip((yy-hz)/(Hd-hz),0,1))).astype(np.float32)*np.ones((Hd,Wd,3),np.float32)
    OD,LU=splat(P,Sg,I[:,0],col,I[:,1],QW)
    a=1-np.exp(-OD);cc=LU/np.maximum(OD,1e-6)[...,None]
    img=img*(1-a[...,None])+cc*a[...,None]
    out=Image.fromarray((np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8));dr=ImageDraw.Draw(out)
    nf=np.array([math.cos(math.radians(r.Yaw)),math.sin(math.radians(r.Yaw)),0]);s_,z=proj(np.array([ship,ship+nf*1500]))
    if (z>0).all():dr.line([tuple(s_[0]),tuple(s_[1])],fill=(150,155,162),width=max(3,int(300/z[0]/tf*Wd*0.5)))
    dr.text((6,6),name+'  t%.2f dig %.0f  covers %.0f%%'%(r.t,r.WingDig,100*(a>0.3).mean()),fill=(255,255,0));return out
if __name__=='__main__':
    var=sys.argv[1];kv=dict(H.KV,**eval(var));ims=[render(t,kv,'sandplume1 '+var,**eval(sys.argv[3] if len(sys.argv)>3 else '{}')) for t in eval(os.environ.get("TIMES","(1.14,1.54,2.2,3.0)"))]
    W=Image.new('RGB',(Wd*2,Hd*2))
    for j,im in enumerate(ims):W.paste(im,((j%2)*Wd,(j//2)*Hd))
    W.save(sys.argv[2],quality=86)
