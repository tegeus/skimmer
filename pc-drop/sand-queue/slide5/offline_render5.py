import math,numpy as np
from PIL import Image,ImageDraw
exec(open('/tmp/s5/run5.py').read().split('if __name__')[0])
r=run(30,smooth=True);rO=run(30,smooth=False,times=(0,0.5,1,2,3))
ii,jj,X,Y,nat=r['ii'],r['jj'],r['X'],r['Y'],r['nat'];ny,nx=nat.shape
cam=np.array([-5000.0,1300.0,2600.0]);tgt=np.array([2200.0,1300.0,-700.0])
fwd=tgt-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1.0]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd)
Wp,Hp=960,540;f=Wp/2/math.tan(math.radians(30))
sunv=np.array([math.cos(math.radians(28))*math.cos(math.radians(60)),math.cos(math.radians(28))*math.sin(math.radians(60)),math.sin(math.radians(28))])
Cb=np.array([0.60,0.44,0.27])
def nrm(v):return v/np.linalg.norm(v,axis=2)[...,None]
rip=np.sin((X*0.8+Y*0.6)/80.0*2*math.pi+np.sin(X/300.0)*1.5)*0.22
def shade(N,lit):
    if lit:return np.clip(N@sunv,0,1)*0.85+0.30
    return 0.22+0.13*N[...,2]+0.05*np.clip(N@np.array([0.,-0.6,0.8]),0,1)
def display(D,F,Mm,T,new,lit):
    gy,gx=np.gradient(nat,cs);Ng=nrm(np.dstack([-gx,-gy,np.ones_like(nat)]))
    Nb=nrm(Ng+np.dstack([rip*0.8,rip*0.6,np.zeros_like(rip)]))
    dgy,dgx=np.gradient(D,cs)
    lap=(np.roll(D,1,0)+np.roll(D,-1,0)+np.roll(D,1,1)+np.roll(D,-1,1)-4*D)/(cs*cs)
    A=np.abs(Mm);m=ss(0,0.45,A) if new else np.zeros_like(D);flow=(Mm<0)*ss(0.2,0.7,F)
    kr=1+1.5*m
    nb2=nrm(Nb*(1-0.85*m)[...,None]+Ng*(0.85*m)[...,None])
    N=nrm(nb2+np.dstack([-dgx*kr,-dgy*kr,np.zeros_like(D)]))
    dpt=np.clip(-D/60,0,1);c=Cb[None,None]*(1-(1-np.array([0.95,0.93,0.91]))[None,None]*(F*dpt*0.7)[...,None])
    dd=nrm(np.dstack([Ng[...,0],Ng[...,1],np.zeros_like(D)])+1e-6)
    a=X*dd[...,0]+Y*dd[...,1];w=-X*dd[...,1]+Y*dd[...,0]
    if new:
        c=c*(1-(1-np.array([0.93,0.905,0.87]))[None,None]*m[...,None])
        c=c*(1-np.clip(lap*KC,-0.10,0.10)*(0.3+0.7*m))[...,None]
        sw=(0.5+0.5*np.sin(w/22.0+3.0*np.sin(w/97.0)))*(0.6+0.4*np.sin(a/60.0-T*12.0))
        c=c*(1+(sw-0.5)*0.24*flow)[...,None]
    else:
        st=fr(a/150.0-T*2.0+np.sin(w/70.0)*0.6);sw=ss(0,0.5,st)*ss(1,0.5,st)
        c=c*(1+(sw-0.5)*0.45*flow*0.6)[...,None]
    return c*shade(N,lit)[...,None]
def render(col,D):
    H=nat+D;P3=np.dstack([X,Y,H])-cam;z=P3@fwd;sx=Wp/2+f*(P3@rt)/z;sy=Hp/2-f*(P3@up)/z
    im=Image.new('RGB',(Wp,Hp),(200,190,175));dr=ImageDraw.Draw(im)
    c=np.clip(col,0,1);c=(np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)*255).astype(np.uint8)
    for o in np.argsort(-z[:-1,:-1].ravel()):
        a,b=divmod(o,nx-1)
        dr.polygon([(sx[a,b],sy[a,b]),(sx[a,b+1],sy[a,b+1]),(sx[a+1,b+1],sy[a+1,b+1]),(sx[a+1,b],sy[a+1,b])],fill=tuple(c[a,b]))
    return im
import sys
KC=float(sys.argv[1]) if len(sys.argv)>1 else 4.0
D,F,Mm=r['out'][2];sl=np.abs(Mm)>0.3
lap=(np.roll(D,1,0)+np.roll(D,-1,0)+np.roll(D,1,1)+np.roll(D,-1,1)-4*D)/(cs*cs)
print('lap pct in slid',np.percentile(lap[sl],[5,25,50,75,95]).round(3))
TT=(0,0.5,1,2,3,10,20)
for lit in (True,False):
    rows=[]
    for new in (False,True):
        ims=[]
        for t in TT:
            src=(r if new else rO)['out'].get(t) or rO['out'].get(3)
            if not new and t>3:src=rO['out'][3]
            D,F,Mm=src
            im=render(display(D,F,Mm,t,new,lit),D).crop((150,60,870,465)).resize((360,202))
            ImageDraw.Draw(im).text((4,4),f"{'slide5' if new else 'now'} {'sun' if lit else 'shade'} t={t}s",fill=(255,255,255) if not lit else (0,0,0));ims.append(im)
        row=Image.new('RGB',(360*len(TT),202))
        for k,im in enumerate(ims):row.paste(im,(360*k,0))
        rows.append(row)
    S=Image.new('RGB',(360*len(TT),404))
    for k,rw in enumerate(rows):S.paste(rw,(0,202*k))
    S.save(f"/tmp/s5/render_{'sun' if lit else 'shade'}.png")
