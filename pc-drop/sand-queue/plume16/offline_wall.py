import numpy as np
from PIL import Image
rng=np.random.default_rng(1)
def run(V,rate=70.0,K=0.5,dig=150.0,fps=60):
    dt=1/fps;T=1.6;P=[]
    fade=np.clip((V*100-6000)/14000,0,1);r=min(dig*fade*K,rate)
    acc=0;t=0
    while t<T:
        acc+=r*dt
        while acc>=1:
            acc-=1;s=rng.uniform(20,34)*(0.5+0.5*fade);th=np.radians(rng.uniform(0,30));ph=rng.uniform(0,6.283)
            v=np.array([np.sin(th)*np.cos(ph)*s+0.12*V,np.sin(th)*np.sin(ph)*s,np.cos(th)*s])
            P.append([t,np.array([V*t,-6.0,0.0]),v,rng.uniform(5,9),rng.uniform(1.0,1.6)])
        t+=dt
    out=[]
    for t0,p,v,sz,life in P:
        a=T-t0
        if a>life:continue
        x=p.copy();vv=v.copy();n=int(a/dt)
        for _ in range(n):vv=vv+np.array([0,0,-9.8])*dt-vv*0.8*dt;x=x+vv*dt
        age=a/life;out.append((x,sz*(0.6+2.4*age),0.35*min(1.0,1.8*(1-age))))
    return out,V*T
def render(V,side=False):
    pts,shipx=run(V)
    W,H=640,360;img=np.zeros((H,W));cam=np.array([shipx-80,8,28.0]) if not side else np.array([shipx-60,-90,12.0]);f=520
    fwd=np.array([1,0,-0.18]) if not side else np.array([0.3,1,-0.05]);fwd/=np.linalg.norm(fwd);right=np.array([0,-1,0.0]) if not side else np.array([1,-0.3,0.0]);right=right/np.linalg.norm(right);up=np.cross(right,fwd)
    yy,xx=np.mgrid[0:H,0:W]
    for x,sz,al in pts:
        d=x-cam;z=d@fwd
        if z<1:continue
        u=W/2+f*(d@right)/z;v=H/2-f*(d@up)/z;rpx=f*sz/2/z
        m=np.exp(-((xx-u)**2+(yy-v)**2)/(2*(rpx*0.5)**2))*al
        img=img+(1-img)*0  ;img=1-(1-img)*(1-m)
    sand=np.array([196,160,118]);dust=np.array([170,138,102])
    # ground gradient
    bg=np.tile(sand,(H,W,1)).astype(float)
    o=bg*(1-img[...,None])+dust*img[...,None]
    # ship marker
    d=np.array([shipx,0,0])-cam;z=d@fwd;u=int(W/2+f*(d@right)/z);v=int(H/2-f*(d@up)/z)
    o[max(v-6,0):v+6,max(u-14,0):u+14]=[60,60,65]
    return o.astype(np.uint8),len(pts)
ims=[];
for V,sd in ((150,False),(300,False),(150,True),(300,True)):
    im,n=render(V,sd);print(V,sd,'m/s live sprites',n);ims.append(im)
S=np.concatenate([np.concatenate(ims[:2],1),np.concatenate(ims[2:],1)],0)
Image.fromarray(S).save('/tmp/wall/wall.jpg',quality=88)
