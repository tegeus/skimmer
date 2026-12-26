import numpy as np
from PIL import Image
rng=np.random.default_rng(5);N=256;out=np.zeros((512,512),np.float32)
yy,xx=(np.mgrid[0:N,0:N]+0.5)/N
for t in range(4):
    q=np.stack([xx-0.5,yy-0.5],-1);b=np.zeros((N,N))
    for k in range(11):
        o=np.clip(rng.normal(0,0.15,2),-0.28,0.28);r=rng.uniform(0.07,0.15);w=rng.uniform(0.4,1.0)
        b+=w*np.exp(-((q-o)**2).sum(-1)/(2*r*r))
    g=np.kron(rng.random((N//4,N//4)),np.ones((4,4)));f=rng.random((N,N))
    edge=np.clip((0.5-np.abs(q).max(-1))/0.08,0,1)
    v=np.clip(b/b.max()*1.5,0,1)**1.2*(0.62+0.23*g+0.15*f)*edge
    out[(t//2)*N:(t//2+1)*N,(t%2)*N:(t%2+1)*N]=v
Image.fromarray((out*255).astype(np.uint8)).save('T_CV_SandClump.png');print(out.mean())
