import numpy as np,math
from PIL import Image,ImageDraw
cs=25.0
def step(D,nat,F,slide):
    h=nat+D;n=len(D);oS=np.zeros(n);iS=np.zeros(n);k=0.2*(0.35+0.65*0.5);Te=0.7*cs;Td=0.62*cs
    for o in (1,-1):
        hn=np.roll(h,o);nn=np.roll(nat,o);Fn=np.roll(F,o)
        fd=np.clip((np.maximum(F,Fn)-0.25)/0.35,0,1);fd=fd*fd*(3-2*fd) if slide else 0*fd
        tO=np.maximum(Te,nat-nn)*(1-fd)+Td*fd;tI=np.maximum(Te,nn-nat)*(1-fd)+Td*fd
        oS+=k*np.maximum(0,(h-hn)-tO);iS+=k*np.maximum(0,(hn-h)-tI)
    fl=oS+iS;D=D-oS+iS
    F=np.maximum(F*0.9985,np.clip(fl*(6.0 if slide else 0.5),0,1)) 
    return D,F
def trough(deg,x):
    kb=min(max((deg-15)/35,0),1);Wb=620+(320-620)*kb;dmax=95+(150-95)*kb
    c=0.32+0.18*kb;ex=4+(1.15-4)*kb;ht=0.5*(0.6+0.4*kb);hi=0.5*(1.3-0.3*kb)
    xl=x/Wb;hh=np.where(xl<c,ht,hi);ax=np.abs(xl-c)
    cut=np.where(ax<hh,-dmax*(1-np.clip(ax/hh,0,1)**ex),0.0)
    ed=np.where(xl<c,(c-ht)-xl,xl-(c+hi))*Wb;bw2=150+(120-150)*kb+0.5*dmax
    b=np.clip(1-np.abs(ed-0.4*bw2)/(0.6*bw2),0,1);b=b*b*(3-2*b)
    berm=np.where((ax>=hh)&(ed>0),np.minimum(0.4*dmax*b*np.where(xl<c,1.3,0.8),120),0)
    D=cut+berm;F=np.where(cut<-1,np.clip(-cut/30,0,1),0.5*b);return D,F
x=np.arange(-1500,1500,cs);rows=[];out=[]
for deg in (15,30,48):
    D0,F0=trough(deg,x);nat=np.zeros_like(x)
    res=[]
    for slide in (False,True):
        D,F=D0.copy(),F0.copy()
        for _ in range(180):D,F=step(D,nat,F,slide)
        res.append(D);out.append(f"bank {deg}: {'slide3' if slide else 'scrape6b'} depth {-D.min():.0f} cm width {(D<-10).sum()*cs/100:.1f} m berm {D.max():.0f} cm mass change {D.sum()-D0.sum():+.2f}")
    rows.append((f"bank {deg} deg trough after 3 s: grey = scrape6b, brown = slide3",D0,res))
for sl in (20,30,35):
    nat=np.tan(math.radians(sl))*np.clip(x,-1000,1000);D=np.zeros_like(x)
    for dist in (0,1):
        F=np.where(np.abs(x)<300,1.0,0.0) if dist else np.zeros_like(x);Dd=D.copy()
        for _ in range(180):Dd,F=step(Dd,nat,F,True)
        out.append(f"slope {sl} deg {'disturbed in the middle' if dist else 'untouched'}: max move {np.abs(Dd).max():.1f} cm, mass change {Dd.sum():+.2f}, disturbed cells after {int((F>0.25).sum())}")
        if dist:rows.append((f"{sl} deg slope disturbed in middle 6 m: brown = change after 3 s (x4)",nat*0,[nat*0,Dd*4]))
print("\n".join(out))
W,H=900,120;im=Image.new('RGB',(W,H*len(rows)),(255,255,255));d=ImageDraw.Draw(im)
for i,(t,a,(b,c)) in enumerate(rows):
    oy=i*H+50;sc=W/len(x);d.line([(0,oy),(W,oy)],fill=(215,215,215))
    for arr,col in ((b,(150,150,150)),(c,(180,90,20))):d.line([(k*sc,oy-arr[k]*0.25) for k in range(len(x))],fill=col,width=2)
    d.text((5,oy+48),t,fill=(0,0,0))
im.save('/tmp/rp/slide3_check.png');open('/tmp/rp/slide3_check.txt','w').write("\n".join(out)+"\n")
