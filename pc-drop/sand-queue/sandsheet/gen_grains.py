import numpy as np,sys
from PIL import Image
rng=np.random.default_rng(7);S=256;img=np.zeros((512,512),np.float32)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
for k in range(4):
    t=np.zeros((S,S),np.float32)
    if k<3:
        n=[900,650,450][k]
        px=rng.normal(0,S*0.15,n)+S/2;py=rng.normal(0,S*0.15,n)+S/2
        r=np.clip(rng.lognormal(0.55,0.45,n),0.8,5.0);r[rng.random(n)<0.04]*=2.2
        for x,y,rr in zip(px,py,r):
            if not(8<x<S-8 and 8<y<S-8):continue
            d=np.sqrt((xx-x)**2+(yy-y)**2);t=np.maximum(t,np.clip(rr+0.6-d,0,1)*rng.uniform(0.75,1.0))
        g=np.exp(-(((xx-S/2)/(S*0.2))**2+((yy-S/2)/(S*0.17))**2));t=np.maximum(t,0.3*g)
    else:
        from scipy.ndimage import gaussian_filter
        nz=gaussian_filter(rng.random((S,S)),6);nz=(nz-nz.min())/(np.ptp(nz))
        g=np.exp(-(((xx-S/2)/(S*0.27))**2+((yy-S/2)/(S*0.27))**2));t=np.clip(g*(0.5+0.8*nz)-0.08,0,1)
    edge=np.clip(np.minimum(np.minimum(xx,S-1-xx),np.minimum(yy,S-1-yy))/10,0,1);t*=edge
    img[(k//2)*S:(k//2+1)*S,(k%2)*S:(k%2+1)*S]=t
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv)>1 else 'T_CV_SandGrains.png')
