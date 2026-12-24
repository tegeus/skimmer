import sys,math,numpy as np
exec(open('/tmp/s5/model6.py').read())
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
def run(fps,eight=True,times=(0,0.5,1,2,3,10,20),deg=36,Pp=None):
    ii,jj,X,Y,nat,D,F=setup(deg);Mm=np.zeros_like(D);m0=D.sum();out={}
    pps=2*fps;sc=min(max(1.0/fps,0.004)/0.05,1.0);n=int(max(times)*pps)
    for t in range(n+1):
        tt=t/pps
        for w in times:
            if abs(tt-w)<0.5/pps and w not in out:out[w]=(D.copy(),F.copy(),Mm.copy())
        if t<n:D,F,Mm=step(D,F,Mm,nat,ii,jj,X,Y,t//2,Pp or P,sc,eight)
    return dict(ii=ii,jj=jj,X=X,Y=Y,nat=nat,out=out,dm=D.sum()-m0)
def reach(r):
    D0=r['out'][0][0];D3=r['out'][3][0];below=(D3-D0)[44:]
    cr=np.array([(np.nonzero(np.abs(below[:,c])>2)[0].max()*cs/100 if (np.abs(below[:,c])>2).any() else 0) for c in range(20,152)])
    return cr
def settle(r):
    D2,_,M2=r['out'][2];D3,_,M3=r['out'][3];return np.sum(M3<0)
if __name__=="__main__":
    for e8 in (False,True):
        cr=reach(run(30,e8,times=(0,3)))
        dd=np.abs(np.diff(cr))
        print('8dir' if e8 else '4dir','reach mean %.1f p90 %.1f max %.1f | side roughness (mean |step| between columns) %.2f m, std %.2f'%(cr.mean(),np.percentile(cr,90),cr.max(),dd.mean(),cr.std()))
