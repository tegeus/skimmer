import math,numpy as np,sys
sys.argv=['x'];exec(open('/tmp/rp/replay.py').read().split('ims=[]')[0])
from PIL import Image,ImageDraw
def P(r,pen,V,slip=0.0,yaw=90.0):
    y=math.radians(yaw);F=np.array([math.cos(y),math.sin(y)]);S=np.array([F[1],-F[0]]);ar=math.radians(r)
    U=np.array([S[0]*math.sin(ar),S[1]*math.sin(ar),math.cos(ar)]);sl=math.radians(yaw+slip)
    return dict(A=np.array([0.0,0.0]),WZ=G0-pen,S=S,F=F,U=U,v=V*np.array([math.cos(sl),math.sin(sl)]),r=r)
def relax(h,cs=25.0,n=400):
    for _ in range(n):
        d=np.diff(h);ex=np.maximum(0,np.abs(d)-0.7*cs)*np.sign(d)*0.135;h[:-1]+=ex;h[1:]-=ex
    return h
cs=25.0;x=np.arange(-1500,1500,cs)
rows=[]
for r,pen in ((15,200),(30,450),(45,650),(67,740),(80,760)):
    out=[]
    for fn in (cut_old,cut_new):
        qx,qy=np.meshgrid(x,np.array([-400.0]));c=fn(qx,qy,P(r,pen,8000))[0]
        out.append((c.copy(),relax(c.copy())))
    rows.append((r,pen,out))
    print(r,pen,'old depth %.0f width %.1f m | new depth %.0f width %.1f m | after slump new depth %.0f width %.1f'%(-out[0][0].min(),(out[0][0]<-5).sum()*cs/100,-out[1][0].min(),(out[1][0]<-5).sum()*cs/100,-out[1][1].min(),(out[1][1]<-5).sum()*cs/100))
W,H=900,120;im=Image.new('RGB',(W*2+20,H*len(rows)+30),(255,255,255));d=ImageDraw.Draw(im)
d.text((10,5),"scrape4 now: cut / after slump",fill=(0,0,0));d.text((W+30,5),"scrape5: cut / after slump",fill=(0,0,0))
for i,(r,pen,out) in enumerate(rows):
    for j,(c,s) in enumerate(out):
        ox=j*(W+20);oy=30+i*H;sc=W/len(x)
        d.line([(ox,oy+20),(ox+W,oy+20)],fill=(200,200,200))
        for arr,col in ((c,(150,150,150)),(s,(180,90,20))):
            pts=[(ox+k*sc,oy+20-arr[k]*0.25) for k in range(len(x))];d.line(pts,fill=col,width=2)
        d.text((ox+5,oy+90),f"bank {r} deg, tip {pen/100:.1f} m in sand",fill=(0,0,0))
im.save('/tmp/rp/banks.png')
qx,qy=np.meshgrid(np.arange(-3000,3000,cs),np.arange(-2000,6000,cs));D=np.zeros_like(qx)
for k in range(60):
    p=P(25,250,500,slip=40);p['A']=np.array([0.0,500*k/30.0*math.sin(math.radians(130))*-1])
    p['A']=500*k/30.0*np.array([math.cos(math.radians(130)),math.sin(math.radians(130))]);D=np.minimum(D,cut_new(qx,qy,p))
print('creep 5 m/s 2 s cut cells',(D<-5).sum())
