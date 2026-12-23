import re,math,numpy as np
from PIL import Image,ImageDraw
t=open('/mnt/project-files/r1_wing_mpc_log.txt').read()
blk=re.findall(r'TRK (.*)',t)[0]
R=[]
for m in re.finditer(r'(\d+\.\d):(-?\d+),(-?\d+),(-?\d+),(\d+),r(-?\d+),y(-?\d+),w([^ ]+)',blk):
    w=m.group(8).split('/');R.append([float(m.group(1)),int(m.group(2)),int(m.group(3)),int(m.group(6)),int(m.group(7)),float(w[2]),float(w[3]),float(w[4])])
R=np.array(R,float)
G0=1337.0
def pose(tt):
    T=R[:,0];sx=np.interp(tt,T,R[:,1]);sy=np.interp(tt,T,R[:,2]);r=np.interp(tt,T,R[:,3])
    yw=np.unwrap(np.radians(R[:,4]));y=np.interp(tt,T,yw)
    wx=np.interp(tt,T,R[:,5]);wy=np.interp(tt,T,R[:,6]);wz=np.interp(tt,T,R[:,7])
    dt=0.01;vx=(np.interp(tt+dt,T,R[:,1])-np.interp(tt-dt,T,R[:,1]))/(2*dt);vy=(np.interp(tt+dt,T,R[:,2])-np.interp(tt-dt,T,R[:,2]))/(2*dt)
    F=np.array([math.cos(y),math.sin(y)]);Rt=np.array([-F[1],F[0]]);d=np.array([wx-sx,wy-sy]);S=Rt*np.sign(d@Rt)
    ar=math.radians(abs(r));U=np.array([S[0]*math.sin(ar),S[1]*math.sin(ar),math.cos(ar)])
    return dict(A=np.array([wx,wy]),WZ=wz,S=S,F=F,U=U,v=np.array([vx,vy]),r=r)
def cut_old(qx,qy,P):
    A,S,F,U,WZ=P['A'],P['S'],P['F'],P['U'],P['WZ'];V=np.hypot(*P['v'])
    if U[2]<=0:return None
    lf=max(0.0,G0-WZ-150.0);uz=max(U[2],0.2)
    dx=qx-A[0];dy=qy-A[1];ws=dx*S[0]+dy*S[1];wf=dx*F[0]+dy*F[1]
    sw=V*0.09;w=np.maximum(-ws,0);fm=-250-0.45*w;fx=200+0.55*w
    sh=np.clip(fm-wf,0,sw);qex=qx+F[0]*sh-S[0]*np.maximum(ws,0);qey=qy+F[1]*sh-S[1]*np.maximum(ws,0)
    zw=WZ+lf-(U[0]*(qex-A[0])+U[1]*(qey-A[1]))/uz
    inP=(ws<=80)&(ws>=-1200)&(wf+sh>=fm)&(wf<=fx)
    tg=np.maximum(zw-G0,-150.0);return np.where(inP&(tg<0),tg,0.0)
def cut_new(qx,qy,P):
    A,S,F,U,WZ=P['A'],P['S'],P['F'],P['U'],P['WZ'];v=P['v'];V=np.hypot(*v)
    if U[2]<=0:return None
    u=v/V if V>50 else F;sw=min(V*0.09,3000.0)
    pen=max(0.0,G0-WZ);pe=300.0*(1.0-math.exp(-pen/300.0));lf=pen-pe;uz=max(U[2],0.2)
    a=u@S;b=u@F;g=(U[0]*u[0]+U[1]*u[1])/uz
    dx=qx-A[0];dy=qy-A[1];ws=dx*S[0]+dy*S[1];wf=dx*F[0]+dy*F[1]
    z0=WZ+lf-(U[0]*dx+U[1]*dy)/uz
    lo=np.zeros_like(qx);hi=np.full_like(qx,sw);ok=np.ones(qx.shape,bool)
    for c0,c1 in ((80.0-ws,-a),(ws+1200.0,a),(wf+250.0-0.45*ws,b-0.45*a),(200.0-0.55*ws-wf,-0.55*a-b),(G0-z0,g)):
        c0=np.broadcast_to(c0,qx.shape)
        if c1>1e-4:lo=np.maximum(lo,-c0/c1)
        elif c1<-1e-4:hi=np.minimum(hi,-c0/c1)
        else:ok&=c0>=0
    ok&=lo<=hi
    d=np.minimum(z0-g*lo,z0-g*hi)-G0
    return np.where(ok,np.maximum(np.minimum(d,0.0),-300.0),0.0)
def run(fn,fps,t0=0.3,t1=1.55,cs=25.0):
    P0=[pose(t) for t in np.arange(t0,t1,0.05)]
    xs=[p['A'][0] for p in P0];ys=[p['A'][1] for p in P0]
    x0,x1,y0,y1=min(xs)-1500,max(xs)+1500,min(ys)-1500,max(ys)+1500
    gx=np.arange(x0,x1,cs);gy=np.arange(y0,y1,cs);qx,qy=np.meshgrid(gx,gy);D=np.zeros_like(qx)
    for tt in np.arange(t0,t1,1.0/fps):
        P=pose(tt);c=fn(qx,qy,P)
        if c is not None:D=np.minimum(D,c)
    return D
ims=[]
for fn,nm in ((cut_old,'scrape4 (now)'),(cut_new,'scrape5')):
    for fps in (30,60):
        D=run(fn,fps);n=(D<-5).sum()
        img=(255-np.clip(-D/300*255,0,255)).astype(np.uint8)[::-1]
        im=Image.fromarray(img).convert('RGB');im=im.resize((im.width//2,im.height//2))
        ImageDraw.Draw(im).text((6,6),f"{nm} {fps} fps",fill=(255,0,0));ims.append(im)
        print(nm,fps,'cut cells',n)
W=sum(i.width for i in ims)+30;H=max(i.height for i in ims)
S=Image.new('RGB',(W,H),(255,255,255));x=0
for i in ims:S.paste(i,(x,0));x+=i.width+10
S.save('/tmp/rp/replay_bank.png');print(S.size)
