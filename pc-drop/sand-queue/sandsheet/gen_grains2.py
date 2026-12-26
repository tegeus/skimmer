import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(11);S=256;img=np.zeros((512,512),np.float32)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
for k in range(4):
    t=np.zeros((S,S),np.float32)
    if k<3:
        nb=[7,5,9][k]
        for b in range(nb):
            cx,cy=rng.normal(S/2,S*0.12),rng.normal(S/2,S*0.12);rad=rng.uniform(10,34)*(1.4 if b==0 else 1.0)
            ang=np.arctan2(yy-cy,xx-cx);nz=1+0.35*np.sin(3*ang+rng.uniform(0,6))+0.2*np.sin(5*ang+rng.uniform(0,6))
            d=np.sqrt((xx-cx)**2+(yy-cy)**2)/(rad*nz)
            t=np.maximum(t,np.clip((1-d)*6,0,1)*rng.uniform(0.85,1.0))
        n=220
        px=rng.normal(S/2,S*0.2,n);py=rng.normal(S/2,S*0.2,n);r=rng.uniform(1.5,4.5,n)
        for x,y,rr in zip(px,py,r):
            d=np.sqrt((xx-x)**2+(yy-y)**2);t=np.maximum(t,np.clip((rr-d)*1.5,0,1))
        grit=gaussian_filter(rng.random((S,S)),1.2);grit=(grit-grit.mean())/grit.std()
        t=t*np.clip(0.85+0.15*grit,0,1)
    else:
        nz=gaussian_filter(rng.random((S,S)),6);nz=(nz-nz.min())/np.ptp(nz)
        g=np.exp(-(((xx-S/2)/(S*0.27))**2+((yy-S/2)/(S*0.27))**2));t=np.clip(g*(0.5+0.8*nz)-0.08,0,1)
    edge=np.clip(np.minimum(np.minimum(xx,S-1-xx),np.minimum(yy,S-1-yy))/10,0,1);t*=edge
    img[(k//2)*S:(k//2+1)*S,(k%2)*S:(k%2+1)*S]=t
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(sys.argv[1])
