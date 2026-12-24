exec(open('/tmp/rp/slide4.py').read())
from PIL import Image,ImageDraw
exec(open('/tmp/rp/slide3.py').read().split('x=np.arange')[0].split('def step')[0])
def trough(deg,x):
    kb=min(max((deg-15)/35,0),1);Wb=620+(320-620)*kb;dmax=95+(150-95)*kb
    c=0.32+0.18*kb;ex=4+(1.15-4)*kb;ht=0.5*(0.6+0.4*kb);hi=0.5*(1.3-0.3*kb)
    xl=x/Wb;hh=np.where(xl<c,ht,hi);ax=np.abs(xl-c)
    cut=np.where(ax<hh,-dmax*(1-np.clip(ax/hh,0,1)**ex),0.0)
    ed=np.where(xl<c,(c-ht)-xl,xl-(c+hi))*Wb;bw2=150+(120-150)*kb+0.5*dmax
    b=np.clip(1-np.abs(ed-0.4*bw2)/(0.6*bw2),0,1);b=b*b*(3-2*b)
    berm=np.where((ax>=hh)&(ed>0),np.minimum(0.4*dmax*b*np.where(xl<c,1.3,0.8),120),0)
    return cut+berm,np.where(cut<-1,1.0,np.maximum(0.8*b,0))
PPS=int(sys.argv[1]) if len(sys.argv)>1 else 60
out=[]
x=np.arange(-1500,1500,cs)
for deg in (15,30,48):
    d0,f0=trough(deg,x);D=np.tile(d0,(8,1)).T.copy();F=np.tile(f0,(8,1)).T.copy();nat=np.zeros_like(D);ii,jj=np.indices(D.shape)
    for t in range(3*PPS):D,F,_=step(D,F,nat,ii,jj,t//2,P)
    p=D[:,4];out.append(f"bank {deg}: depth {-d0.min():.0f}->{-p.min():.0f} cm, width {(d0<-10).sum()*cs/100:.1f}->{(p<-10).sum()*cs/100:.1f} m, berm {d0.max():.0f}->{p.max():.0f}, mass {D.sum()-np.tile(d0,(8,1)).T.sum():+.2f}")
for sl in (20,27,31,38):
    n=200;nat=np.tile(np.tan(math.radians(sl))*cs*np.arange(n)[::-1].astype(float),(6,1)).T;nat=np.minimum(nat,nat[40]);nat=np.maximum(nat,nat[160])
    for dist in (0,1):
        D=np.zeros_like(nat);F=np.zeros_like(nat);ii,jj=np.indices(D.shape)
        if dist:F[60:64]=1.0
        for t in range(3*PPS):D,F,_=step(D,F,nat,ii,jj,t//2,P)
        nz_=(np.abs(D[:,3])>2).nonzero()[0];reach=(nz_.max()-nz_.min())*cs/100 if len(nz_) else 0
        out.append(f"slope {sl} {'disturbed' if dist else 'untouched'}: max change {np.abs(D).max():.1f} cm, mass {D.sum():+.3f}, slide reach {reach:.1f} m")

print("\n".join(out))
