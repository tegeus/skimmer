import numpy as np
from PIL import Image,ImageDraw
cs=25.0;N=(120,240)
def mark(theta,pen,spin=False,V=6000.0,frames=40,fps=60):
    H,W=N;y,x=np.mgrid[0:H,0:W]*cs;y=y-H*cs/2;x=x-W*cs*0.25
    D=np.zeros(N)
    for k in range(frames):
        if spin:
            a=k/frames*np.pi*0.9;cx,cy=0.0,-600.0
            Fv=np.array([-np.sin(a),np.cos(a)])*-1;Sv=np.array([np.cos(a),np.sin(a)])
            A=np.array([cx,cy])+Sv*1100;Vv=0.0
        else:
            Fv=np.array([1.0,0.0]);Sv=np.array([0.0,1.0]);A=np.array([k*V/fps,400.0]);Vv=V
        th=np.radians(theta);U=np.array([Sv[0]*np.sin(th),Sv[1]*np.sin(th),np.cos(th)])
        WZ=-pen
        dx=x-A[0];dy=y-A[1];ws=dx*Sv[0]+dy*Sv[1];wf=dx*Fv[0]+dy*Fv[1]
        w=np.maximum(-ws,0);fm=-250-0.45*w;fx=200+0.55*w;sh=np.clip(fm-wf,0,Vv*0.09)
        qx=x+Fv[0]*sh-Sv[0]*np.maximum(ws,0);qy=y+Fv[1]*sh-Sv[1]*np.maximum(ws,0)
        zw=WZ-(U[0]*(qx-A[0])+U[1]*(qy-A[1]))/U[2]
        nz=np.sin(x*0.031+np.sin(y*0.027)*2)*np.sin(y*0.043+x*0.019)
        inP=(ws<=80)&(ws>=-1200)&(wf+sh>=fm)&(wf<=fx)
        tg=np.where(zw<0,zw*(1+0.15*nz),0)
        D=np.where(inP&(tg<0),np.minimum(D,tg),D)
    return D
cases=[("bank 10deg, tip 40cm in",10,40,False),("bank 30deg, 60cm in",30,60,False),("bank 60deg, 80cm in",60,80,False),("flat touch 2deg, 15cm in",2,15,False),("spin on the spot, 30deg 40cm",30,40,True)]
ims=[]
for t,th,pen,sp in cases:
    D=mark(th,pen,sp);v=np.clip(-D/100.0,0,1)
    im=np.stack([255-v*200,235-v*180,200-v*170],-1).astype(np.uint8)
    I=Image.fromarray(im).resize((480,240),Image.NEAREST);d=ImageDraw.Draw(I);d.text((6,4),f"{t}: max depth {(-D.min()):.0f} cm, width {((D<-1).any(1).sum()*cs/100):.1f} m",fill=(0,0,0));ims.append(I)
S=Image.new('RGB',(480,240*len(ims)),'white')
for i,I in enumerate(ims):S.paste(I,(0,i*240))
S.save('/mnt/project-files/cobra-vanguard/sand/queue/scrape3_offline_marks.png')
print('ok')
