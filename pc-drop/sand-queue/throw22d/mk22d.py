src=open('/tmp/p23/plume_hlsl23.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float sc=saturate((Sx-SMINV)/SRNV);","float sc=saturate((Sx-SMINV)/SRNV)*saturate((length(V0)-PV0V)/PV1V);")
R("upk*V*(0.45+0.65*pow(c6,0.6))","upk*V*(0.30+0.85*pow(c6,0.8))")
R("float tt=t-sh;float dx=max(max(-tt,tt-Q.y),0.0);","float tt=t-sh;float dx=max(max(-tt,tt-Q.y*(0.55+0.45*frac(sin(sdw*53.1+fi*11.3)*31415.9))),0.0);")
src+="\nPK.update(SBN=4,SBW=0.35,SBL=7.0)\nKV.update(PV0V=6000.0,PV1V=6000.0,OW0V=0.12,OW1V=0.25)\n"
open('/tmp/p22d/plume_hlsl22d.py','w').write(src);print('ok')
