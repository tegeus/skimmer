src=open('/tmp/p22e/plume_hlsl22e.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik;","float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik*(1.0+FWKV*fs);")
src+="\nKV.update(FWKV=1.2,THV=25000.0,KPMV=0.35,TS0V=0.35,ZFKV=0.30,ABV=0.45)\n"
open('/tmp/p22f/plume_hlsl22f.py','w').write(src);print('ok')
src=open('/tmp/p22f/plume_hlsl22f.py').read()
a="*(DSK0V+DSK1V*sc);"
assert src.count(a)>0
src=src.replace(a,"*(DSK0V+DSK1V*sc)*pow(clamp(V/SPRV,0.5,1.6),SPEV);")+"\nKV.update(SPRV=25000.0,SPEV=1.2)\n"
open('/tmp/p22f/plume_hlsl22f.py','w').write(src);print('speed ok')
