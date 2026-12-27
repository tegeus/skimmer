import sys,numpy as np
sys.path.insert(0,'/tmp/t21b');sys.path.insert(0,'/tmp/p23');sys.path.insert(0,'/tmp/g21b');sys.path.insert(0,'/tmp/hl')
import tri21,off2,off3,offtri
V=float(sys.argv[1]);kv=eval(sys.argv[2]) if len(sys.argv)>2 else {};pk=eval(sys.argv[3]) if len(sys.argv)>3 else {}
G=tri21.G;G.PK.update(pk)
cam,look=off3.gamecam();cs,Q,pkk=tri21.run(V,cam,kv)
W,H=1920,1080;tf=1.0
cam=np.array(cam);fwd=np.array(look)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd)
vis=(Q[:,0]>0.002)&(cs[:,0,2]>-500);idx=np.where(vis)[0]
v=cs[idx]-cam;z=v@fwd;px=np.stack([W/2+(v@rt)/z/tf*W/2,H/2-(v@up)/z/tf*W/2],-1)
ok=(z.min(1)>1)
def clip(poly):
    for ax,lim,sg in ((0,0,1),(0,W,-1),(1,0,1),(1,H,-1)):
        out=[]
        for i in range(len(poly)):
            P1=poly[i];P2=poly[(i+1)%len(poly)];i1=(P1[ax]-lim)*sg>=0;i2=(P2[ax]-lim)*sg>=0
            if i1:out.append(P1)
            if i1!=i2:t=(lim-P1[ax])/(P2[ax]-P1[ax]);out.append(P1+(P2-P1)*t)
        poly=out
        if not poly:return 0.0
    x=np.array([p[0] for p in poly]);y=np.array([p[1] for p in poly]);return 0.5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
area=np.array([clip(list(px[k])) if ok[k] else 0.0 for k in range(len(idx))])
d=np.linalg.norm(cs[idx].mean(1)-cam,axis=1)
print(f"V {V} kv {kv} pk {pk}: visible tris {len(idx)}, covered px {area.sum()/1e6:.2f}M ({area.sum()/(W*H):.2f} screens)")
for lo,hi in ((0,30),(30,60),(60,100),(100,200),(200,1e9)):
    m=(d>=lo)&(d<hi);print(f"  dist {lo}-{hi} m: {m.sum()} tris, {area[m].sum()/1e6:.2f}M px")
rng=np.random.default_rng(1);sel=rng.choice(len(idx),min(1500,len(idx)),replace=False);tot=0;filled=0;alsum=0
for k in sel:
    p=px[k]
    if not ok[k] or area[k]>200000:continue
    x0,x1=int(p[:,0].min()),int(p[:,0].max())+2;y0,y1=int(p[:,1].min()),int(p[:,1].max())+2
    gy,gx=np.mgrid[y0:y1,x0:x1]+0.5;a_=p[1]-p[0];b_=p[2]-p[0];det=a_[0]*b_[1]-a_[1]*b_[0]
    if abs(det)<1e-9:continue
    rx=gx-p[0,0];ry=gy-p[0,1];w1=(rx*b_[1]-ry*b_[0])/det;w2=(a_[0]*ry-a_[1]*rx)/det;m=(w1>=0)&(w2>=0)&(w1+w2<=1)
    if m.sum()==0:continue
    u,vv=offtri.remap(w2,w1+0.5*w2,np.floor(Q[idx[k],3]));al=off2.opa(u[m],vv[m],Q[idx[k]],pkk)
    tot+=m.sum();filled+=(al>0.02).sum();alsum+=al.sum()
print(f"  sampled: {filled/tot:.2f} of covered pixels have alpha>0.02; mean alpha {alsum/tot:.3f}; alpha-mass per covered px")
print("ALPHAMASS",area.sum()*alsum/tot/1e6)
print("area pct",np.percentile(area,[50,90,99,99.9]).round(0),"top share",np.sort(area)[-100:].sum()/area.sum())
k=np.argsort(-area)[:3]
for j in k:print(area[j],d[j],cs[idx[j]],Q[idx[j]])
for cut in (15,25,35):
    m=d>=cut;print(f"cut {cut} m: covered {area[m].sum()/1e6:.1f}M px, {m.sum()} tris; >=60m share of rest",area[m&(d>=60)].sum()/max(area[m].sum(),1))
print("30-60 pct",np.percentile(area[(d>=30)&(d<60)],[50,90,99]).round(0))
