import numpy as np,sys
from PIL import Image
def vh(i):return (np.sin(i[...,0]*127.1+i[...,1]*311.7)*43758.5453)%1.0
def vn(p):
    i=np.floor(p);f=p-i;s=f*f*(3-2*f)
    a=vh(i);b=vh(i+[1,0]);c=vh(i+[0,1]);d=vh(i+[1,1])
    return (a*(1-s[...,0])+b*s[...,0])*(1-s[...,1])+(c*(1-s[...,0])+d*s[...,0])*s[...,1]
px=12.5
W,H=int(3200/px),int(6400/px)
y,x=np.mgrid[0:H,0:W]*px;x=x-1600.0
cx=600*np.sin(y/2500.0)
X=x-cx
q=np.stack([x,y+777],-1)
nz=(vn(q/800.0)+0.5*vn(q/330.0+[5.1,2.3]))/0.75-1.0
# scrape: deep tip groove at X=-250 (1.5m wide, 60cm deep), wide shallow scrape X in [-250,250] 20cm, outer bank beyond 250 (bank2 shape)
D=np.zeros_like(x)
D+=-60*np.clip(1-(np.abs(X+250)/90)**2,0,1)
D+=np.where((X>-250)&(X<300),-20*np.clip(1-np.abs(X-25)/280,0,1)**0.5,0)
ed=np.clip(X-300,0,None);bw=500.0;r=ed/bw
bb=np.where(r<0.22,np.clip(r/0.22,0,1)**2*(3-2*np.clip(r/0.22,0,1)),np.exp(-((r-0.22)/0.45)**2))*(X>300)
lump=(0.7+0.3*nz)*(0.7+0.6*vn(q/110.0+[3.7,1.9]))*(0.55+0.45*np.clip((vn(q/1800.0+[1.3,7.1])-0.25)/0.35,0,1))
D+=35*(1-np.exp(-bb*lump*1.4))
m=np.clip((np.abs(D)>2)*1.0,0,1)
from scipy.ndimage import gaussian_filter,map_coordinates
m=gaussian_filter(m,2)
# ripples base normal
ph=(x*0.8+y*0.6)/70.0*6.283+np.sin(y/300)*2
rgx=0.08*np.cos(ph)*0.8;rgy=0.08*np.cos(ph)*0.6
def grad(A,e):
    k=int(round(e/px));
    gx=(np.roll(A,-k,1)-np.roll(A,k,1))/(2*k*px);gy=(np.roll(A,-k,0)-np.roll(A,k,0))/(2*k*px);return gx,gy
def norm(new):
    gx,gy=grad(D,25.0)
    rx,ry=rgx*(1-0.6*m),rgy*(1-0.6*m)
    if not new:
        kr=1+1.5*m;nx,ny=rx+gx*kr,ry+gy*kr  # n2 - g*kr
    else:
        kr=1+0.6*m
        pat=0.55+0.9*vn(q/900.0+[2.2,8.4])
        ch=np.clip(np.maximum(m,np.abs(D)/40.0),0,1)
        def ng(s,o):
            e=s*0.25;a=vn((q+[e,0])/s+o);b_=vn((q-[e,0])/s+o);c=vn((q+[0,e])/s+o);d=vn((q-[0,e])/s+o)
            return (a-b_)/(2*e)*s,(c-d)/(2*e)*s
        n1x,n1y=ng(60.0,[1.7,4.1]);n2x,n2y=ng(220.0,[6.3,0.9])
        dpt=np.clip(-D/60,0,1)
        k2=kr*pat*(1+1.2*dpt)
        nx=rx+gx*k2+(n1x*0.1+n2x*0.14)*ch
        ny=ry+gy*k2+(n1y*0.1+n2y*0.14)*ch
    n=np.stack([-nx,-ny,np.ones_like(nx)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
L=np.array([-0.55,0.35,0.55]);L/=np.linalg.norm(L)
def shade(n,new):
    d=np.clip(n@L,0,1);col=np.array([0.80,0.62,0.43])
    tint=1-(0.35 if not new else 0.6)*0.16*np.clip(-D/60,0,1)
    return np.clip(col*(0.28+0.85*d[...,None])*tint[...,None],0,1)
def view(img):
    # oblique view from 85 m behind at 30 deg down: foreshorten y by 0.5 and downsample by 2 (13 cm px at 85m ~ 1280 wide)
    h,w,_=img.shape;out=np.array(Image.fromarray((img*255).astype(np.uint8)).resize((w//2,h//4),Image.BILINEAR))
    return out
A=view(shade(norm(False),False));B=view(shade(norm(True),True))
im=np.concatenate([A,np.zeros((A.shape[0],6,3),np.uint8),B],1)
Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3)).save('/tmp/sn/sn.jpg',quality=88)
print(A.shape)
