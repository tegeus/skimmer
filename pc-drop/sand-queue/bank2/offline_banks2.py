import numpy as np,sys
K=float(sys.argv[1])
from PIL import Image
def vh(c):return np.modf(np.sin(c[...,0]*127.1+c[...,1]*311.7)*43758.5453)[0]%1
def vn(p):
    i=np.floor(p);f=p-i;s=f*f*(3-2*f)
    a=vh(i);b=vh(i+[1,0]);c=vh(i+[0,1]);d=vh(i+[1,1])
    return (a*(1-s[...,0])+b*s[...,0])*(1-s[...,1])+(c*(1-s[...,0])+d*s[...,0])*s[...,1]
cs=25.0;Lx,Ly=4000,1600
x=np.arange(0,Ly,cs/2)-Ly/2;y=np.arange(0,Lx,cs/2)
X,Y=np.meshgrid(x,y);q=np.stack([X,Y+12345],-1)
nz=(vn(q/800.0)+0.5*vn(q/330.0+[5.1,2.3]))/0.75-1.0
dmax=90.0;Wb=500.0;c=0.4;ht=0.4;hi=0.55;xt=0.8*dmax/(0.62*Wb);V=20000
Ac=dmax*Wb*(ht+hi+2*xt)*0.55*1.3*0.45;ht+=xt;hi+=xt
xl=X/(Wb*(1+0.04*nz))+c
def prof(new):
    H=np.zeros_like(X)
    hh=np.where(xl<c,ht,hi);ax=np.abs(xl-c)
    ins=ax<hh;ex=1.3
    tg=-dmax*(1-np.clip(ax/hh,0,1)**ex)*(1+0.05*nz);tg=np.maximum(tg,-0.62*(hh-ax)*Wb)
    H[ins]=tg[ins]
    ed=(ax-hh)*Wb;As=Ac*np.where(xl<c,0.73,0.27)
    if not new:
        bw2=np.maximum(260,np.sqrt(As/0.07))
        bb=np.clip(1-np.abs(ed-0.4*bw2)/(0.6*bw2),0,1);bb=bb*bb*(3-2*bb)
        h=np.minimum(np.minimum(As/(0.5*bw2)*bb*(0.9+0.1*nz),min(0.7*dmax,160)),0.55*np.maximum(bw2-ed,0))
    else:
        bw2=np.maximum(320,np.sqrt(As/0.028))
        r=ed/bw2;bb=np.where(r<0.22,np.clip(r/0.22,0,1),np.exp(-((r-0.22)/0.45)**2));bb=np.where(r<0,0,bb)
        bb=np.where(r<0.22,bb*bb*(3-2*bb),bb)
        lump=(0.7+0.3*nz)*(0.7+0.6*vn(q/110.0+[3.7,1.9]))*(0.55+0.45*np.clip((vn(q/1800.0+[1.3,7.1])-0.25)/0.35,0,1))
        raw=As/(K*bw2)*bb*lump;cap=min(0.5*dmax,110.0)
        h=np.minimum(cap*(1-np.exp(-raw/cap)),0.45*np.maximum(ed,0)+2.0)
    H[~ins]=np.maximum(h[~ins],0)
    return H
def shade(H):
    gy,gx=np.gradient(H,cs/2);n=np.stack([-gx,-gy,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    L=np.array([-0.5,0.4,0.6]);L/=np.linalg.norm(L);d=np.clip(n@L,0,1)
    col=np.array([0.78,0.6,0.42]);return (np.clip(col*(0.25+0.85*d[...,None]),0,1)*255).astype(np.uint8)
A=prof(False);B=prof(True)
print('pos old %.0f new %.0f'%(A[A>0].sum(),B[B>0].sum()));print('old max %.0f mass %.0f'%(A.max(),A.sum()),'new max %.0f mass %.0f'%(B.max(),B.sum()))
im=np.concatenate([shade(A),np.full((A.shape[0],8,3),0,np.uint8),shade(B)],1)
Image.fromarray(im).rotate(90,expand=True).save('/tmp/bk/bk2.png')


