import numpy as np,math
from PIL import Image,ImageDraw
from scipy import ndimage as nd
exec(open('/tmp/s5/mask.py').read().split('out=[]')[0])
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
H,W=315,560;yy,xx=np.indices((H,W)).astype(float)
rip=np.sin((xx*0.8+yy*0.6)/9.0*2*math.pi+np.sin(xx/40.0)*1.5)
Cb=np.array([0.60,0.44,0.27])
def frame(t,m,flo,lit,T,new):
    rr=rip*(1-0.85*m) if new else rip
    sh=(0.80+0.10*rr) if lit else (0.30+0.03*rr)
    c=np.ones((H,W,3))*Cb
    if new:
        c=c*(1-(1-np.array([0.93,0.905,0.87]))*m[...,None])
        edge=nd.gaussian_filter(m,2.0);lap=nd.laplace(edge)
        c=c*(1-np.clip(lap*1.5,-0.1,0.1))[...,None]
        w=xx*4.0;a=yy*4.0
        sw=(0.5+0.5*np.sin(w/22.0+3*np.sin(w/97.0)))*(0.6+0.4*np.sin(a/60.0-T*12))
        c=c*(1+(sw-0.5)*0.24*flo)[...,None]
    c=c*sh[...,None];c=np.clip(c,0,1)
    return (np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)*255).astype(np.uint8)
rows=[]
for key,lit in (('sun',True),('shd',False)):
    for new in (False,True):
        ims=[];last=None
        for k,(t,T0) in enumerate(((0.5,0.5),(1.0,1.0),(1.5,1.5),(2.5,2.5),(10,10))):
            if t<10:
                tile=T[key][k];m0,_=mask(tile);m0[:25,:]=False;last=m0 if last is None else (last|m0)
                g=tile[...,1]/(tile[...,0]+1e-3);flo=ss(0.75,0.95,g)*m0*(1.0 if t<2 else 0.4)
                m=nd.gaussian_filter(last.astype(float),1.5)
            else:
                m=nd.gaussian_filter(last.astype(float),1.5)*0.85;flo=np.zeros_like(m)
            im=Image.fromarray(frame(t,m,flo,lit,T0,new));ImageDraw.Draw(im).text((4,4),f"{'slide5' if new else 'now'} {'sun' if lit else 'shade'} {t}s (real mask)",fill=(255,255,255));ims.append(im)
        row=Image.new('RGB',(W*5,H))
        for i,im in enumerate(ims):row.paste(im,(W*i,0))
        rows.append(row)
S=Image.new('RGB',(W*5,H*4))
for i,r in enumerate(rows):S.paste(r,(0,H*i))
S.resize((W*5//2,H*2)).save('/tmp/s5/realmask.jpg',quality=85)
