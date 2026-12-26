import numpy as np
from PIL import Image
from scipy import ndimage as nd
rng=np.random.default_rng(11);S=256
def tile(seed,nstr,core):
    r=np.random.default_rng(seed);img=np.zeros((S,S),np.float32)
    yy,xx=np.mgrid[0:S,0:S]/S
    env=np.exp(-((xx-0.5)/0.30)**2-((yy-0.5)/core)**2)
    img+=0.22*env*(0.6+0.4*nd.gaussian_filter(r.random((S,S)),1.0)*2-0.4)
    for _ in range(nstr):
        y0=np.clip(r.normal(0.5,core*0.55),0.12,0.88);xs=r.uniform(0.04,0.35);xe=r.uniform(0.6,0.96);cv=r.normal(0,0.02)
        th=r.uniform(2.0,4.5)/S;a=r.uniform(0.35,1.0)
        t=np.clip((xx-xs)/(xe-xs),0,1);inside=(xx>=xs)&(xx<=xe)
        yc=y0+cv*(t-0.5)**2*4-cv
        prof=np.exp(-((yy-yc)/th)**2*0.5)
        taper=np.sin(np.pi*t)**1.3
        fr=r.uniform(6,16);br=nd.gaussian_filter1d(r.random(S),S/fr/2.5)
        br=(br-br.min())/(np.ptp(br)+1e-6);br=np.clip((br-0.35)*2.2,0,1)
        img+=a*prof*taper*br[None,:]*inside
    gd=(r.random((S,S))<0.0025*env/env.max()).astype(np.float32)*r.uniform(0.5,1.0,(S,S))
    img+=np.clip(nd.gaussian_filter(gd,2.2)*30.0,0,1)
    m=np.clip(np.minimum.reduce([xx,1-xx,yy,1-yy])/0.05,0,1)
    img=np.clip(nd.gaussian_filter(img,0.5)*m,0,1)
    return img
T=np.zeros((512,512),np.float32)
for k,(sd,n,c) in enumerate(((1,16,0.14),(2,12,0.11),(3,20,0.17),(4,10,0.09))):
    T[(k//2)*256:(k//2)*256+256,(k%2)*256:(k%2)*256+256]=tile(sd,n,c)
Image.fromarray((T*255).astype(np.uint8)).save('/tmp/s17/T_CV_SandStreak.png')
print(T.mean())
