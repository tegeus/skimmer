import numpy as np
from PIL import Image,ImageDraw
rng=np.random.default_rng(3)
W,H=480,270;mpp=0.25  # metres per pixel at 85 m (approx, top-down view of ground)
def srgb(c):c=np.clip(c,0,1);return np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)
grounds={"pale sand (K15)":np.array([0.62,0.47,0.30]),"orange sand (K30)":np.array([0.55,0.33,0.16])}
def sim(cfg,tq,bg,L=1.0):
    img=np.ones((H,W,3))*bg*L;yy,xx=np.mgrid[0:H,0:W]*mpp
    dt=1/30;ps=[]
    for step in range(int(tq/dt)):
        t=step*dt
        if t<1.0:  # bank lasts 1 s, ship moves along x at 30 m/s... wing at x=10+30t
            n=rng.poisson(cfg['rate']*dt)
            for _ in range(n):ps.append([10+30*t+rng.normal(0,1),35+rng.normal(0,1),t,rng.uniform(*cfg['life']),rng.uniform(*cfg['size'])])
    for x,y,t0,lf,sz in ps:
        a=(tq-t0)/lf
        if a<0 or a>=1:continue
        s=sz*(1+(cfg['grow']-1)*a)/2;al=cfg['alpha']*(1-a)
        x+=4*(tq-t0);y-=6*(tq-t0)
        x0,x1=int((x-s)/mpp),int((x+s)/mpp)+1;y0,y1=int((y-s)/mpp),int((y+s)/mpp)+1
        x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
        if x0>=x1 or y0>=y1:continue
        d=np.hypot(xx[y0:y1,x0:x1]-x,yy[y0:y1,x0:x1]-y)/s;f=np.clip(1-d,0,1);f=f*f*(3-2*f)*al
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-f[...,None])+cfg['col']*cfg['lit']*L*f[...,None]
    return img
old=dict(rate=180,life=(1.2,2.2),size=(5,14),grow=3.0,alpha=0.10,col=np.array([0.68,0.56,0.42]),lit=1.0)
new=dict(rate=120,life=(1.0,1.8),size=(4.5,12),grow=2.5,alpha=0.17,col=np.array([0.68,0.56,0.42]),lit=1.0)
rows=[];txt=[]
for gname,bg in grounds.items():
    for nm,cfg in (("plume14",old),("plume15",new)):
        row=[]
        for tq in (0.5,1,2,3):
            im=sim(cfg,tq,bg);row.append(im)
            cov=np.abs(im-bg).sum(axis=2)>0.02;mean=im[cov].mean(axis=0) if cov.any() else bg
            txt.append(f"{nm} over {gname} t={tq}s: dust area {cov.mean()*100:.0f}% of frame, mean dust colour vs sand {np.round(srgb(mean)*255).astype(int).tolist()} vs {np.round(srgb(bg)*255).astype(int).tolist()}, darker={bool((mean.sum()<bg.sum()-0.01))}")
        rows.append((f"{nm} over {gname}",row))
out=Image.new('RGB',(W*4,(H+16)*len(rows)),(255,255,255));d=ImageDraw.Draw(out)
for r,(lab,row) in enumerate(rows):
    for c,im in enumerate(row):
        out.paste(Image.fromarray((srgb(im)*255).astype(np.uint8)),(c*W,r*(H+16)+16))
        d.text((c*W+4,r*(H+16)+2),f"{lab}  t={(0.5,1,2,3)[c]} s",fill=(0,0,0))
out.save('/tmp/rp/dust15_check.png');open('/tmp/rp/dust15_check.txt','w').write("\n".join(txt)+"\n");print("\n".join(txt))
