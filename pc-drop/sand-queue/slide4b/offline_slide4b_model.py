import numpy as np,math,sys
cs=25.0
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def hsh(a,b):return np.modf(np.sin(a*127.1+b*311.7)*43758.5453)[0]%1.0
P=dict(TD=math.tan(math.radians(26))*cs,KD=0.24,DEC=0.99,HOP=0.98,GAIN=0.6,LM=60.0,TE=0.7*cs)
def step(D,F,nat,ii,jj,tb,P,sc=1.0):
    h=nat+D;oS=np.zeros_like(D);iS=np.zeros_like(D);B=np.zeros_like(D);Fin=np.zeros_like(D)
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
        hn=np.roll(h,(di,dj),(0,1));nn=np.roll(nat,(di,dj),(0,1));Fn=np.roll(F,(di,dj),(0,1))
        mi=ii*2+(-di);mj=jj*2+(-dj)
        h1=hsh(mi+tb*0.37,mj);vn=hsh(np.floor(mi/12.0),np.floor(mj/12.0)+5)
        Te=P['TE']*(0.85+0.3*vn)
        Fh=np.where(h>=hn,F,Fn);Dh=np.where(h>=hn,D,np.roll(D,(di,dj),(0,1)));fd=ss(0.25,0.6,Fh)*np.clip((Dh+P['LM'])/20.0,0,1)
        k=(0.2*(0.35+0.65*h1)*(1-fd)+P['KD']*fd)*sc
        Td=P['TD']*(0.9+0.2*vn)
        tO=np.maximum(Te,nat-nn)*(1-fd)+Td*fd;tI=np.maximum(Te,nn-nat)*(1-fd)+Td*fd
        oS+=k*np.maximum(0,(h-hn)-tO);fi=k*np.maximum(0,(hn-h)-tI);iS+=fi;B+=fd*(fi+k*np.maximum(0,(h-hn)-tO));Fin=np.maximum(Fin,np.where(fi>0,Fn,0))
    D=D-oS+iS
    lob=hsh(np.floor(jj/10.0)*3.1,np.floor(ii/40.0)+9.0)
    F=np.maximum(F*P['DEC']**sc,np.minimum(np.clip(iS/sc*P['GAIN']*(0.15+1.7*lob),0,1),Fin*P['HOP']))
    return D,F,B/sc
