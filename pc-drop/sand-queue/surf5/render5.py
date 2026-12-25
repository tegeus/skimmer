import sys,re,math,numpy as np;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/tmp/gv');import hl,g3,g4,g5
from PIL import Image,ImageDraw
src=open('/mnt/project-files/cobra-vanguard/sand/queue/surf2/cv_surface_fix2.py').read()
def grab(n):
    i=src.index(n+'=');return src[i:]
ns={}
blk=src[src.index('MASK="""'):src.index('TX=EAL')]
exec(blk,ns)
FW=g3.FW
def prep(code):return code.replace(FW,'W.x')
OLD=(prep(ns['MIX']),prep(ns['NRM']));NEW=(prep(g5.MIX).replace("Texture2DSample(Pb,PbSampler,u1)","Texture2DSampleLevel(Pb,PbSampler,u1,0)").replace("Texture2DSample(Pb,PbSampler,u2)","Texture2DSampleLevel(Pb,PbSampler,u2,0)"),prep(g5.NRM).replace("Texture2DSample(Pb,PbSampler,u1)","Texture2DSampleLevel(Pb,PbSampler,u1,0)").replace("Texture2DSample(Pb,PbSampler,u2)","Texture2DSampleLevel(Pb,PbSampler,u2,0)"))
Wd,Hd=int(sys.argv[1]) if len(sys.argv)>1 else 800,int(sys.argv[2]) if len(sys.argv)>2 else 450
camh=float(sys.argv[3]) if len(sys.argv)>3 else 250.0;pitch=math.radians(float(sys.argv[4]) if len(sys.argv)>4 else 12.0)
fov=math.radians(70);import os
cx,cy=(204800.0+3000,204800.0-2000) if os.environ.get('TILE','D')=='D' else (409600.0+3000,3000.0)
xs=(np.arange(Wd)+0.5)/Wd*2-1;ys=(np.arange(Hd)+0.5)/Hd*2-1
X,Y=np.meshgrid(xs,ys);t=math.tan(fov/2)
dx=X*t;dy=np.ones_like(X);dz=-Y*t*Hd/Wd
cp,sp=math.cos(pitch),math.sin(pitch)
ry=dy*cp-dz*sp*(-1);rz=dz*cp-dy*sp
d=np.stack([dx,dy*cp+dz*sp,dz*cp-dy*sp],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
hit=d[...,2]<-1e-3;tt=np.where(hit,camh/np.maximum(-d[...,2],1e-3),0)
P=np.stack([cx+d[...,0]*tt,cy+d[...,1]*tt,np.zeros_like(tt)],-1)
pix=(2*t/Wd)*tt/np.maximum(-d[...,2],0.05)*1.0
pix=np.minimum(pix,1e5)
N=Wd*Hd
Mk=np.zeros((4,8,4),np.float32);import os
Mk[...,0]=float(os.environ.get('MR','0.85'))
PB=np.load('/tmp/gv/s4/peb.npy')
Cb=np.tile(np.array([0.42,0.30,0.19],np.float32),(N,1))
pixd=dict(WP=P.reshape(N,3),Cb=Cb,Nb=np.tile([0,0,1.0],(N,1)),Ng=np.tile([0,0,1.0],(N,1)),W=np.stack([pix.reshape(N),np.zeros(N),np.zeros(N)],1))
prm=dict(ON=1.0,Rb=0.9,TS=0.0)
L=np.array([0.55,0.45,0.5]);L/=np.linalg.norm(L)
def shade(code):
    mix,nrm=code
    pb='Pb' in mix
    INS1=['Cb','Rb','WP','Mk','ON','W']+(['Pb'] if pb else []);INS2=['Nb','Ng','WP','Mk','ON','TS','W']+(['Pb'] if pb else []);TEX={'Mk':Mk,'Pb':PB}
    c=hl.run(mix.replace('return float4(c,rr);','return c;').replace('return float4(Cb,Rb);','return Cb;').replace('return float4(m.r,m.g,0.0,1.0);','return float3(m.r,m.g,0.0);').replace('return float4(gr,sl,df,1.0);','return float3(gr,sl,df);').replace('return float4(stone,cov,ao,1.0);','return float3(stone,cov,ao);').replace('return float4(stone,cov,0.0,1.0);','return float3(stone,cov,0.0);').replace('return float4(stone,m.r,cov,1.0);','return float3(stone,m.r,cov);'),INS1,TEX,prm,pixd,npix=N)[:, :3]
    n=hl.run(nrm,INS2,TEX,prm,pixd,npix=N)[:, :3]
    lit=c*(0.45+1.6*np.clip(n@L,0,1))[:,None]
    img=np.clip(lit,0,1)**(1/2.2)
    img=img.reshape(Hd,Wd,3);img[~hit]=[0.62,0.72,0.85]
    return (img*255).astype(np.uint8)
a=shade(OLD);b=shade(NEW)
im=Image.new('RGB',(Wd,Hd*2+40),(20,20,20));im.paste(Image.fromarray(a),(0,20));im.paste(Image.fromarray(b),(0,Hd+40))
D=ImageDraw.Draw(im);D.text((6,4),'BEFORE (surf2)',fill=(255,255,255));D.text((6,Hd+24),'AFTER (surf5) mask %s'%os.environ.get('MR','0.85'),fill=(255,255,255))
im.save(sys.argv[5] if len(sys.argv)>5 else '/tmp/gv/cmp.png')
print('ok')
