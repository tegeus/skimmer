import os, re, json, unreal
STEP=globals().get("STEP","apply")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();CT=unreal.CustomMaterialOutputType
PD=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude")
OUT=os.path.join(PD,"diag_sandplume22g.txt");HERE=os.path.join(PD,"throw22g");BK=os.path.join(HERE,"grains21_code_backup.json");L=[]
def log(m):unreal.log("[CobraVanguard] SANDPLUME22G "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
def walk(m):
    seen={};st=[]
    for pn in dir(unreal.MaterialProperty):
        if not pn.startswith("MP_"):continue
        try:e=MEL.get_material_property_input_node(m,getattr(unreal.MaterialProperty,pn))
        except Exception:e=None
        if e:st.append(e)
    while st:
        e=st.pop();k=e.get_path_name()
        if k in seen:continue
        seen[k]=e
        try:
            for x in MEL.get_inputs_for_material_expression(m,e):
                if x:st.append(x)
        except Exception:pass
    return list(seen.values())
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
def comps():
    out=[];root=None
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is None:continue
        if isinstance(o,unreal.SceneComponent) and root is None and not isinstance(o,unreal.SceneCaptureComponent2D):root=h
        out.append((h,o))
    return out,root
def setvis(prefix,on):
    cs,_=comps();n=0
    for h,o in cs:
        if o.get_name().startswith(prefix):o.modify();ts(o,"visible",on);ts(o,"hidden_in_game",not on);n+=1
    log(f"{prefix} visible={on} ({n})")
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
names=set(str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters"))
F=['X0', 'Y0', 'DX', 'DY', 'VX', 'VY', 'W', 'T0', 'T1', 'S', 'Z', 'K']
NEED=["ShipVX","ShipVY","ThrT","PlCur","PlC_T0","PlC_T1","PlC_S","PlC_K"]+[f"Pl{s}_{f}" for s in range(16) for f in F]
if STEP!="check" and "PlST" not in names:
    arr=list(mpc.get_editor_property("scalar_parameters"));p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name","PlST");p.set_editor_property("default_value",0.0);arr.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",arr);log(f"MPC PlST added, saved {EAL.save_loaded_asset(mpc,False)}");names.add("PlST")
miss=[n for n in NEED if n not in names];log(f"mpc: {len(NEED)-len(miss)}/{len(NEED)} plume names present, missing {miss[:8]}")
GM=R+"/Materials/M_CV_SandGrains";gm=EAL.load_asset(GM) if EAL.does_asset_exist(GM) else None
def gnodes():
    d={}
    if gm is None:return d
    for e in walk(gm):
        if isinstance(e,unreal.MaterialExpressionCustom):d[str(e.get_editor_property("description"))]=e
    return d
log(f"throw21 material {'found' if gm else 'MISSING'}, custom nodes {sorted(gnodes())}")
if STEP=="check" or miss:
    if miss:log("stopping: plpool (2026-12-27_1200_plpool.md) must be installed first")
    wd();raise SystemExit
KBR=float(globals().get("KBR",1.0));KBU=float(globals().get("KBU",0.8));KBF=float(globals().get("KBF",1.0))
KB="float kb=saturate(QS)*(1.0-step(0.5,QK))*saturate(1.0-(TT-QT1)/%.4f);"%KBF
def patch(c):
    if "float kb=" in c:return c,"already boosted"
    a="float on=okq*step(c3,saturate(I*"
    if c.count(a)!=1:return c,"rate line not found"
    c=c.replace(a,KB+"float on=okq*step(c3,saturate((1.0+%.4f*kb)*I*"%KBR)
    c2,n=re.subn(r"float upk=lerp\(([^;]*)\);",lambda m:"float upk=lerp(%s)*(1.0+%.4f*kb);"%(m.group(1),KBU),c)
    return (c2,"ok") if n==1 else (c,"upk line not found")
def boost(on):
    nd=gnodes();g=nd.get("GrainFlight")
    if g is None:log("boost check: throw21 node GrainFlight missing");return
    has="float kb=" in str(g.get_editor_property("code"))
    if on:log("wing boost present (built into throw21b)" if has else "wing boost MISSING: run cv_sandgrains21b.py STEP mat (after plpool)")
    else:log("wing boost lives in throw21b: to remove it run cv_sandgrains21b.py with BOOST=False, STEP mat" if has else "no wing boost in throw21")
if STEP=="boost":boost(True);wd();raise SystemExit
if STEP=="unboost":boost(False);wd();raise SystemExit
if STEP in ("hide","show"):setvis("SandPlume",STEP=="show");save_bp();wd();raise SystemExit
if STEP=="back":setvis("SandPlume",False);save_bp();boost(False);log("back to throw21");wd();raise SystemExit
WPO='float gi=floor(E.y*64000.0+0.01);int sl=min(int(gi/QPSV),15);\n[branch]if(gi>16.0*QPSV-0.5)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat X0=0.0;float Y0=0.0;float DXs=0.0;float DYs=0.0;float VXs=0.0;float VYs=0.0;float W=0.0;float T0=0.0;float T1=0.0;float Sx=0.0;float Z=0.0;float KK=1.0;\n[branch]switch(sl){\ncase 0:X0=P0X0;Y0=P0Y0;DXs=P0DX;DYs=P0DY;VXs=P0VX;VYs=P0VY;W=P0W;T0=P0T0;T1=P0T1;Sx=P0S;Z=P0Z;KK=P0K;break;\ncase 1:X0=P1X0;Y0=P1Y0;DXs=P1DX;DYs=P1DY;VXs=P1VX;VYs=P1VY;W=P1W;T0=P1T0;T1=P1T1;Sx=P1S;Z=P1Z;KK=P1K;break;\ncase 2:X0=P2X0;Y0=P2Y0;DXs=P2DX;DYs=P2DY;VXs=P2VX;VYs=P2VY;W=P2W;T0=P2T0;T1=P2T1;Sx=P2S;Z=P2Z;KK=P2K;break;\ncase 3:X0=P3X0;Y0=P3Y0;DXs=P3DX;DYs=P3DY;VXs=P3VX;VYs=P3VY;W=P3W;T0=P3T0;T1=P3T1;Sx=P3S;Z=P3Z;KK=P3K;break;\ncase 4:X0=P4X0;Y0=P4Y0;DXs=P4DX;DYs=P4DY;VXs=P4VX;VYs=P4VY;W=P4W;T0=P4T0;T1=P4T1;Sx=P4S;Z=P4Z;KK=P4K;break;\ncase 5:X0=P5X0;Y0=P5Y0;DXs=P5DX;DYs=P5DY;VXs=P5VX;VYs=P5VY;W=P5W;T0=P5T0;T1=P5T1;Sx=P5S;Z=P5Z;KK=P5K;break;\ncase 6:X0=P6X0;Y0=P6Y0;DXs=P6DX;DYs=P6DY;VXs=P6VX;VYs=P6VY;W=P6W;T0=P6T0;T1=P6T1;Sx=P6S;Z=P6Z;KK=P6K;break;\ncase 7:X0=P7X0;Y0=P7Y0;DXs=P7DX;DYs=P7DY;VXs=P7VX;VYs=P7VY;W=P7W;T0=P7T0;T1=P7T1;Sx=P7S;Z=P7Z;KK=P7K;break;\ncase 8:X0=P8X0;Y0=P8Y0;DXs=P8DX;DYs=P8DY;VXs=P8VX;VYs=P8VY;W=P8W;T0=P8T0;T1=P8T1;Sx=P8S;Z=P8Z;KK=P8K;break;\ncase 9:X0=P9X0;Y0=P9Y0;DXs=P9DX;DYs=P9DY;VXs=P9VX;VYs=P9VY;W=P9W;T0=P9T0;T1=P9T1;Sx=P9S;Z=P9Z;KK=P9K;break;\ncase 10:X0=P10X0;Y0=P10Y0;DXs=P10DX;DYs=P10DY;VXs=P10VX;VYs=P10VY;W=P10W;T0=P10T0;T1=P10T1;Sx=P10S;Z=P10Z;KK=P10K;break;\ncase 11:X0=P11X0;Y0=P11Y0;DXs=P11DX;DYs=P11DY;VXs=P11VX;VYs=P11VY;W=P11W;T0=P11T0;T1=P11T1;Sx=P11S;Z=P11Z;KK=P11K;break;\ncase 12:X0=P12X0;Y0=P12Y0;DXs=P12DX;DYs=P12DY;VXs=P12VX;VYs=P12VY;W=P12W;T0=P12T0;T1=P12T1;Sx=P12S;Z=P12Z;KK=P12K;break;\ncase 13:X0=P13X0;Y0=P13Y0;DXs=P13DX;DYs=P13DY;VXs=P13VX;VYs=P13VY;W=P13W;T0=P13T0;T1=P13T1;Sx=P13S;Z=P13Z;KK=P13K;break;\ncase 14:X0=P14X0;Y0=P14Y0;DXs=P14DX;DYs=P14DY;VXs=P14VX;VYs=P14VY;W=P14W;T0=P14T0;T1=P14T1;Sx=P14S;Z=P14Z;KK=P14K;break;\ncase 15:X0=P15X0;Y0=P15Y0;DXs=P15DX;DYs=P15DY;VXs=P15VX;VYs=P15VY;W=P15W;T0=P15T0;T1=P15T1;Sx=P15S;Z=P15Z;KK=P15K;break;\ndefault:break;}\nfloat2 DD=float2(DXs,DYs);float2 V0=float2(VXs,VYs);float sc=saturate((Sx-SMINV)/SRNV)*saturate((length(V0)-PV0V)/PV1V);float okq=1.0;\nfloat rr=fmod(PCUR-float(sl)+16.0,16.0);float pf=(T1<=0.0||KK>0.5)?0.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));\n[branch]if(pf<0.001||sc<0.02)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat ci=floor(gi/GPV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);float c2=frac(sin(ci*12.9898+156.466)*43758.5453);float c3=frac(sin(ci*12.9898+234.699)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat tau_=c1*DMXV;float tl=T0+tau_;float ac=TT-tl;\n[branch]if(ac<0.0||ac>LIFEV||tl>T1||c3>0.25+0.75*sc)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat dc0=max(length(float3(X0,Y0,Z)-CP),1.0);float kp=clamp(THV*THV/(dc0*dc0),KPMV,1.0);float li=gi-float(sl)*QPSV;\n[branch]if(li>=kp*QPSV)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat ik=rsqrt(kp);float on=1.0;\nfloat V=max(length(V0),1.0);float aa=W*tau_;float sa=sin(aa);float ca=cos(aa);\nfloat2 pa=abs(W)<1e-4?V0*tau_:(V0*sa+float2(-V0.y,V0.x)*(1.0-ca))/W;\nfloat2 cpt=float2(X0,Y0)+pa+float2(DD.x*ca-DD.y*sa,DD.x*sa+DD.y*ca)-DD;\nfloat2 f0=V0/V;float2 f=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 ow=float2(-f.y,f.x)*(W>=0.0?1.0:-1.0);\nfloat3 L0=float3(cpt-ow*CLNV*c2+f*(c9-0.5)*300.0,Z+20.0);\nfloat upk=UPKV*(0.55+0.45*sc);\nfloat3 v0=float3(f*V*(FW0V+FW1V*c4)+ow*V*(OW0V+OW1V*c5)*(0.5+c2),upk*V*(0.30+0.85*pow(c6,0.8)));\nfloat Dc=exp(lerp(log(DCLV),log(DCHV),c7))*(DSK0V+DSK1V*sc)*pow(clamp(V/SPRV,0.5,1.6),SPEV);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat kc=step(u3,BDV);float vl=(1.0-kc)*step(u3,BDV+VLV);\nfloat ts=kc>0.5?0.0:-TAUV*log(1.0-u1*(1.0-exp(-LIFEV/TAUV)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/2.0);float jr=(60.0+140.0*pow(mm,0.3333))*(kc>0.5?(1.0+0.6*min(ac,3.0)):1.0);\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat Dg=kc>0.5?Dc*(0.85+0.15*h4):Dc*exp(lerp(log(GDLV),0.0,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*300.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float tgc=max(tg,0.0);float xg=wg*tgc;float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*tgc/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*tgc/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat tld=(Z-pg.z)/max(-vg.z,100.0);float lnd=step(pg.z,Z);float pat=lnd*saturate(1.0-tld/PATV);\nif(lnd>0.5){pg.z=Z+10.0;vg=float3(vg.xy*0.3,0.0)+float3(ow*200.0,0.0);}\nfloat vis=on*step(0.0,tg)*(lnd>0.5?step(tld,PATV):1.0);\nfloat fin=saturate(tg/0.06)*saturate((LIFEV-ac)/1.5);\nfloat3 SN=SUNV;\nfloat zf=saturate((pg.z-Z)/6000.0);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat ps=dot(SN,fw)*(c4-0.5)*2.0+dot(SN,ow3)*(c5-0.5)*2.0+SN.z*(c6-0.5)*2.0;\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(150.0+0.8*length(off))*(1.0-0.7*saturate((length(pg-CP)-FS0V)/FS1V));\nfloat hp=frac(ci*0.6180339);\nfloat3 pcol=float3(L0.xy,Z+HCV*(0.4+0.6*sc)*saturate(ac/2.5));float sv=dot(normalize(pg-pcol+float3(0,0,1)),SN);float core=1.0-saturate(length(pg-pcn)/(jr*3.0+300.0));\nfloat Ts=clamp((TS0V+ZFKV*zf+0.15*ps+0.15*tanh(sdv*1.5)+SVKV*sv-COKV*core*(1.0-max(sv,0.0))*(1.0-0.6*kc)-0.12*vl+0.06*kc)*(0.85+0.25*hp),0.03,1.0);\nfloat Fc=(0.22+0.95*Ts)*1.12/0.913;\nfloat3 rv=vg-CRKV*float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dcm=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dcm;\nfloat fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik*(1.0+FWKV*fs);\nfloat hz=max(pg.z-Z,0.0);\nif(kc>0.5){Rw=(BRV+BGV*min(ac,4.0))*(0.7+0.6*h4);seg=float3(0,0,0);}\nfloat bfd=kc>0.5?saturate((5.0-ac)/2.0)*saturate((hz-800.0)/1500.0)*saturate(ac/0.4):1.0;\nif(vl>0.5){seg=float3(0,0,-1.0)*hz*VLKV*saturate(ac/1.2);Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0))*ik;}\nfloat3 sp=seg-dv*dot(seg,dv);float spl=length(sp);float Lp=kc>0.5?0.0:(vl>0.5?spl:min(spl,Rw*LCPV));float3 ax=spl>0.01?sp/spl:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));\nfloat al=(kc>0.5?ABV:(vl>0.5?AVLV*(vg.z<0.0?1.0:0.5):ALV))*(kc+vl>0.5?1.0:min(1.0,Rw/max(Lp,Rw)*1.6+0.3))*fin*(lnd>0.5?(vl+kc>0.5?0.0:0.8*pat):1.0)*saturate((dcm-NF0V)/NF1V)*pf*bfd*(kc>0.5?min(ik,2.0):1.0);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl2=saturate(tr);float pd=length(pg-CP-spp*tl2);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl2,350.0+450.0*tl2,pd),smoothstep(0.05,0.25,tl2)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nfloat nS=kc>0.5?20.0:(vl>0.5?30.0:4.0);\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));\n\nif(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat2 q=kc>0.5?float2(U.x*1.5,(U.y-0.5)*1.7321+0.5):float2(U.x,(U.y-0.5)*1.5000+0.5);float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;\nif(kc>0.5){float3 bx=normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 by=normalize(cross(bx,dv));X=pg+(bx*(q.x-0.5)+by*(q.y-0.5))*Rw*2.0;}\nif(vl>0.5){X=pg+ax*(q.x*Lp)+ay*(q.y-0.5)*Rw*2.0;}\nreturn X-W0;\n'
INFO='float gi=floor(E.y*64000.0+0.01);int sl=min(int(gi/QPSV),15);\n[branch]if(gi>16.0*QPSV-0.5)return float4(0,0,0,0);\nfloat X0=0.0;float Y0=0.0;float DXs=0.0;float DYs=0.0;float VXs=0.0;float VYs=0.0;float W=0.0;float T0=0.0;float T1=0.0;float Sx=0.0;float Z=0.0;float KK=1.0;\n[branch]switch(sl){\ncase 0:X0=P0X0;Y0=P0Y0;DXs=P0DX;DYs=P0DY;VXs=P0VX;VYs=P0VY;W=P0W;T0=P0T0;T1=P0T1;Sx=P0S;Z=P0Z;KK=P0K;break;\ncase 1:X0=P1X0;Y0=P1Y0;DXs=P1DX;DYs=P1DY;VXs=P1VX;VYs=P1VY;W=P1W;T0=P1T0;T1=P1T1;Sx=P1S;Z=P1Z;KK=P1K;break;\ncase 2:X0=P2X0;Y0=P2Y0;DXs=P2DX;DYs=P2DY;VXs=P2VX;VYs=P2VY;W=P2W;T0=P2T0;T1=P2T1;Sx=P2S;Z=P2Z;KK=P2K;break;\ncase 3:X0=P3X0;Y0=P3Y0;DXs=P3DX;DYs=P3DY;VXs=P3VX;VYs=P3VY;W=P3W;T0=P3T0;T1=P3T1;Sx=P3S;Z=P3Z;KK=P3K;break;\ncase 4:X0=P4X0;Y0=P4Y0;DXs=P4DX;DYs=P4DY;VXs=P4VX;VYs=P4VY;W=P4W;T0=P4T0;T1=P4T1;Sx=P4S;Z=P4Z;KK=P4K;break;\ncase 5:X0=P5X0;Y0=P5Y0;DXs=P5DX;DYs=P5DY;VXs=P5VX;VYs=P5VY;W=P5W;T0=P5T0;T1=P5T1;Sx=P5S;Z=P5Z;KK=P5K;break;\ncase 6:X0=P6X0;Y0=P6Y0;DXs=P6DX;DYs=P6DY;VXs=P6VX;VYs=P6VY;W=P6W;T0=P6T0;T1=P6T1;Sx=P6S;Z=P6Z;KK=P6K;break;\ncase 7:X0=P7X0;Y0=P7Y0;DXs=P7DX;DYs=P7DY;VXs=P7VX;VYs=P7VY;W=P7W;T0=P7T0;T1=P7T1;Sx=P7S;Z=P7Z;KK=P7K;break;\ncase 8:X0=P8X0;Y0=P8Y0;DXs=P8DX;DYs=P8DY;VXs=P8VX;VYs=P8VY;W=P8W;T0=P8T0;T1=P8T1;Sx=P8S;Z=P8Z;KK=P8K;break;\ncase 9:X0=P9X0;Y0=P9Y0;DXs=P9DX;DYs=P9DY;VXs=P9VX;VYs=P9VY;W=P9W;T0=P9T0;T1=P9T1;Sx=P9S;Z=P9Z;KK=P9K;break;\ncase 10:X0=P10X0;Y0=P10Y0;DXs=P10DX;DYs=P10DY;VXs=P10VX;VYs=P10VY;W=P10W;T0=P10T0;T1=P10T1;Sx=P10S;Z=P10Z;KK=P10K;break;\ncase 11:X0=P11X0;Y0=P11Y0;DXs=P11DX;DYs=P11DY;VXs=P11VX;VYs=P11VY;W=P11W;T0=P11T0;T1=P11T1;Sx=P11S;Z=P11Z;KK=P11K;break;\ncase 12:X0=P12X0;Y0=P12Y0;DXs=P12DX;DYs=P12DY;VXs=P12VX;VYs=P12VY;W=P12W;T0=P12T0;T1=P12T1;Sx=P12S;Z=P12Z;KK=P12K;break;\ncase 13:X0=P13X0;Y0=P13Y0;DXs=P13DX;DYs=P13DY;VXs=P13VX;VYs=P13VY;W=P13W;T0=P13T0;T1=P13T1;Sx=P13S;Z=P13Z;KK=P13K;break;\ncase 14:X0=P14X0;Y0=P14Y0;DXs=P14DX;DYs=P14DY;VXs=P14VX;VYs=P14VY;W=P14W;T0=P14T0;T1=P14T1;Sx=P14S;Z=P14Z;KK=P14K;break;\ncase 15:X0=P15X0;Y0=P15Y0;DXs=P15DX;DYs=P15DY;VXs=P15VX;VYs=P15VY;W=P15W;T0=P15T0;T1=P15T1;Sx=P15S;Z=P15Z;KK=P15K;break;\ndefault:break;}\nfloat2 DD=float2(DXs,DYs);float2 V0=float2(VXs,VYs);float sc=saturate((Sx-SMINV)/SRNV)*saturate((length(V0)-PV0V)/PV1V);float okq=1.0;\nfloat rr=fmod(PCUR-float(sl)+16.0,16.0);float pf=(T1<=0.0||KK>0.5)?0.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));\n[branch]if(pf<0.001||sc<0.02)return float4(0,0,0,0);\nfloat ci=floor(gi/GPV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);float c2=frac(sin(ci*12.9898+156.466)*43758.5453);float c3=frac(sin(ci*12.9898+234.699)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat tau_=c1*DMXV;float tl=T0+tau_;float ac=TT-tl;\n[branch]if(ac<0.0||ac>LIFEV||tl>T1||c3>0.25+0.75*sc)return float4(0,0,0,0);\nfloat dc0=max(length(float3(X0,Y0,Z)-CP),1.0);float kp=clamp(THV*THV/(dc0*dc0),KPMV,1.0);float li=gi-float(sl)*QPSV;\n[branch]if(li>=kp*QPSV)return float4(0,0,0,0);\nfloat ik=rsqrt(kp);float on=1.0;\nfloat V=max(length(V0),1.0);float aa=W*tau_;float sa=sin(aa);float ca=cos(aa);\nfloat2 pa=abs(W)<1e-4?V0*tau_:(V0*sa+float2(-V0.y,V0.x)*(1.0-ca))/W;\nfloat2 cpt=float2(X0,Y0)+pa+float2(DD.x*ca-DD.y*sa,DD.x*sa+DD.y*ca)-DD;\nfloat2 f0=V0/V;float2 f=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 ow=float2(-f.y,f.x)*(W>=0.0?1.0:-1.0);\nfloat3 L0=float3(cpt-ow*CLNV*c2+f*(c9-0.5)*300.0,Z+20.0);\nfloat upk=UPKV*(0.55+0.45*sc);\nfloat3 v0=float3(f*V*(FW0V+FW1V*c4)+ow*V*(OW0V+OW1V*c5)*(0.5+c2),upk*V*(0.30+0.85*pow(c6,0.8)));\nfloat Dc=exp(lerp(log(DCLV),log(DCHV),c7))*(DSK0V+DSK1V*sc)*pow(clamp(V/SPRV,0.5,1.6),SPEV);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat kc=step(u3,BDV);float vl=(1.0-kc)*step(u3,BDV+VLV);\nfloat ts=kc>0.5?0.0:-TAUV*log(1.0-u1*(1.0-exp(-LIFEV/TAUV)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/2.0);float jr=(60.0+140.0*pow(mm,0.3333))*(kc>0.5?(1.0+0.6*min(ac,3.0)):1.0);\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat Dg=kc>0.5?Dc*(0.85+0.15*h4):Dc*exp(lerp(log(GDLV),0.0,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*300.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float tgc=max(tg,0.0);float xg=wg*tgc;float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*tgc/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*tgc/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat tld=(Z-pg.z)/max(-vg.z,100.0);float lnd=step(pg.z,Z);float pat=lnd*saturate(1.0-tld/PATV);\nif(lnd>0.5){pg.z=Z+10.0;vg=float3(vg.xy*0.3,0.0)+float3(ow*200.0,0.0);}\nfloat vis=on*step(0.0,tg)*(lnd>0.5?step(tld,PATV):1.0);\nfloat fin=saturate(tg/0.06)*saturate((LIFEV-ac)/1.5);\nfloat3 SN=SUNV;\nfloat zf=saturate((pg.z-Z)/6000.0);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat ps=dot(SN,fw)*(c4-0.5)*2.0+dot(SN,ow3)*(c5-0.5)*2.0+SN.z*(c6-0.5)*2.0;\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(150.0+0.8*length(off))*(1.0-0.7*saturate((length(pg-CP)-FS0V)/FS1V));\nfloat hp=frac(ci*0.6180339);\nfloat3 pcol=float3(L0.xy,Z+HCV*(0.4+0.6*sc)*saturate(ac/2.5));float sv=dot(normalize(pg-pcol+float3(0,0,1)),SN);float core=1.0-saturate(length(pg-pcn)/(jr*3.0+300.0));\nfloat Ts=clamp((TS0V+ZFKV*zf+0.15*ps+0.15*tanh(sdv*1.5)+SVKV*sv-COKV*core*(1.0-max(sv,0.0))*(1.0-0.6*kc)-0.12*vl+0.06*kc)*(0.85+0.25*hp),0.03,1.0);\nfloat Fc=(0.22+0.95*Ts)*1.12/0.913;\nfloat3 rv=vg-CRKV*float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dcm=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dcm;\nfloat fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik*(1.0+FWKV*fs);\nfloat hz=max(pg.z-Z,0.0);\nif(kc>0.5){Rw=(BRV+BGV*min(ac,4.0))*(0.7+0.6*h4);seg=float3(0,0,0);}\nfloat bfd=kc>0.5?saturate((5.0-ac)/2.0)*saturate((hz-800.0)/1500.0)*saturate(ac/0.4):1.0;\nif(vl>0.5){seg=float3(0,0,-1.0)*hz*VLKV*saturate(ac/1.2);Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0))*ik;}\nfloat3 sp=seg-dv*dot(seg,dv);float spl=length(sp);float Lp=kc>0.5?0.0:(vl>0.5?spl:min(spl,Rw*LCPV));float3 ax=spl>0.01?sp/spl:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));\nfloat al=(kc>0.5?ABV:(vl>0.5?AVLV*(vg.z<0.0?1.0:0.5):ALV))*(kc+vl>0.5?1.0:min(1.0,Rw/max(Lp,Rw)*1.6+0.3))*fin*(lnd>0.5?(vl+kc>0.5?0.0:0.8*pat):1.0)*saturate((dcm-NF0V)/NF1V)*pf*bfd*(kc>0.5?min(ik,2.0):1.0);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl2=saturate(tr);float pd=length(pg-CP-spp*tl2);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl2,350.0+450.0*tl2,pd),smoothstep(0.05,0.25,tl2)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nfloat nS=kc>0.5?20.0:(vl>0.5?30.0:4.0);\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));\nreturn float4(vis*min(al,1.0),Lp/Rw,Fc,nS+0.9*h5);\n'
FLIGHT='float gi=floor(E.y*64000.0+0.01);int sl=min(int(gi/QPSV),15);\n[branch]if(gi>16.0*QPSV-0.5){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat X0=0.0;float Y0=0.0;float DXs=0.0;float DYs=0.0;float VXs=0.0;float VYs=0.0;float W=0.0;float T0=0.0;float T1=0.0;float Sx=0.0;float Z=0.0;float KK=1.0;\n[branch]switch(sl){\ncase 0:X0=P0X0;Y0=P0Y0;DXs=P0DX;DYs=P0DY;VXs=P0VX;VYs=P0VY;W=P0W;T0=P0T0;T1=P0T1;Sx=P0S;Z=P0Z;KK=P0K;break;\ncase 1:X0=P1X0;Y0=P1Y0;DXs=P1DX;DYs=P1DY;VXs=P1VX;VYs=P1VY;W=P1W;T0=P1T0;T1=P1T1;Sx=P1S;Z=P1Z;KK=P1K;break;\ncase 2:X0=P2X0;Y0=P2Y0;DXs=P2DX;DYs=P2DY;VXs=P2VX;VYs=P2VY;W=P2W;T0=P2T0;T1=P2T1;Sx=P2S;Z=P2Z;KK=P2K;break;\ncase 3:X0=P3X0;Y0=P3Y0;DXs=P3DX;DYs=P3DY;VXs=P3VX;VYs=P3VY;W=P3W;T0=P3T0;T1=P3T1;Sx=P3S;Z=P3Z;KK=P3K;break;\ncase 4:X0=P4X0;Y0=P4Y0;DXs=P4DX;DYs=P4DY;VXs=P4VX;VYs=P4VY;W=P4W;T0=P4T0;T1=P4T1;Sx=P4S;Z=P4Z;KK=P4K;break;\ncase 5:X0=P5X0;Y0=P5Y0;DXs=P5DX;DYs=P5DY;VXs=P5VX;VYs=P5VY;W=P5W;T0=P5T0;T1=P5T1;Sx=P5S;Z=P5Z;KK=P5K;break;\ncase 6:X0=P6X0;Y0=P6Y0;DXs=P6DX;DYs=P6DY;VXs=P6VX;VYs=P6VY;W=P6W;T0=P6T0;T1=P6T1;Sx=P6S;Z=P6Z;KK=P6K;break;\ncase 7:X0=P7X0;Y0=P7Y0;DXs=P7DX;DYs=P7DY;VXs=P7VX;VYs=P7VY;W=P7W;T0=P7T0;T1=P7T1;Sx=P7S;Z=P7Z;KK=P7K;break;\ncase 8:X0=P8X0;Y0=P8Y0;DXs=P8DX;DYs=P8DY;VXs=P8VX;VYs=P8VY;W=P8W;T0=P8T0;T1=P8T1;Sx=P8S;Z=P8Z;KK=P8K;break;\ncase 9:X0=P9X0;Y0=P9Y0;DXs=P9DX;DYs=P9DY;VXs=P9VX;VYs=P9VY;W=P9W;T0=P9T0;T1=P9T1;Sx=P9S;Z=P9Z;KK=P9K;break;\ncase 10:X0=P10X0;Y0=P10Y0;DXs=P10DX;DYs=P10DY;VXs=P10VX;VYs=P10VY;W=P10W;T0=P10T0;T1=P10T1;Sx=P10S;Z=P10Z;KK=P10K;break;\ncase 11:X0=P11X0;Y0=P11Y0;DXs=P11DX;DYs=P11DY;VXs=P11VX;VYs=P11VY;W=P11W;T0=P11T0;T1=P11T1;Sx=P11S;Z=P11Z;KK=P11K;break;\ncase 12:X0=P12X0;Y0=P12Y0;DXs=P12DX;DYs=P12DY;VXs=P12VX;VYs=P12VY;W=P12W;T0=P12T0;T1=P12T1;Sx=P12S;Z=P12Z;KK=P12K;break;\ncase 13:X0=P13X0;Y0=P13Y0;DXs=P13DX;DYs=P13DY;VXs=P13VX;VYs=P13VY;W=P13W;T0=P13T0;T1=P13T1;Sx=P13S;Z=P13Z;KK=P13K;break;\ncase 14:X0=P14X0;Y0=P14Y0;DXs=P14DX;DYs=P14DY;VXs=P14VX;VYs=P14VY;W=P14W;T0=P14T0;T1=P14T1;Sx=P14S;Z=P14Z;KK=P14K;break;\ncase 15:X0=P15X0;Y0=P15Y0;DXs=P15DX;DYs=P15DY;VXs=P15VX;VYs=P15VY;W=P15W;T0=P15T0;T1=P15T1;Sx=P15S;Z=P15Z;KK=P15K;break;\ndefault:break;}\nfloat2 DD=float2(DXs,DYs);float2 V0=float2(VXs,VYs);float sc=saturate((Sx-SMINV)/SRNV)*saturate((length(V0)-PV0V)/PV1V);float okq=1.0;\nfloat rr=fmod(PCUR-float(sl)+16.0,16.0);float pf=(T1<=0.0||KK>0.5)?0.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));\n[branch]if(pf<0.001||sc<0.02){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat ci=floor(gi/GPV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);float c2=frac(sin(ci*12.9898+156.466)*43758.5453);float c3=frac(sin(ci*12.9898+234.699)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat tau_=c1*DMXV;float tl=T0+tau_;float ac=TT-tl;\n[branch]if(ac<0.0||ac>LIFEV||tl>T1||c3>0.25+0.75*sc){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat dc0=max(length(float3(X0,Y0,Z)-CP),1.0);float kp=clamp(THV*THV/(dc0*dc0),KPMV,1.0);float li=gi-float(sl)*QPSV;\n[branch]if(li>=kp*QPSV){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat ik=rsqrt(kp);float on=1.0;\nfloat V=max(length(V0),1.0);float aa=W*tau_;float sa=sin(aa);float ca=cos(aa);\nfloat2 pa=abs(W)<1e-4?V0*tau_:(V0*sa+float2(-V0.y,V0.x)*(1.0-ca))/W;\nfloat2 cpt=float2(X0,Y0)+pa+float2(DD.x*ca-DD.y*sa,DD.x*sa+DD.y*ca)-DD;\nfloat2 f0=V0/V;float2 f=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 ow=float2(-f.y,f.x)*(W>=0.0?1.0:-1.0);\nfloat3 L0=float3(cpt-ow*CLNV*c2+f*(c9-0.5)*300.0,Z+20.0);\nfloat upk=UPKV*(0.55+0.45*sc);\nfloat3 v0=float3(f*V*(FW0V+FW1V*c4)+ow*V*(OW0V+OW1V*c5)*(0.5+c2),upk*V*(0.30+0.85*pow(c6,0.8)));\nfloat Dc=exp(lerp(log(DCLV),log(DCHV),c7))*(DSK0V+DSK1V*sc)*pow(clamp(V/SPRV,0.5,1.6),SPEV);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat kc=step(u3,BDV);float vl=(1.0-kc)*step(u3,BDV+VLV);\nfloat ts=kc>0.5?0.0:-TAUV*log(1.0-u1*(1.0-exp(-LIFEV/TAUV)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/2.0);float jr=(60.0+140.0*pow(mm,0.3333))*(kc>0.5?(1.0+0.6*min(ac,3.0)):1.0);\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat Dg=kc>0.5?Dc*(0.85+0.15*h4):Dc*exp(lerp(log(GDLV),0.0,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*300.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float tgc=max(tg,0.0);float xg=wg*tgc;float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*tgc/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*tgc/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat tld=(Z-pg.z)/max(-vg.z,100.0);float lnd=step(pg.z,Z);float pat=lnd*saturate(1.0-tld/PATV);\nif(lnd>0.5){pg.z=Z+10.0;vg=float3(vg.xy*0.3,0.0)+float3(ow*200.0,0.0);}\nfloat vis=on*step(0.0,tg)*(lnd>0.5?step(tld,PATV):1.0);\nfloat fin=saturate(tg/0.06)*saturate((LIFEV-ac)/1.5);\nfloat3 SN=SUNV;\nfloat zf=saturate((pg.z-Z)/6000.0);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat ps=dot(SN,fw)*(c4-0.5)*2.0+dot(SN,ow3)*(c5-0.5)*2.0+SN.z*(c6-0.5)*2.0;\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(150.0+0.8*length(off))*(1.0-0.7*saturate((length(pg-CP)-FS0V)/FS1V));\nfloat hp=frac(ci*0.6180339);\nfloat3 pcol=float3(L0.xy,Z+HCV*(0.4+0.6*sc)*saturate(ac/2.5));float sv=dot(normalize(pg-pcol+float3(0,0,1)),SN);float core=1.0-saturate(length(pg-pcn)/(jr*3.0+300.0));\nfloat Ts=clamp((TS0V+ZFKV*zf+0.15*ps+0.15*tanh(sdv*1.5)+SVKV*sv-COKV*core*(1.0-max(sv,0.0))*(1.0-0.6*kc)-0.12*vl+0.06*kc)*(0.85+0.25*hp),0.03,1.0);\nfloat Fc=(0.22+0.95*Ts)*1.12/0.913;\nfloat3 rv=vg-CRKV*float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dcm=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dcm;\nfloat fs=saturate((dcm-FS0V)/FS1V);float Rw=max(RGV,dcm*PXAV)*(lnd>0.5?1.8:1.0)*ik*(1.0+FWKV*fs);\nfloat hz=max(pg.z-Z,0.0);\nif(kc>0.5){Rw=(BRV+BGV*min(ac,4.0))*(0.7+0.6*h4);seg=float3(0,0,0);}\nfloat bfd=kc>0.5?saturate((5.0-ac)/2.0)*saturate((hz-800.0)/1500.0)*saturate(ac/0.4):1.0;\nif(vl>0.5){seg=float3(0,0,-1.0)*hz*VLKV*saturate(ac/1.2);Rw=max(VWV,dcm*VWPV)*(0.6+0.8*h6)*(1.0+0.3*min(ac,4.0))*ik;}\nfloat3 sp=seg-dv*dot(seg,dv);float spl=length(sp);float Lp=kc>0.5?0.0:(vl>0.5?spl:min(spl,Rw*LCPV));float3 ax=spl>0.01?sp/spl:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));\nfloat al=(kc>0.5?ABV:(vl>0.5?AVLV*(vg.z<0.0?1.0:0.5):ALV))*(kc+vl>0.5?1.0:min(1.0,Rw/max(Lp,Rw)*1.6+0.3))*fin*(lnd>0.5?(vl+kc>0.5?0.0:0.8*pat):1.0)*saturate((dcm-NF0V)/NF1V)*pf*bfd*(kc>0.5?min(ik,2.0):1.0);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl2=saturate(tr);float pd=length(pg-CP-spp*tl2);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl2,350.0+450.0*tl2,pd),smoothstep(0.05,0.25,tl2)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nfloat nS=kc>0.5?20.0:(vl>0.5?30.0:4.0);\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));\nINFO=float4(vis*min(al,1.0),Lp/Rw,Fc,nS+0.9*h5);\n\nif(vis*al<0.002){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat2 q=kc>0.5?float2(U.x*1.5,(U.y-0.5)*1.7321+0.5):float2(U.x,(U.y-0.5)*1.5000+0.5);float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;\nif(kc>0.5){float3 bx=normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 by=normalize(cross(bx,dv));X=pg+(bx*(q.x-0.5)+by*(q.y-0.5))*Rw*2.0;}\nif(vl>0.5){X=pg+ax*(q.x*Lp)+ay*(q.y-0.5)*Rw*2.0;}\nreturn X-W0;\n'
OPA='\nfloat md=floor(Q.w);float sdw=frac(Q.w);float2 Uq=(md>15.0&&md<=25.0)?float2(U.x*1.5,(U.y-0.5)*1.7321+0.5):float2(U.x,(U.y-0.5)*1.5000+0.5);\nif(md>25.0){float u=Uq.x;float v=(Uq.y-0.5)*2.0;float w=exp(-3.0*v*v);float st=0.75+0.25*sin(v*7.0+sdw*40.0);float tp=smoothstep(1.0,0.55,u)*smoothstep(0.0,0.25,u);return Q.x*w*tp*saturate(st);}\nif(md>15.0){float2 c=Uq-0.5;float an=atan2(c.y,c.x);float r=length(c)*2.0*(1.0+0.28*sin(an*3.0+sdw*31.0)+0.18*sin(an*5.0+sdw*57.0));float2 gc=floor(Uq*36.0);float g=frac(sin(dot(gc,float2(12.9898,78.233))+sdw*97.0)*43758.55);float g2=frac(sin(dot(floor(Uq*11.0),float2(39.3,11.7))+sdw*13.0)*24634.6);return Q.x*smoothstep(1.0,0.15,r)*(0.4+0.6*step(0.4,g))*(0.7+0.3*g2);}\nfloat KL=Q.y+3.0+SBL;float t=Uq.x*KL-1.5;float y=(Uq.y-0.5)*(3.0+2.0*SBW);float tr=1.0;\nfloat nS=md;\nfor(int i=0;i<SBN;i++){float fi=float(i);float o=(frac(sin(sdw*91.7+fi*17.13)*43758.55)*2.0-1.0)*SBW;float sh=frac(sin(sdw*37.3+fi*29.71)*24634.6)*SBL;\nfloat tt=t-sh;float dx=max(max(-tt,tt-Q.y*(0.55+0.45*frac(sin(sdw*53.1+fi*11.3)*31415.9))),0.0);float dy=y-o;tr*=1.0-(fi<nS?Q.x:0.0)*exp(-2.2*(dx*dx+dy*dy));}\nreturn 1.0-tr;\n'
KV={'QPSV': 4000.0, 'GPV': 48.0, 'LIFEV': 10.0, 'DMXV': 0.5, 'VSV': 30000.0, 'CLNV': 500.0, 'UPKV': 0.5, 'DCLV': 6000.0, 'DCHV': 30000.0, 'GDLV': 0.15, 'BDV': 0.07, 'VLV': 0.16, 'HCV': 4000.0, 'SVKV': 0.45, 'COKV': 0.5, 'BRV': 300.0, 'BGV': 250.0, 'ABV': 0.45, 'VLKV': 1.0, 'VWV': 350.0, 'VWPV': 0.006, 'AVLV': 0.085, 'TAUV': 1.2, 'PATV': 0.4, 'TS0V': 0.35, 'ZFKV': 0.3, 'CRKV': 0.0, 'SHV': 0.25, 'PXAV': 0.0009, 'ALV': 0.95, 'RCV': 35.0, 'RGV': 14.0, 'FS0V': 15000.0, 'FS1V': 30000.0, 'FSKV': 1.5, 'FW0V': 0.05, 'FW1V': 0.18, 'OW0V': 0.12, 'OW1V': 0.25, 'KCWV': 2.5, 'LCPV': 6.0, 'NF0V': 4000.0, 'NF1V': 6000.0, 'THV': 25000.0, 'KPMV': 0.35, 'SMINV': 0.25, 'SRNV': 0.6, 'NCK0V': 0.42, 'NCKWV': 0.15, 'PV0V': 6000.0, 'PV1V': 6000.0, 'DSK0V': 0.6, 'DSK1V': 0.8, 'FWKV': 1.2, 'SPRV': 25000.0, 'SPEV': 1.2}
PK={'SBN': 4, 'SBW': 0.6, 'SBL': 7.0}
for k in list(KV):
    g=k[:-1] if k.endswith("V") else k
    KV[k]=float(globals().get(g,KV[k]))
for k in list(PK):PK[k]=globals().get(k,PK[k])
LG=float(globals().get("LG",1.0));PREX=globals().get("PREX",True)
import math
LI,LS=10.0,unreal.Vector(0.0,-0.88,0.47)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);LI=float(dl.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z)
        log(f"sun {dl.get_name()} {LI} dir {LS}")
    else:log("sun not found, default")
