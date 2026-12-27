src=open('/tmp/t21e/grains_hlsl21e.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*saturate((abs(QW)-TW0V)/TWRV));","float tqf=saturate((abs(QW)-TW0V)/TWRV);float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*tqf);")
R("if(c3>saturate(I*RKV)||","if(c3>saturate(I*RKV)*lerp(RKSV,1.0,tqf)||")
R("float fwa=lerp(FWLV,FWHV,kf);","float fwa=lerp(FWLV,FWHV,kf)*lerp(FWSV,1.0,tqf);")
R("float3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*V*","float3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*lerp(UPSV,1.0,tqf)*V*")
R("float Dc=lerp(DCLV,DCHV,c7);","float Dc=lerp(DCLV,DCHV,c7)*lerp(DCSV,1.0,tqf);")
src+="\nKV.update(NGV=36000.0,TK0V=0.35,RKSV=0.71,FWSV=0.69,UPSV=0.67,DCSV=0.62)\n"
open('/tmp/t21f/grains_hlsl21f.py','w').write(src);print('ok')
