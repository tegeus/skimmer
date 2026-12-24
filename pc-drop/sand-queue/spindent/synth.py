import csv,math,numpy as np
A=np.load('/tmp/atl/atlas.npy');TVM=[0,1,2,1,3,2,3,0,2,1,1,0,3,1,2,3,2,1,0,1,1,3,2,3,0]
def tvk(a):c=math.floor(a/204800+0.5);return int(c-5*math.floor(c/5))
def gs(x,y):
    v=TVM[tvk(y)*5+tvk(x)];u=((x/204800+0.5)%1+0.000244140625+v)*0.25*8192-0.5;w=((y/204800+0.5)%1-0.000244140625)*2048-0.5
    i,j=int(w),int(u);fy,fx=w-i,u-j
    return float(A[i,j]*(1-fx)*(1-fy)+A[i,j+1]*fx*(1-fy)+A[i+1,j]*(1-fx)*fy+A[i+1,j+1]*fx*fy)
hdr=next(csv.reader(open('/mnt/project-files/sandpath_K48ext_30.csv')))
def make(fn,T,yawf,rock,below):
    X,Y=182000.0,222000.0;dt=1/30;rows=[];pw=None
    for k in range(int(T/dt)):
        t=(k+1)*dt;yw=yawf(t);fr=math.radians(yw);fw=(math.cos(fr),math.sin(fr));rt=(-fw[1],fw[0])
        r=math.radians(5.0);up=(rt[0]*math.sin(r),rt[1]*math.sin(r),math.cos(r))
        tx=X+rt[0]*1100*math.cos(r)-fw[0]*300+rock(t);ty=Y+rt[1]*1100*math.cos(r)-fw[1]*300
        tz=gs(tx,ty)-below
        if pw is None:pw=(tx-250000,ty)
        d=dict.fromkeys(hdr,'0')
        d.update(t=t,dt=dt,x=X,y=Y,z=gs(X,Y)+220,ground_z=gs(X,Y),yaw=yw,roll=5,WingX=tx,WingY=ty,WingZ=tz,WingSX=rt[0],WingSY=rt[1],WingFX=fw[0],WingFY=fw[1],WingUX=up[0],WingUY=up[1],WingUZ=up[2],WingDig=0,WingPX=pw[0],WingPY=pw[1],SimDT=dt,SimCX=X,SimCY=Y,SimPX=X,SimPY=Y,ShipX=X,ShipY=Y,ShipVX=0,ShipVY=0,ShipSpeed=0,Thrust=0.3,SandDry=1,ScrapeOn=1,TrackOn=1)
        rows.append(d);pw=(tx,ty)
    w=csv.DictWriter(open(fn,'w',newline=''),fieldnames=hdr);w.writeheader();w.writerows(rows)
make('/tmp/hl/spin.csv',6.0,lambda t:30.0*t,lambda t:0.0,78.0)
make('/tmp/hl/hover.csv',5.0,lambda t:0.0,lambda t:2.0*math.sin(t*9.0),50.0)
print('ok')
