src=open('/tmp/p22d/plume_hlsl22d.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float Dc=exp(lerp(log(DCLV),log(DCHV),c7));","float Dc=exp(lerp(log(DCLV),log(DCHV),c7))*(DSK0V+DSK1V*sc);")
src+="\nPK.update(SBN=4,SBW=0.6,SBL=7.0)\nKV.update(ALV=0.95,DSK0V=0.6,DSK1V=0.8)\n"
open('/tmp/p22e/plume_hlsl22e.py','w').write(src);print('ok')
