import sys,re,math,os,json,numpy as np;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/tmp/gv');import hl,g3
from PIL import Image,ImageDraw
FW=g3.FW
def load_live(path):
    s=open(path).read();o={}
    for k in ('MIX','NRM'):
        m=re.search(r'^'+k+r'=(.*)$',s,re.M);import ast;o[k]=ast.literal_eval(m.group(1))
    return o['MIX'],o['NRM']
def load_mod(name):
    m=__import__(name);return m.MIX,m.NRM
src=open('/mnt/project-files/cobra-vanguard/sand/queue/surf2/cv_surface_fix2.py').read();ns={};exec(src[src.index('MASK="""'):src.index('TX=EAL')],ns)
VAR={'surf2':(ns['MIX'],ns['NRM']),'surf5':load_live('/mnt/project-files/cv_surf5_fixed.py')}
PBT="""
#define LODB """+os.environ.get("LODB","0.0")+"""

#define PBS(uv,L) Texture2DSampleLevel(Pb,PbSampler,float2((2048.0-2048.0/exp2(L)+frac((uv).x)*1024.0/exp2(L))/2048.0,(frac((uv).y)*1024.0/exp2(L))/1024.0),0)
#define PBT(uv,lod0) lerp(PBS(uv,floor(clamp(lod0+LODB,0.0,9.0))),PBS(uv,floor(clamp(lod0+LODB,0.0,9.0))+1.0),frac(clamp(lod0+LODB,0.0,9.0)))
"""
def prep(code):
    c=code.replace(FW,'W.x').replace("sqrt(max(length(ddx(WP.xy)),0.0001)*max(length(ddy(WP.xy)),0.0001))",'sqrt(max(W.x,0.0001)*max(W.y,0.0001))')
    c=c.replace("Texture2DSample(Pb,PbSampler,u1)","PBT(u1,log2(max(W.x,1e-5)*1024.0/(200.0*S0)))").replace("Texture2DSample(Pb,PbSampler,u2)","PBT(u2,log2(max(W.x,1e-5)*1024.0/(143.0*S0)))")
    c=re.sub(r"Texture2DSampleLevel\(Pb,PbSampler,","PBT(",c)
    c=c.replace("PBT(uv,lod) lerp","PBT(uv,lod) lerp")
    return PBT+c
def mipatlas(img):
    A=np.zeros((1024,2048,4),np.float32);a=img.copy();off=0;sz=1024
    while sz>=1:
        A[:sz,off:off+sz]=a;off+=sz;sz//=2
        if sz>=1:a=a.reshape(sz,2,sz,2,4).mean((1,3))
    return A
def render(var,mr,tile,Wd,Hd,camh,pitch_deg,outfw=1920):
    mix,nrm=VAR[var] if var in VAR else load_mod(var)
    mix,nrm=prep(mix),prep(nrm)
    pitch=math.radians(pitch_deg);fov=math.radians(70)
    cx,cy=(204800.0+3000,204800.0-2000) if tile=='D' else (409600.0+3000,3000.0)
    xs=(np.arange(Wd)+0.5)/Wd*2-1;ys=(np.arange(Hd)+0.5)/Hd*2-1;X,Y=np.meshgrid(xs,ys);t=math.tan(fov/2)
    cp,sp=math.cos(pitch),math.sin(pitch);dx=X*t;dy=np.ones_like(X);dz=-Y*t*Hd/Wd
    d=np.stack([dx,dy*cp+dz*sp,dz*cp-dy*sp],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
    hit=d[...,2]<-1e-3;tt=np.where(hit,camh/np.maximum(-d[...,2],1e-3),0)
    P=np.stack([cx+d[...,0]*tt,cy+d[...,1]*tt,np.zeros_like(tt)],-1)
    lat=(2*t/outfw)*tt;dep=lat/np.maximum(-d[...,2],0.03)
    N=Wd*Hd
    Mk=np.zeros((4,8,4),np.float32);Mk[...,0]=mr
    PB=mipatlas(np.asarray(Image.open({'g8o':'/tmp/gv/s7/T_CV_Pebbles.png','g8':'/tmp/gv/s7/T_CV_Pebbles.png','g7':'/tmp/gv/s7/T_CV_Pebbles.png','g6':'/tmp/gv/s6/T_CV_Pebbles.png'}.get(var,'/tmp/gv/s4/T_CV_Pebbles.png'))).astype(np.float32)/255.0)
    Cb=np.tile(np.array([0.42,0.30,0.19],np.float32),(N,1))
    pixd=dict(WP=P.reshape(N,3),Cb=Cb,Nb=np.tile([0,0,1.0],(N,1)),Ng=np.tile([0,0,1.0],(N,1)),W=np.stack([np.minimum(dep,1e5).reshape(N),np.minimum(lat,1e5).reshape(N),np.zeros(N)],1))
    prm=dict(ON=1.0,Rb=0.9,TS=0.0)
    pb='Pb' in mix
    I1=['Cb','Rb','WP','Mk','ON','W']+(['Pb'] if pb else []);I2=['Nb','Ng','WP','Mk','ON','TS','W']+(['Pb'] if pb else [])
    TEX={'Mk':Mk,'Pb':PB}
    mm=re.sub(r'return float4\(([^;]*),1\.0\);',r'return float3(\1);',mix).replace('return float4(Cb,Rb);','return Cb;').replace('return float4(c,rr);','return c;')
    c=hl.run(mm,I1,TEX,prm,pixd,npix=N)[:,:3]
    n=hl.run(nrm,I2,TEX,prm,pixd,npix=N)[:,:3]
    L=np.array([float(os.environ.get('SUNX','0.55')),0.45,0.5]);L/=np.linalg.norm(L)
    lit=c*(0.45+1.6*np.clip(n@L,0,1))[:,None]
    img=np.clip(lit,0,1)**(1/2.2);img=img.reshape(Hd,Wd,3);img[~hit]=[0.62,0.72,0.85]
    return (img*255).astype(np.uint8)
if __name__=='__main__':
    var,mr,tile,W,H,ch,pt,out=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]),sys.argv[8]
    im=render(var,mr,tile,W,H,ch,pt);Image.fromarray(im).save(out);print('ok',out)
