import numpy as np,math
from PIL import Image,ImageDraw
el=math.radians(28);sky=0.35;sun=1.0
def L(az_deg):a=math.radians(az_deg);return np.array([math.cos(el)*math.cos(a),math.cos(el)*math.sin(a),math.sin(el)])
cam=np.array([math.cos(math.radians(35)),0,math.sin(math.radians(35))])
u=np.random.default_rng(1).normal(size=(200000,3));u/=np.linalg.norm(u,axis=1)[:,None]
vis=u@cam>0;nv=u[vis];w=nv@cam
def sphere(l):return float(((np.maximum(nv@l,0)*sun+sky*(0.5+0.5*nv[:,2]))*w).sum()/w.sum())
def flat(l):return max(l[2],0)*sun+sky
gro=np.array([0.60,0.44,0.27]);rows=[]
def srgb(c):c=np.clip(c,0,1);return (np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)*255).astype(int)
lines=[]
for name,az in (("sun behind camera (front-lit grains)",0),("sun from the side",90),("sun facing camera (back-lit grains)",180)):
    l=L(az);gs=flat(l);old=sphere(l)*np.array([0.64,0.48,0.30])/gro*1.0;
    r=[("sand ground, sun",gro*gs),("Test18 grain (sphere), sun",np.array([0.64,0.48,0.30])*sphere(l)*0.7),("plume13 grain (flat normal), sun",gro*gs),("sand ground, shade",gro*sky),("Test18 grain, shade",np.array([0.64,0.48,0.30])*sky*0.6),("plume13 grain, shade",gro*sky)]
    rows.append((name,r));lines.append(name+": "+", ".join(f"{a} {srgb(c*0.9).tolist()}" for a,c in r))
im=Image.new('RGB',(6*150,len(rows)*130),(255,255,255));d=ImageDraw.Draw(im)
for i,(nm,r) in enumerate(rows):
    d.text((5,i*130+3),nm,fill=(0,0,0))
    for j,(a,c) in enumerate(r):
        x=j*150;y=i*130+20;d.rectangle([x+5,y,x+145,y+80],fill=tuple(srgb(c*0.9)));d.text((x+5,y+84),a.replace(", ","\n"),fill=(0,0,0))
im.save('/tmp/rp/grain_light_check.png');open('/tmp/rp/grain_light_check.txt','w').write("\n".join(lines)+"\nTest18 sphere grains include 0.7 for grain-on-grain shadowing in a dense streak; plume13 small grains cast no shadow.\n")
print("\n".join(lines))
