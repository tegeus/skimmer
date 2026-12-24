exec(open('/tmp/rp/slide4b.py').read())
import math
# 2D face scene as in render: 38 deg face, 30 deg groove; measure reach below groove and settle time
src=open('/tmp/rp/slide4_test.py').read();exec(src[src.index('def trough'):src.index('PPS=')])
nx,ny=176,150;ii,jj=np.indices((ny,nx));X=jj*cs;Y=ii*cs;fy=Y/100.0
nat=np.where(fy<6,0,np.where(fy<26,-(fy-6)*math.tan(math.radians(38)),-20*math.tan(math.radians(38))))*100.0
d0,f0=trough(30,np.arange(-1500,1500,cs));
for fps in (20,30,45,60):
    D=np.zeros_like(nat);F=np.zeros_like(nat);yc=36;xs=(X>=500)&(X<=3800)
    for k in range(len(d0)):
        r=yc+k-60
        if 0<=r<ny:D[r,xs[r]]=d0[k];F[r,xs[r]]=f0[k]
    m0=D.sum();dt=1.0/fps;sc=min(dt/0.05,1.0);npass=2*fps;settle=None;reach1=None;pk=0
    for t in range(4*npass):
        D,F,B=step(D,F,nat,ii,jj,t//2,P,sc)
        if t==npass-1:
            ch=np.abs(D-0)>2;rows=np.nonzero(ch[50:].any(axis=1))[0];reach1=(rows.max()*cs/100) if len(rows) else 0
        tot=B.sum();pk=max(pk,tot) if t else tot
        if settle is None and t>10 and tot<0.05*pk:settle=(t+1)/npass
    ch=np.abs(D)>2;rows=np.nonzero(ch[50:].any(axis=1))[0];reach=(rows.max()*cs/100) if len(rows) else 0
    print(f"{fps} fps: passes/s {npass}, k scale {sc:.2f}, slide reach below groove at 1 s {reach1:.1f} m, at 4 s {reach:.1f} m, settles (total flow under 5% of peak) at {settle if settle else '>4'} s, mass change {D.sum()-m0:+.3f}, scar {-(D[50:]).min():.0f} cm")
