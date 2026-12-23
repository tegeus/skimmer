TIPV=True
import math,numpy as np,sys
exec(open('/tmp/rp/replay.py').read().split('ims=[]')[0])
from PIL import Image,ImageDraw
def nzf(qx,qy):return np.sin(qx*0.031+np.sin(qy*0.027)*2.0)*np.sin(qy*0.043+qx*0.019)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
pose_=pose
def pose(tt):
    P=pose_(tt);P2=pose_(tt-0.004);P['vt']=(P['A']-P2['A'])/0.004;return P
def cut6(qx,qy,P,WD,step=None):
    A,S,F,U,v=P['A'],P['S'],P['F'],P['U'],P['v'];V=float(np.hypot(*v))
    if U[2]<=0 or WD<=2:return None
    vt=P.get('vt',v) if TIPV else v;Vt=float(np.hypot(*vt));u2=vt/Vt if Vt>1 else F;u=F+(u2-F)*min(V/600.0,1.0);u=u/np.linalg.norm(u)
    nI=-S-u*np.dot(-S,u);nl=np.linalg.norm(nI)
    if nl>0.05:nI=nI/nl
    else:
        pr=np.array([-u[1],u[0]]);nI=pr*np.sign(np.dot(pr,-S)+1e-4)
    rd=math.degrees(math.acos(min(max(U[2],0),1)));kb=min(max((rd-15)/35,0),1)
    p=min(WD/120.0,1.0);mv=0.35+0.65*min(V/2000.0,1.0)
    Wb=(700+(320-700)*kb)*(0.6+0.4*p)*mv;dmax=(55+(150-55)*kb)*math.sqrt(p)*mv
    swl=min(V*0.09,3000.0) if step is None else min(step*1.3+50.0,V*0.09+50.0)
    dx=qx-A[0];dy=qy-A[1];s=dx*u[0]+dy*u[1];l=dx*nI[0]+dy*nI[1]
    nz=nzf(qx,qy);c=0.32+0.18*kb;ex=4.0+(1.15-4.0)*kb
    ht=0.5*(0.6+0.4*kb);hi=0.5*(1.3-0.3*kb)
    x=l/(Wb*(1+0.08*nz));inS=(s>=-swl-150)&(s<=150)
    h=np.where(x<c,ht,hi);f=1-np.clip(np.abs(x-c)/h,0,1)**ex
    cut=np.where(inS&(np.abs(x-c)<h),-dmax*f*(1+0.12*nz),0.0)
    ed=np.where(x<c,(c-ht)-x,x-(c+hi))*Wb;bw2=150+(120-150)*kb+0.5*dmax
    b=np.clip(1-np.abs(ed-0.4*bw2)/(0.6*bw2),0,1);b=b*b*(3-2*b);sd=np.where(x<c,1.3,0.8)
    berm=np.where(inS&(ed>0),np.minimum(0.4*dmax*b*sd*(0.75+0.25*nz),120),0.0)
    return cut,berm
def relax2(D,cs=25.0,n=300):
    for _ in range(n):
        for ax in (0,1):
            d=np.diff(D,axis=ax);ex=np.sign(d)*np.maximum(0,np.abs(d)-0.7*cs)*0.135
            if ax==0:D[:-1]+=ex;D[1:]-=ex
            else:D[:,:-1]+=ex;D[:,1:]-=ex
    return D
def run6(path,fps,WDf,cs=25.0,box=None):
    x0,x1,y0,y1=box;gx=np.arange(x0,x1,cs);gy=np.arange(y0,y1,cs);qx,qy=np.meshgrid(gx,gy);D=np.zeros_like(qx)
    for tt in np.arange(path[0],path[1],1.0/fps):
        P=pose(tt) if callable(pose) else None;r=fn6(P,tt) if False else None
        c=cut6(qx,qy,P,WDf(tt,P),step=float(np.hypot(*P['v']))/fps)
        if c is None:continue
        cut,berm=c;D=np.minimum(D,np.where(cut<-1,cut,D));D=np.where((berm>0)&(D>-10)&(cut>=-1),np.maximum(D,berm),D)
    return D
