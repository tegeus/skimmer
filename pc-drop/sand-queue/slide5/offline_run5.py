import sys,math,numpy as np
exec(open('/tmp/s5/model5.py').read())
src=open('/tmp/rp/slide4_test.py').read();exec(src[src.index('def trough'):src.index('PPS=')])
def setup(deg=36):
    nx,ny=176,150;ii,jj=np.indices((ny,nx));X=jj*cs;Y=ii*cs
    fy=Y/100.0;top=6.0;bot=26.0;t=math.tan(math.radians(deg))
    nat=np.where(fy<top,0,np.where(fy<bot,-(fy-top)*t,-(bot-top)*t))*100.0
    d0,f0=trough(30,np.arange(-1500,1500,cs));D=np.zeros_like(nat);F=np.zeros_like(nat)
    yc=int(9.0/0.25);xs=(X>=500)&(X<=3800)
    for k in range(len(d0)):
        r=yc+k-60
        if 0<=r<ny:D[r,xs[r]]=d0[k];F[r,xs[r]]=f0[k]
    return ii,jj,X,Y,nat,D,F
def run(fps,smooth=True,times=(0,0.5,1,2,3,10,20),deg=36):
    ii,jj,X,Y,nat,D,F=setup(deg);Mm=np.zeros_like(D);m0=D.sum();out={}
    pps=2*fps;sc=min(max(1.0/fps,0.004)/0.05,1.0);n=int(max(times)*pps)
    for t in range(n+1):
        tt=t/pps
        for w in times:
            if abs(tt-w)<0.5/pps and w not in out:out[w]=(D.copy(),F.copy(),Mm.copy())
        if t<n:D,F,Mm=step(D,F,Mm,nat,ii,jj,X,Y,t//2,P,sc,smooth)
    return dict(ii=ii,jj=jj,X=X,Y=Y,nat=nat,out=out,dm=D.sum()-m0)
if __name__=="__main__":
    for fps in (20,30,45,60):
        r=run(fps,times=(0,1,2,3,10,15,20))
        s=[]
        for w in (1,2,3,10,15,20):
            D,F,Mm=r['out'][w];M=np.abs(Mm);mw=ss(0,0.45,M)
            s.append(f"t{w}: slid {np.sum(mw>0.5)*cs*cs/1e4:.0f} m2, flowing {np.sum(Mm<0)*cs*cs/1e4:.0f} m2")
        D0=r['out'][0][0];D3=r['out'][3][0];ch=np.abs(D3-D0)>2
        rows=np.nonzero(ch.any(1))[0]
        print(f"fps {fps}: mass {r['dm']:+.3f} reach {(rows.max()-rows.min())*cs/100 if len(rows) else 0:.1f} m | "+"; ".join(s))
