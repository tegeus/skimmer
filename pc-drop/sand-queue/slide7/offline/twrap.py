import sys,pickle,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
exec(open('/tmp/hl/ttrack.py').read().split('G=np.zeros')[0].split('print(fins)')[1])
body=open('/tmp/hl/tsim7_body.hlsl').read()
code="#define GS(q) 0.0\n"+body;ins=["UV","P","S","G","SX","SY","VX","VY","PSX","PSY","PVX","PVY","CX","CY","DT","SO","TO","T","DB"]
G=np.zeros((4,4),np.float32);T=np.zeros((512,512,4),np.float32)
sx=0.0;vx=1000.0;dt=1/30;psx=sx;pvx=vx;res=[]
for f in range(60):
    if f==45:sx+=1024000.0
    S,CX=fine_map(sx if f<45 else sx-1024000.0)
    CXw=CX if f<45 else CX+1024000.0
    prm=dict(SX=sx,SY=0.0,VX=vx,VY=0.0,PSX=psx,PSY=0.0,PVX=pvx,PVY=0.0,CX=CXw,CY=0.0,DT=dt,SO=1.0,TO=1.0,T=f*dt,DB=0.0)
    if f>=45:S=np.zeros_like(S)
    T=hl.run(code,ins,{"P":T,"S":S,"G":G},prm,uvdims=(512,512)).copy()
    psx,pvx=sx,vx;sx+=vx*dt
    if f in (44,45,46):res.append((f,float(T[...,0].max()),float(T[...,1].max()),int((T[...,1]>0.5).sum())))
print("frame, R max, G max, groove cells:",res)
S,CX=fine_map(0.0)
T=np.zeros((512,512,4),np.float32)
for f in range(3):
    T=hl.run(code,ins,{"P":T,"S":S,"G":G},dict(SX=0.0,SY=0.0,VX=vx,VY=0.0,PSX=0.0,PSY=0.0,PVX=vx,PVY=0.0,CX=CX,CY=0.0,DT=dt,SO=1.0,TO=1.0,T=f*dt,DB=2.0),uvdims=(512,512)).copy()
print("debug 2 raw fine sample: R max %.2f G max %.2f"%(T[...,0].max(),T[...,1].max()))
