import numpy as np
from PIL import Image,ImageDraw
cs=25.0;H,W=60,200
x=np.arange(W)*cs
def nat_profile(deg):
    t=np.tan(np.radians(deg));z=np.clip((x-1500)*t,0,None);z=np.minimum(z,(3500-1500)*t);return np.tile(z,(H,1))
ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
FK=2.0;KF=0.0
def run(deg,disturb,passes=1200):
    N=nat_profile(deg);D=np.zeros((H,W));F=np.zeros((H,W))
    if disturb:F[20:40,110:118]=1.0;D[20:40,110:118]=-40.0
    m0=D.sum();rng=np.random.default_rng(0);T0=0.7*cs
    for k in range(passes):
        h0=N+D;oS=np.zeros_like(D);iS=np.zeros_like(D)
        for sh in ((0,1),(0,-1),(1,0),(-1,0)):
            Nn=np.roll(N,sh,(0,1));Dn=np.roll(D,sh,(0,1));Fn=np.roll(F,sh,(0,1));hn=Nn+Dn
            h1=0.5;vn=0.5;Te=T0;fd=ss(0.25,0.6,np.maximum(F,Fn));kk=0.2*(0.35+0.65*h1)*(1-KF*fd);Td=0.62*cs
            oS+=kk*np.maximum(0,(h0-hn)-((1-fd)*np.maximum(Te,N-Nn)+fd*Td))
            iS+=kk*np.maximum(0,(hn-h0)-((1-fd)*np.maximum(Te,Nn-N)+fd*Td))
        oS[:,0]=oS[:,-1]=iS[:,0]=iS[:,-1]=0
        D=D-oS+iS;fl=(oS+iS)*3;F=np.maximum(F*0.9985,np.clip(fl*FK,0,1))
    return N,D,F,m0
rows=[]
for deg,dist in ((38,False),(38,True),(20,True)):
    N,D,F,m0=run(deg,dist);
    moved=np.abs(D).sum()*cs*cs/1e6;mass=(D.sum()-m0)*cs*cs/1e6
    prof0=N[30];prof=(N+D)[30]
    rows.append((f"{deg}deg face, {'disturbed at top' if dist else 'undisturbed'}: sand moved {moved:.2f} m3, mass change {mass:+.4f} m3, slide cells {(np.abs(D)>2).sum()}",prof0,prof))
im=Image.new('RGB',(800,170*len(rows)),'white');d=ImageDraw.Draw(im)
for r,(t,p0,p1) in enumerate(rows):
    y0=170*r+160;sc=130/max(p0.max(),1)
    for i in range(W-1):
        d.line([(i*4,y0-p0[i]*sc),((i+1)*4,y0-p0[i+1]*sc)],fill=(170,170,170),width=3)
        d.line([(i*4,y0-p1[i]*sc),((i+1)*4,y0-p1[i+1]*sc)],fill=(170,90,20),width=1)
    d.text((6,170*r+4),t,fill=(0,0,0));print(t)
d.text((6,170*len(rows)-14),"grey = natural slope, brown = after 1200 passes (10 s at 120 Hz)",fill=(0,0,0))
im.save('/mnt/project-files/cobra-vanguard/sand/queue/slide_offline_check.png')
