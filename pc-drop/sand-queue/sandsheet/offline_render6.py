import sys,numpy as np,struct,json;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/mnt/project-files/cobra-vanguard/sand/queue/sandsheet')
import hl,importlib,sheet_hlsl as H
from PIL import Image,ImageDraw
hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
b=open('/mnt/project-files/cobra-vanguard/sand/queue/sandsheet/SM_CV_SandSheet.glb','rb').read();jl=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+jl]);bn=b[20+jl+8:]
def acc(i):
    a=g['accessors'][i];bv=g['bufferViews'][a['bufferView']];n={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
    return np.frombuffer(bn[bv['byteOffset']:bv['byteOffset']+bv['byteLength']],np.float32).reshape(-1,n)
U,D,Ee=acc(2),acc(3),acc(4);NV=len(U)
SUN=np.array([0.5,0.6,0.62]);SUN/=np.linalg.norm(SUN)
TEX=np.asarray(Image.open('/mnt/project-files/cobra-vanguard/sand/queue/sandsheet/T_CV_SandClump.png')).astype(np.float32)/255
def shape(u,v,s1,s2,s3):
    fr=lambda x:x-np.floor(x);k=np.floor(fr(s1*17.3+s2*5.1)*4);uu=np.where(fr(s2*9.1)>0.5,1-u,u)
    tx=((uu+k%2)*0.5*512).astype(int).clip(0,511);ty=((v+k//2)*0.5*512).astype(int).clip(0,511)
    q=np.stack([u-0.5,v-0.5],-1);return TEX[ty,tx],q
def _old(u,v,s1,s2,s3):
    q=np.stack([u-0.5,v-0.5],-1)
    fr=lambda x:x-np.floor(x)
    o1=np.array([fr(s1*13.7)-0.5,fr(s2*7.9)-0.5])*0.36;o2=np.array([fr(s2*5.3)-0.5,fr(s3*11.1)-0.5])*0.36;o3=np.array([fr(s3*3.7)-0.5,fr(s1*9.4)-0.5])*0.36
    bb=np.exp(-((q-o1)**2).sum(-1)*40)+0.8*np.exp(-((q-o2)**2).sum(-1)*60)+0.6*np.exp(-((q-o3)**2).sum(-1)*90)
    gg=fr(np.sin(np.floor(u*22)*12.9898+np.floor(v*22)*78.233+s1*31*(12.9898+78.233))*43758.55)
    edge=np.clip(1-2*np.sqrt((q**2).sum(-1)),0,1)
    return np.clip(bb,0,1)*(0.55+0.45*gg)*np.sqrt(edge),q
def frame(V,T,tag,CAMOFF,LOOK,SUN,EM):
    ship=np.array([0.0,0.0,300.0]);wing=np.array([0,-900.0,-150.0]);cam=ship+np.array(CAMOFF)
    pix={'U':U,'D':D,'E':Ee,'P':np.tile(ship,(NV,1)),'CP':np.tile(cam,(NV,1)),'W0':np.zeros((NV,3))}
    prm={'VX':V,'VY':0.0,'WX':wing[0],'WY':wing[1],'WZ':wing[2],'WD':150.0,'DRY':1.0,'T':T}
    X=hl.run(H.WPO,['U','D','E','P','VX','VY','WX','WY','WZ','WD','DRY','T','CP','W0'],{},prm,pix=pix,npix=NV)[:,:3]
    A=hl.run(H.CARD,['U','D','E','P','VX','VY','WX','WY','WZ','WD','DRY','T'],{},prm,pix={k:pix[k] for k in ('U','D','E','P')},npix=NV)[:,0]
    Cc=hl.run(H.COL,['D'],{},{},pix={'D':D},npix=NV)[:,:3]
    W,Hh=640,360;fwd=ship+np.array(LOOK)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd);tf=np.tan(np.radians(35))
    yy,xx=np.mgrid[0:Hh,0:W];dx=(xx-W/2)/(W/2)*tf;dy=-(yy-Hh/2)/(W/2)*tf
    ray=fwd[None,None]+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gm=ray[...,2]<0
    gp=cam+ray*tg[...,None];img=np.zeros((Hh,W,3));img[:]=[0.62,0.68,0.75]
    img[gm]=np.array([0.62,0.49,0.34])*(0.25+max(SUN[2],0.05))*(1+0.05*np.sin(gp[gm][:,0]/300)[:,None])*1.3
    def proj(p):
        v=p-cam;z=v@fwd;return np.array([W/2+(v@rt)/z/tf*W/2,Hh/2-(v@up)/z/tf*W/2]),z
    cards=[]
    for c in range(NV//4):
        a=A[c*4]
        if a<=0.003:continue
        P=[proj(p) for p in X[c*4:c*4+4]]
        if min(p[1] for p in P)<150:continue
        cards.append((-np.mean([p[1] for p in P]),c,P,a))
    cards.sort()
    for _,c,P,a in cards:
        p0,p1,p2,p3=[p[0] for p in P]
        xs=[p[0] for p in (p0,p1,p2,p3)];ys=[p[1] for p in (p0,p1,p2,p3)]
        x0,x1,y0,y1=int(max(min(xs),0)),int(min(max(xs),W-1))+1,int(max(min(ys),0)),int(min(max(ys),Hh-1))+1
        if x1<=x0 or y1<=y0 or (x1-x0)*(y1-y0)>200000:continue
        gy,gx=np.mgrid[y0:y1,x0:x1]+0.5
        e1=p1-p0;e2=p3-p0;M=np.array([[e1[0],e2[0]],[e1[1],e2[1]]])
        if abs(np.linalg.det(M))<1e-3:continue
        Mi=np.linalg.inv(M);rel=np.stack([gx-p0[0],gy-p0[1]],-1);uv=rel@Mi.T
        ok=(uv[...,0]>=0)&(uv[...,0]<=1)&(uv[...,1]>=0)&(uv[...,1]<=1)
        if not ok.any():continue
        s1,s2=D[c*4];s3=Ee[c*4][1]
        sh,q=shape(uv[...,0],uv[...,1],s1,s2,s3);al=np.where(ok,sh*a,0)
        rr2=np.clip((q*2)**2,0,1).sum(-1);nz=np.sqrt(np.clip(1-rr2,0,1))
        n=(q[...,0:1]*2)*rt+(q[...,1:2]*2)*up-fwd*nz[...,None];n=np.zeros_like(n)-fwd;n/=np.linalg.norm(n,axis=-1,keepdims=True)
        fs=np.clip(fwd@SUN,0,1)**3;lit=(0.25+np.clip(n@SUN,0,1)+(EM*(0.4*max(SUN[2],0.05)+1.0*fs)))*1.3
        col=Cc[c*4]*lit[...,None]
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-al[...,None])+col*al[...,None]
    im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8));d=ImageDraw.Draw(im)
    sp,_=proj(ship);d.rectangle([sp[0]-22,sp[1]-5,sp[0]+22,sp[1]+5],fill=(40,40,45))
    for h_ in (1000,1500,2000):
        p,_=proj(np.array([-5000,-900,h_]));d.line([p[0]-6,p[1],p[0]+6,p[1]],fill=(255,255,255))
    d.text((5,5),tag,fill=(255,255,0));return im

def sd(az,el):
    import math;return np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)])
SI=[-6000.0,6000.0,1500.0];SL=[-2500,-900,800];el=0.49
cams=[("front",sd(-0.785,el)),("front low",sd(-0.785,0.25)),("behind",sd(2.36,el)),("side",sd(0.785+1.57,el))]
ims=[]
for nm,S in cams:
    for EM in (0,1):ims.append(frame(30000,5.0,f"side cam, sun {nm}, {'r6 floor' if EM else 'r5 (worst-case model)'}",SI,SL,S,EM))
sheet=Image.new('RGB',(1280,1440));[sheet.paste(im,((i%2)*640,(i//2)*360)) for i,im in enumerate(ims)];sheet.save('/tmp/ss/sheet6.jpg',quality=88)