except Exception as ex:log(f"sun read {ex}")
def fill(c):
    for k,v in PK.items():c=c.replace(k,str(int(v)) if k=="SBN" else f"{float(v):.4f}")
    for k in sorted(KV,key=len,reverse=True):c=c.replace(k,f"{float(KV[k]):.6f}")
    return c.replace("SUNV",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})")
log(f"look {KV} {PK} LG {LG}")
MP_=R+"/Materials/M_CV_SandPlume"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandPlume",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),
"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
MP=[("VX","ShipVX"),("VY","ShipVY"),("TT","ThrT"),("PCUR","PlCur"),("PCT0","PlC_T0"),("PCT1","PlC_T1")]+[(f"P{s}{f}",f"Pl{s}_{f}") for s in range(16) for f in F]
for i,(k,nm) in enumerate(MP):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2400-300*(i//40),800+(i%40)*60);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
INS=["U","D","E","P","CP","W0","VX","VY","TT","PCUR","PCT0","PCT1"]+[f"P{s}{f}" for s in range(16) for f in F]
MERGE=globals().get("MERGE",True)
def wire(n_):
    w=[MEL.connect_material_expressions(SRC[k],"",n_,k) for k in INS]
    log(f"{n_.get_editor_property('description')}: {sum(w)}/{len(w)} inputs linked")
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300)
ok_=False
if MERGE:
    try:
        c_w=cust(dm,fill(FLIGHT),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3)
        o=unreal.CustomOutput();o.set_editor_property("output_name","INFO");o.set_editor_property("output_type",CT.CMOT_FLOAT4)
        c_w.set_editor_property("additional_outputs",[o]);wire(c_w)
        ok_=MEL.connect_material_expressions(c_w,'INFO',vi,'VS') or MEL.connect_material_expressions(c_w,'INFO',vi,'')
        log(f"merged node, INFO output linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    c_w=cust(dm,fill(WPO),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(INFO),INS,-900,300,"PlumeInfo",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i)
    ok_=MEL.connect_material_expressions(c_i,'',vi,'VS') or MEL.connect_material_expressions(c_i,'',vi,'')
    log(f"two nodes, interp in {ok_}")
c_o=cust(dm,fill(OPA),["U","Q"],-400,300,"PlumeAlpha",CT.CMOT_FLOAT1)
log(f"opa wires {MEL.connect_material_expressions(SRC['U'],'',c_o,'U')} {MEL.connect_material_expressions(vi,'',c_o,'Q')}")
el=max(LS.z,0.05);KS=LI*(0.25+el)/math.pi
KSKY=float(globals().get("KSKY",0.85));GH0=float(globals().get("GH0",0.15));KGND=float(globals().get("KGND",0.75));QZM=float(globals().get("QZM",1.1))
log(f"KGND {KGND} QZM {QZM}");log(f"colour: ground behind = its own colour, sky behind = sand hue x sky brightness x KSKY {KSKY}")
EM=("float3 sc=SC"+("/max(View.PreExposure,1e-6)" if PREX else "")+";\nfloat L=max(dot(sc,float3(0.3,0.59,0.11)),1e-6);\nfloat gnd=saturate(((sc.r-sc.b)/L-GH0V)*4.0);\nfloat qz=min(Q.z,QZMV);\nfloat3 g=sc*qz*LGV*KGNDV;\nfloat3 sk=float3(1.39,0.90,0.49)*L*qz*KSKYV;\nreturn lerp(sk,g,gnd);\n").replace("LGV",f"{LG:.4f}").replace("KSKYV",f"{KSKY:.4f}").replace("GH0V",f"{GH0:.4f}").replace("KGNDV",f"{KGND:.4f}").replace("QZMV",f"{QZM:.4f}")
scn=node(dm,unreal.MaterialExpressionSceneColor,-700,-200)
c_e=cust(dm,EM,["SC","Q"],-400,-150,"PlumeSceneLit",CT.CMOT_FLOAT3)
log(f"emis wires {MEL.connect_material_expressions(scn,'',c_e,'SC')} {MEL.connect_material_expressions(vi,'',c_e,'Q')}")
df=node(dm,unreal.MaterialExpressionDepthFade,-150,300,fade_distance_default=150.0);MEL.connect_material_expressions(c_o,"",df,"Opacity")
log(f"wire {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":
    for p_ in EAL.list_assets(R+"/Models/SandPlumeT",True,False):
        a_=EAL.load_asset(p_)
        if isinstance(a_,unreal.StaticMesh):
            ts(a_,"positive_bounds_extension",unreal.Vector(500000,500000,60000));ts(a_,"negative_bounds_extension",unreal.Vector(500000,500000,15000));a_.modify();log(f"plume mesh bounds +-5 km, saved {EAL.save_loaded_asset(a_,False)}")
    log("material only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandPlumeT.glb")
t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandPlumeT")
t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
SM=None
for p in EAL.list_assets(R+"/Models/SandPlumeT",True,False):
    a=EAL.load_asset(p)
    if isinstance(a,unreal.StaticMesh):SM=a
log(f"mesh {SM.get_path_name() if SM else None}")
if SM is None:wd();raise SystemExit
smes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    bs=smes.get_lod_build_settings(SM,0);bs.set_editor_property("use_full_precision_u_vs",True);bs.set_editor_property("recompute_normals",False);bs.set_editor_property("recompute_tangents",False);smes.set_lod_build_settings(SM,0,bs);log("full precision uvs on")
except Exception as ex:log(f"build settings failed {ex}")
try:
    ns=SM.get_editor_property("nanite_settings");ns.set_editor_property("enabled",False);SM.set_editor_property("nanite_settings",ns)
except Exception as ex:log(f"nanite off failed {ex}")
SM.set_material(0,dm)
ts(SM,"positive_bounds_extension",unreal.Vector(500000,500000,60000));ts(SM,"negative_bounds_extension",unreal.Vector(500000,500000,15000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)}")
cs,root=comps();dc=None
for h,o in cs:
    if o.get_name().startswith("SandPlume"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("SandPlume"));dc=SDL.get_object(SDL.get_data(h));log("component added")
dc.modify()
ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"bounds_scale",1.0)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
ts(dc,"generate_overlap_events",False);ts(dc,"affect_distance_field_lighting",False);ts(dc,"visible",True);ts(dc,"hidden_in_game",False)
save_bp()
if STEP=="apply":boost(True)
log("SANDPLUME22G DONE");wd()
