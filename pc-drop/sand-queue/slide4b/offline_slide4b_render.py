exec(open('/tmp/rp/slide4b.py').read())
exec(open('/tmp/rp/slide4_test.py').read().split('PPS=')[0].split("from PIL")[1].join(["from PIL",""]) if False else "")
from PIL import Image,ImageDraw
import math,sys
src=open('/tmp/rp/slide4_test.py').read();exec(src[src.index('def trough'):src.index('PPS=')])
MODE=sys.argv[1] if len(sys.argv)>1 else "slide4"
nx,ny=176,150;ii,jj=np.indices((ny,nx));X=jj*cs;Y=ii*cs
fy=Y/100.0;top=6.0;bot=26.0
nat=np.where(fy<top,0,np.where(fy<bot,-(fy-top)*math.tan(math.radians(38)),-(bot-top)*math.tan(math.radians(38))))*100.0
d0,f0=trough(30,np.arange(-1500,1500,cs));D=np.zeros_like(nat);F=np.zeros_like(nat)
yc=int(9.0/0.25);xs=(X>=500)&(X<=3800)
for k in range(len(d0)):
    r=yc+k-60
    if 0<=r<ny:D[r,xs[r]]=d0[k];F[r,xs[r]]=f0[k]
P2=dict(P)
if MODE=="slide3":P2.update(TD=0.62*cs,KD=0.2*(0.35+0.65*0.5),GAIN=6.0*0.0,LM=1e9)
B=np.zeros_like(D);fr={};PPS=60;mass0=D.sum()
for t in range(3*PPS+1):
    tt=t/PPS
    for want in (0,0.5,1,2,3):
        if abs(tt-want)<1e-6:fr[want]=(D.copy(),F.copy(),B.copy())
    if t<3*PPS:D,F,B=step(D,F,nat,ii,jj,t//2,P2,0.6667)
print(MODE,"mass change",round(D.sum()-mass0,3),"max lower",round(-(D).min(),1),"max raise",round(D.max(),1))
cam=np.array([-5000.0,1300.0,2600.0]);tgt=np.array([2200.0,1300.0,-700.0])
fwd=tgt-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1.0]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd)
Wp,Hp=960,540;f=Wp/2/math.tan(math.radians(30))
sun=np.array([math.cos(math.radians(28))*math.cos(math.radians(60)),math.cos(math.radians(28))*math.sin(math.radians(60)),math.sin(math.radians(28))])
def render(D,F,B,T):
    H=nat+D;gy,gx=np.gradient(H,cs);N=np.dstack([-gx,-gy,np.ones_like(H)]);N/=np.linalg.norm(N,axis=2)[...,None]
    lam=np.clip(N@sun,0,1)*0.85+0.35
    dd=np.dstack([-gx,-gy]);dl=np.linalg.norm(dd,axis=2)+1e-4;dd/=dl[...,None]
    st=np.modf((X*dd[...,0]+Y*dd[...,1])/150.0-T*2.0+np.sin((X*-dd[...,1]+Y*dd[...,0])/70.0)*0.6)[0]%1.0
    sw=ss(0,0.5,st)*ss(1,0.5,st);fl=np.clip(B*0.3,0,1)
    alb=np.array([0.60,0.44,0.27])[None,None,:]*(1-0.07*np.clip(F,0,1)*ss(0,60,-D))[...,None]
    col=alb*lam[...,None]*(1+(sw-0.5)*0.45*fl)[...,None]
    P3=np.dstack([X,Y,H])-cam;z=P3@fwd;sx=Wp/2+f*(P3@rt)/z;sy=Hp/2-f*(P3@up)/z
    im=Image.new('RGB',(Wp,Hp),(200,190,175));dr=ImageDraw.Draw(im)
    order=np.argsort(-z[:-1,:-1].ravel())
    c=np.clip(col,0,1);c=(np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)*255).astype(np.uint8)
    for o in order:
        r,q=divmod(o,nx-1)
        dr.polygon([(sx[r,q],sy[r,q]),(sx[r,q+1],sy[r,q+1]),(sx[r+1,q+1],sy[r+1,q+1]),(sx[r+1,q],sy[r+1,q])],fill=tuple(c[r,q]))
    return im
ims=[]
for want in (0,0.5,1,2,3):
    im=render(*fr[want],want).resize((480,270));ImageDraw.Draw(im).text((5,5),f"{MODE} t={want}s (85 m back)",fill=(0,0,0));ims.append(im)
S=Image.new('RGB',(480*5,540),(255,255,255))
for k,im in enumerate(ims):S.paste(im,(480*k,0))
for k,want in enumerate((0,0.5,1,2,3)):
    big=render(*fr[want],want);cr=big.crop((330,120,810,390));ImageDraw.Draw(cr).text((5,5),f'2x zoom t={want}s',fill=(0,0,0));S.paste(cr,(480*k,270))
S.save(f'/tmp/rp/{MODE}_frames.png')
# difference strip from top view
Dd=fr[3][0]-fr[0][0];g=(np.clip(128+Dd*2,0,255)).astype(np.uint8);Image.fromarray(g).resize((nx*3,ny*3)).save(f'/tmp/rp/{MODE}_topdiff.png')
