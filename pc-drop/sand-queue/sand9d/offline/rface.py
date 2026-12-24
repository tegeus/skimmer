import sys,math,numpy as np
from PIL import Image,ImageDraw
tiles=[]
for var,fps,vv in [(a.split(':')[0],int(a.split(':')[1]),a.split(':')[2]) for a in sys.argv[2:]]:
    d=np.load(f'/tmp/hl/tface_{var}_{fps}_{vv}.npz');qx,qy=d['qx'],d['qy']
    o=np.argsort(qy[:,0]);o2=np.argsort(qx[0])
    row=[]
    for ts in [k for k in ('t0.5','t1.5','t2.5','t3.5') if k in d.files]:
        s=d[ts][o][:,o2];D=s[...,0];B=s[...,2]
        sel=slice(0,None);Y=qy[o][:,0];X=qx[0][o2]
        m=(Y>-200)&(Y<4400);D=D[m];B=B[m]
        dbg=np.zeros(D.shape+(3,));dbg[...,0]=np.clip(D/30,0,1);dbg[...,1]=np.clip(np.abs(B)*4,0,1);dbg[...,2]=np.clip(-D/30,0,1)
        dbg[B<-0.02]=1
        GS=1600-np.clip(Y[m]-600,0,2000)*0.7265
        h=GS[:,None]+D;gy,gx=np.gradient(h,25.0);n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
        L=np.array([0.3,-0.75,0.6]);L/=np.linalg.norm(L);lit=np.clip((n*L).sum(2),0,1)*0.9+0.25
        col=np.array([0.78,0.6,0.42])[None,None,:]*lit[...,None]*(1-0.07*np.clip(np.abs(B)/0.45,0,1))[...,None]
        a=Image.fromarray((np.clip(dbg+0.08,0,1)*255).astype(np.uint8)).resize((256,int(256*D.shape[0]/D.shape[1])))
        b=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).resize(a.size)
        t=Image.new('RGB',(a.size[0],a.size[1]*2+14),(255,255,255));t.paste(a,(0,14));t.paste(b,(0,14+a.size[1]))
        ImageDraw.Draw(t).text((3,1),f'{ {"b":"sand9b","d":"sand9c","L":"live 9c+fix1","M":"sand9d"}[var]} {fps}fps {vv}m/s {ts[1:]}s',fill=(0,0,0));row.append(t)
    tiles.append(row)
w=tiles[0][0].size[0];h=tiles[0][0].size[1]
im=Image.new('RGB',(w*3+8,h*len(tiles)+4*len(tiles)),(255,255,255))
for r,row in enumerate(tiles):
    for c,t in enumerate(row):im.paste(t,(c*(w+4),r*(h+4)))
im.save(sys.argv[1]);print(im.size)
