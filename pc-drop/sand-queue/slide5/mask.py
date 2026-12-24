import numpy as np
from PIL import Image
from scipy import ndimage as nd
T=np.load('tiles.npz')
def mask(t):
    r=t[...,0]+1e-3;g=t[...,1]/r;b=t[...,2]/r
    x=t.reshape(-1,3);gm=np.median(t[...,1]/r);bm=np.median(t[...,2]/r)
    d=np.abs(g-gm)+np.abs(b-bm)
    m=nd.binary_opening(d>0.18,iterations=1);m=nd.binary_closing(m,iterations=2)
    return m,d
out=[]
for k in ('sun','shd'):
    for t in T[k]:
        m,d=mask(t);v=(t*255).astype(np.uint8).copy();v[~m]=v[~m]//3
        out.append(v)
G=np.vstack([np.hstack(out[:4]),np.hstack(out[4:])])
Image.fromarray(G).resize((1120,315)).save('mask_check.jpg')
