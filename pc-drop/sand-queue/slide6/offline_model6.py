import numpy as np,math
cs=25.0
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hsh(a,b):return np.modf(np.sin(a*127.1+b*311.7)*43758.5453)[0]%1.0
def fr(x):return x-np.floor(x)
P=dict(TD=math.tan(math.radians(26))*cs,KD=0.24,DEC=0.99,HOP=0.98,GAIN=0.6,LM=60.0,TE=0.7*cs,KA=0.75,KG=0.5,TV=0.16,LP=0.25,LD=0.85)
def vnoise(X,Y,s,o=0.0):
    lx=X/s+o;ly=Y/s+o*1.7;ix=np.floor(lx);iy=np.floor(ly);fx=lx-ix;fy=ly-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    H=lambda a,b:fr(np.sin((ix+a)*127.1+(iy+b)*311.7)*43758.5453)
    return (H(0,0)*(1-fx)+H(1,0)*fx)*(1-fy)+(H(0,1)*(1-fx)+H(1,1)*fx)*fy
O8=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
def step(D,F,Mm,nat,ii,jj,X,Y,tb,P,sc=1.0,eight=True):
    h=nat+D;oS=np.zeros_like(D);iS=np.zeros_like(D);B=np.zeros_like(D);Fin=np.zeros_like(D);Fl=np.zeros_like(D)
    dirs=O8 if eight else O8[:4]
    for di,dj in dirs:
        dg=abs(di)+abs(dj)==2;dist=math.sqrt(2) if dg else 1.0
        kw=(P['KG'] if dg else P['KA']) if eight else 1.0
        hn=np.roll(h,(di,dj),(0,1));nn=np.roll(nat,(di,dj),(0,1));Fn=np.roll(F,(di,dj),(0,1))
        mi=ii*2+(-di);mj=jj*2+(-dj)
        h1=hsh(mi+tb*0.37,mj);vn=hsh(np.floor(mi/12.0),np.floor(mj/12.0)+5)
        Xm=X-dj*cs*0.5;Ym=Y-di*cs*0.5
        rl=vnoise(Xm,Ym,700.0,3.3) if eight else 0.5
        Te=P['TE']*(0.85+0.3*vn)*dist
        Fh=np.where(h>=hn,F,Fn);Dh=np.where(h>=hn,D,np.roll(D,(di,dj),(0,1)));fd=ss(0.25,0.6,Fh)*np.clip((Dh+P['LM'])/20.0,0,1)
        k=(0.2*(0.35+0.65*h1)*(1-fd)+P['KD']*fd)*sc*kw
        Td=P['TD']*(0.9+0.2*vn)*(1.0+P['TV']*(rl-0.5)*2.0 if eight else 1.0)*dist
        tO=np.maximum(Te,nat-nn)*(1-fd)+Td*fd;tI=np.maximum(Te,nn-nat)*(1-fd)+Td*fd
        fo=k*np.maximum(0,(h-hn)-tO);fi=k*np.maximum(0,(hn-h)-tI)
        oS+=fo;iS+=fi;B+=fd*(fi+fo);Fin=np.maximum(Fin,np.where(fi>0,Fn,0))
        if eight:
            hl=fr(np.sin((mi*1.3+tb*0.71)*91.7+mj*47.3)*43758.5453);Fl=np.maximum(Fl,np.where(hl<P['LP']*sc,Fn*P['LD'],0))
    D=D-oS+iS;fl=B/sc
    l=vnoise(X,Y,450.0);lob=np.clip((l-0.5)*1.6+0.5,0,1)
    F=np.maximum(F*P['DEC']**sc,np.maximum(np.minimum(np.clip(iS/sc*P['GAIN']*(0.15+1.7*lob),0,1),Fin*P['HOP']),Fl))
    hq=fr(np.sin((X+tb*1.37)*12.9898+Y*78.233)*43758.5453)
    M=np.clip(np.maximum(np.abs(Mm)-np.where(hq<sc/3.2,0.004,0.0),np.clip(fl*0.3,0,1)),0,1)
    Mm=np.where(fl*0.3>0.05,-np.maximum(M,0.01),M)
    return D,F,Mm
