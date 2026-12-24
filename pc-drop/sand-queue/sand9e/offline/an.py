import sys,numpy as np
from PIL import Image
from scipy.ndimage import minimum_filter,gaussian_filter
for f in sys.argv[1:]:
    d=np.load(f);D,G,qx,qy,tx,ty=d['D'],d['G'],d['qx'],d['qy'],d['tx'],d['ty']
    N=D.shape[0];x0=qx[0].min();y0=qy[:,0].min()
    def ij(x,y):return int(np.argmin(np.abs(qy[:,0]-y))),int(np.argmin(np.abs(qx[0]-x)))
    mn=minimum_filter(D,size=13)
    if len(tx)<2:print(f,'no contact');continue
    xs=np.interp(np.linspace(0,len(tx)-1,600),np.arange(len(tx)),tx);ys=np.interp(np.linspace(0,len(ty)-1,600),np.arange(len(ty)),ty)
    fl=np.array([mn[ij(x,y)] for x,y in zip(xs,ys)])
    L=np.cumsum(np.r_[0,np.hypot(np.diff(xs),np.diff(ys))])/100
    sm=gaussian_filter(fl,15);rip=fl-sm
    print(f.split('/')[-1],'length %.0f m floor min %.0f median %.0f ripple std %.1f max %.1f'%(L[-1],fl.min(),np.median(fl),rip[30:-30].std(),np.abs(rip[30:-30]).max()))
    print('  floor every 5%:',' '.join('%.0f'%v for v in fl[::30]))
    print('  mass %+.2f m3  min D %.0f max D %.0f'%(D.sum()*0.0625/1e4*1e-2*1e2/100,D.min(),D.max()))
    H=G+D;gy,gx=np.gradient(H,25.0);n=np.dstack([-gx,-gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    sun=np.array([0.5,-0.3,0.81]);sun/=np.linalg.norm(sun);l=np.clip((n*sun).sum(2),0,1)
    i0,j0=ij(xs.mean(),ys.mean());r=300
    c=np.clip(0.25+0.75*l,0,1)[...,None]*np.array([214,178,130])
    c=np.clip(c,0,255).astype(np.uint8)
    c=c[max(0,i0-r):i0+r,max(0,j0-r):j0+r];Image.fromarray(c).save(f.replace('.npz','_lit.png'))
