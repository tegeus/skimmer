import numpy as np,math
from PIL import Image,ImageDraw
CT=((0,0),(0,1),(1,0.5))
def corners(hl,code,ins,prm,base,NQ):
    return np.stack([hl.run(code,ins,{},prm,pix=dict(base,U=np.tile(np.array(u,np.float32),(NQ,1))),npix=NQ)[:,:3]/100 for u in CT],1)
def remap(Ux,Uy,md):
    body=(md>15)&(md<=25)
    return (np.where(body,Ux*1.5,Ux),np.where(body,(Uy-0.5)*1.7321+0.5,(Uy-0.5)*1.5+0.5))
def render(cs,Q,pk,cam,look,opa,GS,W=960,H=540,fov=32,tag="",ship=None):
    cam=np.array(cam,float);fwd=np.array(look)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd);tf=np.tan(np.radians(fov))
    yy,xx=np.mgrid[0:H,0:W];dx=(xx-W/2)/(W/2)*tf;dy=-(yy-H/2)/(W/2)*tf
    ray=fwd+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gm=ray[...,2]<0
    gp=cam+ray*tg[...,None];img=np.zeros((H,W,3),np.float32);img[:]=[0.70,0.74,0.80]
    g=gp[gm];rip=np.sin(g[:,0]/0.35+np.sin(g[:,1]/3)*2)*0.025+np.sin(g[:,0]/1.3+g[:,1]/2.1)*0.02
    img[gm]=GS*(1+rip[:,None])
    def proj(p):
        v=p-cam;z=v@fwd;return np.stack([W/2+(v@rt)/z/tf*W/2,H/2-(v@up)/z/tf*W/2],-1),z
    if ship is not None:
        q,zs=proj(np.array(ship));im0=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8));ImageDraw.Draw(im0).polygon([tuple(v) for v in q],fill=(45,45,50));img=np.asarray(im0).astype(np.float32)/255
    vis=(Q[:,0]>0.002)&(cs[:,0,2]>-500)
    idx=np.where(vis)[0];cen=cs[idx].mean(1);_,z=proj(cen);idx=idx[np.argsort(-z)];n=0
    for i in idx:
        p,zz=proj(cs[i])
        if zz.min()<2:continue
        x0=int(p[:,0].min());x1=int(p[:,0].max())+2;y0=int(p[:,1].min());y1=int(p[:,1].max())+2
        if x1<0 or y1<0 or x0>=W or y0>=H or (x1-x0)*(y1-y0)>60000:continue
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,W);y1=min(y1,H)
        gy,gx=np.mgrid[y0:y1,x0:x1]+0.5
        a=p[1]-p[0];b=p[2]-p[0];det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-9:continue
        rx=gx-p[0,0];ry=gy-p[0,1];w1=(rx*b[1]-ry*b[0])/det;w2=(a[0]*ry-a[1]*rx)/det
        m=(w1>=0)&(w2>=0)&(w1+w2<=1)
        Ux=w2;Uy=w1+0.5*w2;md=np.floor(Q[i,3]);u,v=remap(Ux,Uy,md)
        al=np.where(m,opa(u,v,Q[i],pk),0).astype(np.float32)
        img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-al[...,None])+(GS*Q[i,2]).astype(np.float32)*al[...,None];n+=1
    im=Image.fromarray((np.clip(img,0,1)**(1/1.15)*255).astype(np.uint8));d=ImageDraw.Draw(im)
    d.text((6,6),tag+f"  ({n} triangles drawn)",fill=(255,255,0));return im
