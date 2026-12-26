import sys,numpy as np,struct,json;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/mnt/project-files/cobra-vanguard/sand/queue/sandsheet')
import hl,sheet_hlsl as H
from PIL import Image,ImageDraw
hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
b=open('/mnt/project-files/cobra-vanguard/sand/queue/sandsheet/SM_CV_SandSheet.glb','rb').read();jl=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+jl]);bn=b[20+jl+8:]
def acc(i):
    a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']];n={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
    return np.frombuffer(bn[bv['byteOffset']:bv['byteOffset']+bv['byteLength']],np.float32).reshape(-1,n)
U,D,Ee=acc(2),acc(3),acc(4);NV=len(U)
def frame(V,T,tag):
    head=np.array([1.0,0.0]);ship=np.array([0.0,0.0,300.0]);wing=np.array([0,-900.0,-150.0])
    cam=ship+np.array(CAMOFF)
    W0=np.zeros((NV,3))
    pix={'U':U,'D':D,'E':Ee,'P':np.tile(ship,(NV,1)),'CP':np.tile(cam,(NV,1)),'W0':W0}
    prm={'VX':V,'VY':0.0,'WX':wing[0],'WY':wing[1],'WZ':wing[2],'WD':150.0,'DRY':1.0,'T':T}
    ins=['U','D','E','P','VX','VY','WX','WY','WZ','WD','DRY','T','CP','W0']
    X=hl.run(H.WPO,ins,{},prm,pix=pix,npix=NV)[:,:3]
    ins2=['U','D','E','P','VX','VY','WX','WY','WZ','WD','DRY','T']
    A=hl.run(H.OPA,ins2,{},prm,pix=dict({k:pix[k] for k in ('D','E','P')},U=np.full_like(U,0.5)),npix=NV)[:,0]
    C=hl.run(H.COL,['D'],{},{},pix={'D':D},npix=NV)[:,:3]
    W,Hh=640,360;fwd=ship+np.array([-2000,-800,800])-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd)
    img=np.zeros((Hh,W,3));img[:]=np.array([0.55,0.62,0.70]);
    # ground
    yy,xx=np.mgrid[0:Hh,0:W];dx=(xx-W/2)/(W/2)*np.tan(np.radians(35));dy=-(yy-Hh/2)/(W/2)*np.tan(np.radians(35))
    ray=fwd[None,None]+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gm=ray[...,2]<0
    gp=cam+ray*tg[...,None];stripe=0.03*np.sin(gp[...,0]/300.0)
    img[gm]=(np.array([0.66,0.52,0.36])+stripe[gm][:,None])
    # ship marker
    def proj(p):
        v=p-cam;z=v@fwd;return (W/2+(v@rt)/z/np.tan(np.radians(35))*W/2, Hh/2-(v@up)/z/np.tan(np.radians(35))*W/2, z)
    im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8));
    acc_=np.zeros((Hh,W,3));al=np.zeros((Hh,W))
    q=np.arange(NV)//4
    for c in range(NV//4):
        pts=X[c*4:c*4+4];a=A[c*4:c*4+4].max()
        if a<=0.002:continue
        P=[proj(p) for p in pts]
        if min(p[2] for p in P)<100:continue
        xs=[p[0] for p in P];ys=[p[1] for p in P];cx,cy=np.mean(xs),np.mean(ys);rad=max(max(xs)-min(xs),max(ys)-min(ys))/2
        x0,x1,y0,y1=int(max(cx-rad,0)),int(min(cx+rad,W-1)),int(max(cy-rad,0)),int(min(cy+rad,Hh-1))
        if x1<=x0 or y1<=y0:continue
        gy,gx=np.mgrid[y0:y1,x0:x1];d=np.sqrt((gx-cx)**2+(gy-cy)**2)/max(rad,0.5);w=np.clip(1-d,0,1)**2*a*1.6
        acc_[y0:y1,x0:x1]=acc_[y0:y1,x0:x1]*(1-w[...,None])+C[c*4]*0.95*w[...,None];al[y0:y1,x0:x1]=al[y0:y1,x0:x1]*(1-w)+w
    out=img*(1-al[...,None])+acc_
    im=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8));d=ImageDraw.Draw(im)
    sx,sy,_=proj(ship);d.rectangle([sx-25,sy-6,sx+25,sy+6],fill=(40,40,45));wx,wy,_=proj(ship+wing);d.ellipse([wx-3,wy-3,wx+3,wy+3],fill=(255,0,0))
    for h_ in (1000,1500,2000):
        p=proj(np.array([-4000,-900,h_]));d.line([p[0]-6,p[1],p[0]+6,p[1]],fill=(255,255,255))
    d.text((5,5),tag,fill=(255,255,0));return im
CAMOFF=[-8500.0,0,2500.0]
ims=[frame(V,T,f"{V/100:.0f} m/s t{T}") for V in (40000,12000) for T in (5.0,)]
CAMOFF=[-6000.0,5000.0,1500.0]
ims+=[frame(V,T,f"side {V/100:.0f} m/s") for V in (40000,12000) for T in (5.0,)]
sheet=Image.new('RGB',(1280,720));[sheet.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims)];sheet.save('/tmp/ss/sheet.jpg',quality=88)
