import sys,re
src=open('/tmp/t21b/grains_hlsl21b.py').read()
def R(a,b,n=None):
    global src
    c=src.count(a);assert c>0,a
    if n:assert c==n,(a,c)
    src=src.replace(a,b)
R("min(nS+floor(3.0*kB+0.5),8.0)","min(nS+floor(kB+0.5),4.0)")
R("float nS=floor(3.0+3.0*saturate((I-0.2)/0.6)+0.5);","float nS=floor(2.0+2.0*saturate((I-0.2)/0.6)+0.5);")
R("0.28*clamp(ps,-1.5,1.5)","0.40*clamp(ps,-1.5,1.5)")
R("float tt=t-sh;float dx=max(max(-tt,tt-Q.y),0.0);","float tt=t-sh;float dx=max(max(-tt,tt-Q.y*(0.55+0.45*frac(sin(sdw*53.1+fi*11.3)*31415.9))),0.0);")
src+="\nPK.update(SBN=4,SBW=0.35,SBL=7.0)\nKV.update(NGV=80000.0,PXAV=0.0009,UPLV=0.62,UPHV=0.58,TK0V=0.55,TW0V=0.10,RKV=3.5,TS0V=0.28,ZFKV=0.35)\n"
open('/tmp/t21d/grains_hlsl21d.py','w').write(src);print('ok')
