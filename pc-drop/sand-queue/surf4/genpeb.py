import numpy as np,math
from PIL import Image
rng=np.random.default_rng(7)
N=1024;TILE=200.0;px=TILE/N
H=np.zeros((N,N),np.float32);NX=np.zeros((N,N),np.float32);NY=np.zeros((N,N),np.float32);RK=np.ones((N,N),np.float32)
def place(r,cnt,rk_lo,rk_hi):
    for _ in range(cnt):
        cx,cy=rng.uniform(0,TILE,2);rr=r*math.exp(rng.normal(0,0.25));asp=rng.uniform(1.0,1.7);an=rng.uniform(0,math.pi)
        ht=rr*rng.uniform(0.3,0.45);rank=rng.uniform(rk_lo,rk_hi)
        a=rr*asp;R=int(math.ceil(a/px))+2;ix=int(cx/px);iy=int(cy/px)
        xs=(np.arange(ix-R,ix+R+1))%N;ys=(np.arange(iy-R,iy+R+1))%N
        gx=(np.arange(ix-R,ix+R+1)+0.5)*px-cx;gy=(np.arange(iy-R,iy+R+1)+0.5)*px-cy
        X,Y=np.meshgrid(gx,gy);ca,sa=math.cos(an),math.sin(an)
        u=(ca*X+sa*Y)/a;v=(-sa*X+ca*Y)/rr;d2=u*u+v*v
        m=d2<1.0
        if not m.any():continue
        prof=np.where(m,ht*np.power(np.clip(1-d2,0,1),0.45),0)
        sub=H[np.ix_(ys,xs)];take=prof>sub
        sub=np.where(take,prof,sub);H[np.ix_(ys,xs)]=sub
        RK[np.ix_(ys,xs)]=np.where(take,rank,RK[np.ix_(ys,xs)])
place(0.5,26000,0.0,0.75)
place(1.2,6000,0.05,0.85)
place(2.6,1300,0.15,0.95)
place(5.0,260,0.3,0.98)
place(8.5,40,0.5,0.99)
gy,gx=np.gradient(np.pad(H,1,mode='wrap'),px)
gx=gx[1:-1,1:-1];gy=gy[1:-1,1:-1]
nx=np.clip(-gx,-1,1);ny=np.clip(-gy,-1,1)
hn=np.clip(H/3.0,0,1)
img=np.dstack([nx*0.5+0.5,ny*0.5+0.5,hn,RK])
Image.fromarray((np.clip(img,0,1)*255+0.5).astype(np.uint8),'RGBA').save('T_CV_Pebbles.png')
np.save('peb.npy',img.astype(np.float32))
print('cover',(H>0.01).mean(),'hmax',H.max())
