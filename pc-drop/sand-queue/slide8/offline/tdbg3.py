import sys,pickle,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
from PIL import Image
C=pickle.load(open('/tmp/hl/codes.pkl','rb'));nc,ni=C[('M_CV_SandNear','ScrapeTint')]
ship=-3000+4000/30*12
xs=np.arange(ship-2500,ship+500,25.0);ys=np.arange(-600,1400,25.0)
X,Y=np.meshgrid(xs,ys);pts=np.stack([X.ravel(),Y.ravel(),np.zeros(X.size)],1).astype(np.float32)
rows=[]
for tag in ('clamp','allow'):
    st=np.load(f'/tmp/hl/tcut_{tag}.npy')
    prm={k:0.0 for k in ni}
    prm.update(CX=ship-6400,CY=0.0,SO=1.0,SX=ship,SY=0.0,VX=4000.0,VY=0.0,TO=1.0,TDB=3.0,T=0.4,DTV=0.0,DBG=0.0)
    tex={"P":st,"TK":np.zeros((512,512,4),np.float32)}
    for k in list(prm):
        if k in tex or k in ('Cb','WP','Ng'):prm.pop(k)
    out=hl.run(nc,ni,tex,prm,pix={"Cb":np.full((len(pts),3),0.5,np.float32),"WP":pts,"Ng":np.tile([0,0,1.0],(len(pts),1)).astype(np.float32)},npix=len(pts))
    im=(np.clip(out[:,:3],0,1).reshape(len(ys),len(xs),3)*255).astype(np.uint8)[::-1]
    r=im[...,0]>100;b=im[...,2]>100;g=im[...,1]>60;w=(im.min(2)>240)
    print(tag,'red(raised) px',r.sum(),'blue(cut) px',b.sum(),'green(memory) px',g.sum(),'white(flowing) px',w.sum())
    rows.append(np.kron(im,np.ones((3,3,1),np.uint8)))
Image.fromarray(np.concatenate(rows,0)).save('/mnt/project-files/cobra-vanguard/sand/queue/slide8/slide8_offline_trackdbg3.png')
