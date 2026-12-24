import numpy as np;from PIL import Image,ImageDraw
rows=[]
for tag in ['t9_9_0_15','t9_9_0_30','t9_9_0_48']:
    D=np.load(f'/tmp/hl/{tag}_r.npy').astype(np.float32)
    ys,xs=np.nonzero(np.abs(D)>2);y0,y1,x0,x1=ys.min()-20,ys.max()+20,xs.min()-20,xs.max()+20
    d=D[y0:y1,x0:x1];gy,gx=np.gradient(d,25.0)
    n=np.dstack([-gx,-gy,np.ones_like(d)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([0.5,-0.4,0.77]);L/=np.linalg.norm(L);sh=np.clip((n*L).sum(2),0,1)
    base=np.array([0.78,0.6,0.42]);dpt=np.clip(-d/60,0,1)[...,None]
    col=base*(1-dpt*(1-np.array([0.84,0.80,0.75])))*(0.35+0.75*sh[...,None])
    im=(np.clip(col,0,1)*255).astype(np.uint8);im=np.kron(im,np.ones((5,5,1),np.uint8))
    I=Image.fromarray(im);dr=ImageDraw.Draw(I);dr.text((5,5),tag.split('_')[-1]+' deg bank',fill=(0,0,0))
    # cross section
    c=d[:,d.shape[1]//2];pw,ph=I.size[0],140;P=Image.new('RGB',(pw,ph),(255,255,255));pd=ImageDraw.Draw(P)
    xs_=np.arange(len(c))*25/100.0;sx=pw/(len(c));sx=5*1.0;pts=[(i*sx,70-v*sx/25.0) for i,v in enumerate(c)]
    pd.line(pts,fill=(120,60,0),width=2);pd.line([(0,70),(pw,70)],fill=(180,180,180));pd.text((5,5),'cross-section across the groove, true scale',fill=(0,0,0))
    rows+= [I,P]
W=max(r.size[0] for r in rows);H=sum(r.size[1] for r in rows);out=Image.new('RGB',(W,H),(255,255,255));y=0
for r in rows:out.paste(r,(0,y));y+=r.size[1]
out.save('/mnt/project-files/cobra-vanguard/sand/queue/sand9/sand9_offline_grooves.png')
print(out.size)
