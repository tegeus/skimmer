import re,numpy as np
t=open('/mnt/project-files/r1_wing_mpc_log.txt').read()
rows=re.findall(r'(\d\.\d):(-?\d+),(-?\d+),(-?\d+),(-?\d+),r(-?\d+),y(-?\d+),w([^ ]+)',t)
cs=25.0
print("t  roll  WZ   cells_cut(shader rules, ground 1337)  max_depth  (fixed macro, cap 150)")
for tt,sx,sy,sz,sp,r,y,w in rows:
    f=w.split('/');WX,WY,WZ,WD=float(f[2]),float(f[3]),float(f[4]),float(f[5])
    yr=np.radians(float(y));rr=np.radians(float(r))
    Fv=np.array([np.cos(yr),np.sin(yr)]);Rv=np.array([-np.sin(yr),np.cos(yr)])
    Sv=Rv if float(r)>0 else -Rv
    U=np.array([*(Sv*np.sin(abs(rr))),np.cos(rr)])
    if U[2]<=0.2: print(tt,r,WZ,'skipped (UZ<=0.2, wing near vertical)');continue
    g=np.arange(-1600,1601,cs);X,Y=np.meshgrid(g+WX,g+WY)
    dx=X-WX;dy=Y-WY;ws=dx*Sv[0]+dy*Sv[1];wf=dx*Fv[0]+dy*Fv[1]
    w_=np.maximum(-ws,0);fm=-250-0.45*w_;fx=200+0.55*w_;sh=np.clip(fm-wf,0,float(sp)*0.09)
    qx=X+Fv[0]*sh-Sv[0]*np.maximum(ws,0);qy=Y+Fv[1]*sh-Sv[1]*np.maximum(ws,0)
    zw=WZ+max(0,1337-WZ-150)-(U[0]*(qx-WX)+U[1]*(qy-WY))/U[2]
    inP=(ws<=80)&(ws>=-1200)&(wf+sh>=fm)&(wf<=fx)
    tg=np.maximum(zw-1337,-150)
    cut=inP&(tg<0)
    wd=(cut.any(0).sum()) ; print(tt,r,WZ,int(cut.sum()),"%.0f"%(-tg[cut].min() if cut.any() else 0),"cut area m2 %.1f"%(cut.sum()*cs*cs/1e4))
