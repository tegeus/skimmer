import os, re, math, unreal
STEP=globals().get("STEP","apply")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();CT=unreal.CustomMaterialOutputType
PD_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT=os.path.join(PD_,"Scripts","claude","diag_plumebillow1.txt");L=[]
HERE=os.path.join(PD_,"Scripts","claude","plumebillow1")
def log(m):unreal.log("[CobraVanguard] PLUMEBILLOW1 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t,extra=()):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l)
    if extra:
        ol=[]
        for nm,tp in extra:
            o=unreal.CustomOutput();o.set_editor_property("output_name",nm);o.set_editor_property("output_type",tp);ol.append(o)
        n.set_editor_property("additional_outputs",ol)
    return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
def grains_comp():
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is not None and o.get_name().startswith("SandPlume"):return o
    return None
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")
def first_mesh(path):
    for p in EAL.list_assets(path,True,False):
        a=EAL.load_asset(p)
        if isinstance(a,unreal.StaticMesh):return a
    return None
dc=grains_comp()
log(f"SandPlume component {dc.get_name() if dc else None}, mesh now {dc.get_editor_property('static_mesh').get_path_name() if dc and dc.get_editor_property('static_mesh') else None}")
if STEP=="back":
    old=first_mesh(R+"/Models/SandPlumeT")
    if dc is None or old is None:log("back: component or SM_CV_SandGrainsT missing");wd();raise SystemExit
    dc.modify();ts(dc,"static_mesh",old);save_bp();log("back to SM_CV_SandPlumeT (22g streaks only)");wd();raise SystemExit
KV={'BNMV': 2048.0, 'BNV': 1024.0, 'BLV': 2.2, 'BV0V': 21000.0, 'BV1V': 31000.0, 'BRKV': 0.85, 'BFWV': 0.55, 'BOUTV': 0.12, 'BUPV': 0.95, 'BKV': 0.0008, 'BXJV': 300.0, 'BWXV': 300.0, 'BS0V': 400.0, 'BS1V': 1600.0, 'BTGV': 0.25, 'BSSV': 0.45, 'BGRV': 0.8, 'BFGV': 2.5, 'BFTV': 0.15, 'BALV': 0.95, 'BNC0V': 2500.0, 'BNC1V': 3000.0, 'SHADV': 0.3, 'BAMV': 0.8, 'BSUNV': 0.9, 'BGKV': 0.95, 'BSATV': 1.0, 'BWRMV': 0.4, 'BSF0V': 0.3, 'BSF1V': 0.4, 'SHDKV': 0.55, 'GH0V': 0.15, 'KSKYV': 0.85, 'LSAV': 6000.0, 'BSKV': 0.35, 'BSKUV': 0.12, 'BFALV': 1200.0, 'BFT0V': 0.6, 'BTOPAV': 0.7, 'BFOOTV': 0.6, 'BTOPLV': 0.92, 'BSFHV': 0.6, 'LSBV': 30000.0, 'LS0V': 0.1, 'TW0V': 0.25, 'TWRV': 1.05, 'TK0V': 0.25, 'PNMV': 768.0, 'PNV': 384.0, 'PCSV': 24.0, 'SMINV': 0.05, 'SRNV': 0.6, 'PV0V': 17000.0, 'PV1V': 8000.0, 'PVRV': 35000.0, 'PVEV': 2.0, 'DMXV': 0.5, 'PLV': 10.0, 'PHKV': 7200.0, 'PRTV': 0.6, 'PSKV': 250.0, 'PS0V': 2.0, 'PSPV': 3500.0, 'PO0V': 800.0, 'PFWV': 40.0, 'PJXV': 2500.0, 'PS0SV': 300.0, 'PS1SV': 4500.0, 'PGTV': 0.7, 'PGRV': 0.06, 'PALV': 0.9, 'PRNV': 0.35, 'PRKV': 1.5, 'PRSV': 2.0, 'PRAV': 0.55, 'PFOV': 3.0, 'PTHV': 0.55, 'NF0V': 3000.0, 'NF1V': 4000.0, 'PGDBGV': 0.0}
for k in list(KV):
    KV[k]=float(globals().get(k[:-1],KV[k]))
log(f"look {KV}")
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
names=[str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]
F=["X0","Y0","DX","DY","VX","VY","W","T0","T1","S","Z","K"]
MP=[("TT","ThrT"),("PCUR","PlCur"),("PCT0","PlC_T0"),("PCT1","PlC_T1")]+[(f"P{s}{f}",f"Pl{s}_{f}") for s in range(16) for f in F]
miss=[n for _,n in MP if n not in names]
if miss:log(f"stopping: MPC values missing {miss}");wd();raise SystemExit
LS=unreal.Vector(0.0,-0.88,0.47)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z);log(f"sun {dl.get_name()} dir {LS}")
    else:log("sun not found, default")
except Exception as ex:log(f"sun read {ex}")
def fill(c):
    for k in sorted(KV,key=len,reverse=True):c=c.replace(k,f"{float(KV[k]):.6f}")
    return c.replace("SUNV",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})")
FLIGHT='float bi=floor(E.y*PNMV);float sh=fmod(bi,2.0);float bk=floor(bi*0.5);\n[branch]if(bk>PNV-0.5||(sh>0.5&&SHADV<0.001)){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);INFO3=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nint sl=int(fmod(bk,16.0));float ck=floor(bk/16.0);\nfloat X0=0.0;float Y0=0.0;float DXs=0.0;float DYs=0.0;float VXs=0.0;float VYs=0.0;float W=0.0;float T0=0.0;float T1=0.0;float Sx=0.0;float Z=0.0;float KK=1.0;\nswitch(sl){\ncase 0:X0=P0X0;Y0=P0Y0;DXs=P0DX;DYs=P0DY;VXs=P0VX;VYs=P0VY;W=P0W;T0=P0T0;T1=P0T1;Sx=P0S;Z=P0Z;KK=P0K;break;\ncase 1:X0=P1X0;Y0=P1Y0;DXs=P1DX;DYs=P1DY;VXs=P1VX;VYs=P1VY;W=P1W;T0=P1T0;T1=P1T1;Sx=P1S;Z=P1Z;KK=P1K;break;\ncase 2:X0=P2X0;Y0=P2Y0;DXs=P2DX;DYs=P2DY;VXs=P2VX;VYs=P2VY;W=P2W;T0=P2T0;T1=P2T1;Sx=P2S;Z=P2Z;KK=P2K;break;\ncase 3:X0=P3X0;Y0=P3Y0;DXs=P3DX;DYs=P3DY;VXs=P3VX;VYs=P3VY;W=P3W;T0=P3T0;T1=P3T1;Sx=P3S;Z=P3Z;KK=P3K;break;\ncase 4:X0=P4X0;Y0=P4Y0;DXs=P4DX;DYs=P4DY;VXs=P4VX;VYs=P4VY;W=P4W;T0=P4T0;T1=P4T1;Sx=P4S;Z=P4Z;KK=P4K;break;\ncase 5:X0=P5X0;Y0=P5Y0;DXs=P5DX;DYs=P5DY;VXs=P5VX;VYs=P5VY;W=P5W;T0=P5T0;T1=P5T1;Sx=P5S;Z=P5Z;KK=P5K;break;\ncase 6:X0=P6X0;Y0=P6Y0;DXs=P6DX;DYs=P6DY;VXs=P6VX;VYs=P6VY;W=P6W;T0=P6T0;T1=P6T1;Sx=P6S;Z=P6Z;KK=P6K;break;\ncase 7:X0=P7X0;Y0=P7Y0;DXs=P7DX;DYs=P7DY;VXs=P7VX;VYs=P7VY;W=P7W;T0=P7T0;T1=P7T1;Sx=P7S;Z=P7Z;KK=P7K;break;\ncase 8:X0=P8X0;Y0=P8Y0;DXs=P8DX;DYs=P8DY;VXs=P8VX;VYs=P8VY;W=P8W;T0=P8T0;T1=P8T1;Sx=P8S;Z=P8Z;KK=P8K;break;\ncase 9:X0=P9X0;Y0=P9Y0;DXs=P9DX;DYs=P9DY;VXs=P9VX;VYs=P9VY;W=P9W;T0=P9T0;T1=P9T1;Sx=P9S;Z=P9Z;KK=P9K;break;\ncase 10:X0=P10X0;Y0=P10Y0;DXs=P10DX;DYs=P10DY;VXs=P10VX;VYs=P10VY;W=P10W;T0=P10T0;T1=P10T1;Sx=P10S;Z=P10Z;KK=P10K;break;\ncase 11:X0=P11X0;Y0=P11Y0;DXs=P11DX;DYs=P11DY;VXs=P11VX;VYs=P11VY;W=P11W;T0=P11T0;T1=P11T1;Sx=P11S;Z=P11Z;KK=P11K;break;\ncase 12:X0=P12X0;Y0=P12Y0;DXs=P12DX;DYs=P12DY;VXs=P12VX;VYs=P12VY;W=P12W;T0=P12T0;T1=P12T1;Sx=P12S;Z=P12Z;KK=P12K;break;\ncase 13:X0=P13X0;Y0=P13Y0;DXs=P13DX;DYs=P13DY;VXs=P13VX;VYs=P13VY;W=P13W;T0=P13T0;T1=P13T1;Sx=P13S;Z=P13Z;KK=P13K;break;\ncase 14:X0=P14X0;Y0=P14Y0;DXs=P14DX;DYs=P14DY;VXs=P14VX;VYs=P14VY;W=P14W;T0=P14T0;T1=P14T1;Sx=P14S;Z=P14Z;KK=P14K;break;\ncase 15:X0=P15X0;Y0=P15Y0;DXs=P15DX;DYs=P15DY;VXs=P15VX;VYs=P15VY;W=P15W;T0=P15T0;T1=P15T1;Sx=P15S;Z=P15Z;KK=P15K;break;\ndefault:break;}\nfloat2 DD=float2(DXs,DYs);float2 V0=float2(VXs,VYs);float V=max(length(V0),1.0);\nfloat sc=saturate((Sx-SMINV)/SRNV);float vg=saturate((V-PV0V)/PV1V);float vk=pow(saturate(V/PVRV),PVEV);\nfloat rr=fmod(PCUR-float(sl)+16.0,16.0);float pf=(T1<=0.0||KK>0.5)?0.0:(rr<0.5?1.0:saturate((15.0-rr)*0.5+0.5-(PCT1-PCT0)));\nfloat amt=sqrt(sc)*vg;\n[branch]if(pf<0.001||amt<0.02||ck>PCSV*amt+0.5){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);INFO3=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat b1=frac(sin(bk*12.9898+78.233)*43758.5453);float b2=frac(sin(bk*12.9898+156.466)*43758.5453);float b4=frac(sin(bk*12.9898+312.932)*43758.5453);\nfloat b5=frac(sin(bk*12.9898+391.165)*43758.5453);float b6=frac(sin(bk*12.9898+469.398)*43758.5453);float b7=frac(sin(bk*12.9898+547.631)*43758.5453);\nfloat b8=frac(sin(bk*12.9898+625.864)*43758.5453);float b9=frac(sin(bk*12.9898+704.097)*43758.5453);float b10=frac(sin(bk*12.9898+782.33)*43758.5453);\nfloat b11=frac(sin(bk*12.9898+860.563)*43758.5453);float b12=frac(sin(bk*12.9898+938.796)*43758.5453);\nfloat tau_=b1*max(min(T1-T0,DMXV),0.05);float tl=T0+tau_;float ab=TT-tl;\n[branch]if(ab<0.0||ab>PLV){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);INFO3=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat aa=W*tau_;float sa=sin(aa);float ca=cos(aa);\nfloat2 pa=abs(W)<1e-4?V0*tau_:(V0*sa+float2(-V0.y,V0.x)*(1.0-ca))/W;\nfloat2 cpt=float2(X0,Y0)+pa+float2(DD.x*ca-DD.y*sa,DD.x*sa+DD.y*ca)-DD;\nfloat2 f0=V0/V;float2 fw=float2(f0.x*ca-f0.y*sa,f0.x*sa+f0.y*ca);float2 ow=float2(-fw.y,fw.x)*(W>=0.0?1.0:-1.0);\nfloat hb=pow(b6,0.6);float Hm=PHKV*vk*amt*(0.25+0.75*hb);\nfloat rise=1.0-exp(-ab/PRTV);float rn=b7<PRNV?1.0:0.0;float sink=PSKV*(1.0+rn*PRKV)*pow(max(ab-PS0V,0.0),1.5);\nfloat hgt=max(Hm*rise-sink,0.0);\nfloat spr=PSPV*vk*(0.4+0.6*b5)*(1.0-exp(-ab/0.8));\nfloat2 xy=cpt+ow*(spr+PO0V*b2)+fw*(PFWV*V*0.01*(1.0-exp(-ab/0.5))+(b9-0.5)*PJXV)+float2(-ow.y,ow.x)*(b12-0.5)*PJXV*0.5;\nfloat s=(PS0SV+PS1SV*vk*amt*(0.5+0.5*hb)*(1.0-exp(-ab/PGTV)))*(1.0+PGRV*ab)*exp(0.35*(b8-0.5)*2.0);\nfloat3 C=float3(xy,Z+hgt+0.55*s);\nfloat st=rn>0.5?1.0+PRSV*saturate((ab-PS0V)/2.0):1.0+1.5*exp(-ab/0.25);s*=rn>0.5?lerp(1.0,0.7,saturate((ab-PS0V)/2.0)):1.0;\nfloat al=(rn>0.5?lerp(1.0,PRAV,saturate((ab-PS0V)/2.0)):1.0)*PALV*saturate(ab/0.08)*saturate((PLV-ab)/PFOV)*lerp(1.0,PTHV,saturate((ab-2.0)/5.0))*pf;\nfloat hz=saturate(hgt/max(Hm,500.0));al*=lerp(1.0,BTOPAV,hz);\nfloat dcm=length(C-CP);al*=saturate((dcm-NF0V)/NF1V);\nfloat pc=length(P-CP);float3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(C-CP,spp)/ss;float tl2=saturate(tr);float pd=length(C-CP-spp*tl2);\nal*=lerp(1.0,smoothstep(0.3*s,0.7*s+150.0,pd),smoothstep(0.3,0.6,tl2)*(1.0-step(1.02,tr))*saturate((25000.0-pc)/10000.0));\n[branch]if(al<0.002){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);INFO3=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat3 SN=SUNV;float tile=floor(b11*8.0);float fl=b10<0.5?-1.0:1.0;\nfloat3 X;\nif(sh>0.5){\n float3 Cs=float3(C.xy-SN.xy*(C.z-Z)/max(SN.z,0.2),Z+60.0);float sz=s*1.3;\n X=Cs+float3(fl,0,0)*(U.x-0.5)*2.0*sz+float3(0,1,0)*(U.y-0.5)*2.0*sz;\n INFO3=float4(X0,Y0,Z+50.0,1.0);INFO=float4(al*SHADV*saturate(1.0-(C.z-Z)/6000.0),tile+0.5,ab,-1.0);INFO2=float4(0,0,1,0);\n}else{\n float3 vd=normalize(C-CP);float3 R=normalize(cross(float3(0,0,1),vd));float3 Uu=cross(vd,R);\n float ra=s*sqrt(st);float rc=s*rsqrt(st);float3 A=Uu;float3 Cx=R*fl;\n X=C+Cx*(U.x-0.5)*2.0*rc+A*(U.y-0.5)*2.0*ra;\n INFO=float4(al,tile+0.5,ab,hz);INFO2=float4(dot(SN,Cx),dot(SN,A),-dot(SN,vd),0);INFO3=float4(X0,Y0,Z+50.0,1.0);\n}\nreturn X-W0;\n'
PIX='float t=floor(INFO.y);float2 uv=float2((frac(t*0.25)*4.0+saturate(U.x))*0.25,(floor(t*0.25)+1.0-saturate(U.y))*0.5);\nfloat4 A=Texture2DSampleLevel(TA,TASampler,uv,0.0);float4 B=Texture2DSampleLevel(TB,TBSampler,uv,0.0);\nfloat at=B.z;float ag=INFO.z;\nfloat3 sc=SC/max(View.PreExposure,1e-6);float L0=max(dot(sc,float3(0.3,0.59,0.11)),1e-6);float gnd=saturate(((sc.r-sc.b)/L0-GH0V)*4.0);\nfloat3 sg=SCG/max(View.PreExposure,1e-6);float Lg=max(dot(sg,float3(0.3,0.59,0.11)),1e-6);if(GUV.z>0.5&&(sg.r-sg.b)/Lg>GH0V+0.1){sc=sg;L0=Lg;gnd=1.0;}\nif(PGDBGV>0.5){OPA=1.0;return GUV.z>0.5?sg:float3(1,0,1);}\nfloat3 base=lerp(lerp(float3(1,1,1),float3(1.39,0.90,0.49),0.7)*L0*KSKYV*0.75,sc,gnd);\nif(INFO.w<0.0){OPA=saturate(pow(at,0.6)*INFO.x);return sc*SHDKV;}\nfloat sx=INFO2.x;float sy=INFO2.y;float sz=INFO2.z;\nfloat Ld=max(sx,0.0)*A.x+max(-sx,0.0)*A.y+max(sy,0.0)*A.z+max(-sy,0.0)*A.w+max(sz,0.0)*B.x+max(-sz,0.0)*B.y;\nfloat m6=(A.x+A.y+A.z+A.w+B.x+B.y)/6.0;\nfloat L=lerp(1.0,BAMV*(0.5+0.5*m6)+BSUNV*Ld,saturate(at*1.5))*lerp(BFOOTV,BTOPLV,INFO.w);\nfloat sf=saturate((ag-BSF0V)/BSF1V+BSFHV*INFO.w);\nOPA=saturate(lerp(pow(saturate(at*1.3),0.8),pow(at,1.8)*0.75,sf)*INFO.x);\nfloat3 c=base*BGKV*min(L,lerp(1.0,4.0,gnd));float lm=dot(c,float3(0.3,0.59,0.11));c=lm+(c-lm)*(BSATV+BWRMV*saturate(1.0-L));\nreturn max(c,0.0);\n'
TX={}
for nm in ("T_CV_SandBillow3A","T_CV_SandBillow3B"):
    tp=R+"/Textures/SandBillow/"+nm
    if not EAL.does_asset_exist(tp) or globals().get("REIMPORT",False):
        t=unreal.AssetImportTask();t.set_editor_property("filename",os.path.join(HERE,nm+".png"));t.set_editor_property("destination_path",R+"/Textures/SandBillow")
        t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True);AT.import_asset_tasks([t])
    tx=EAL.load_asset(tp)
    if tx is None:log(f"stopping: texture {nm} not imported");wd();raise SystemExit
    tx.modify();ts(tx,"srgb",False);ts(tx,"compression_settings",unreal.TextureCompressionSettings.TC_DEFAULT);ts(tx,"lod_group",unreal.TextureGroup.TEXTUREGROUP_EFFECTS)
    log(f"texture {nm} saved {EAL.save_loaded_asset(tx,False)} {tx.blueprint_get_size_x()}x{tx.blueprint_get_size_y()}");TX[nm]=tx
MP_=R+"/Materials/M_CV_SandPlumeBillow"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandPlumeBillow",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False);ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
for i,(k,nm) in enumerate(MP):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,800+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
INS=['U', 'E', 'P', 'CP', 'W0', 'TT', 'PCUR', 'PCT0', 'PCT1', 'P0X0', 'P0Y0', 'P0DX', 'P0DY', 'P0VX', 'P0VY', 'P0W', 'P0T0', 'P0T1', 'P0S', 'P0Z', 'P0K', 'P1X0', 'P1Y0', 'P1DX', 'P1DY', 'P1VX', 'P1VY', 'P1W', 'P1T0', 'P1T1', 'P1S', 'P1Z', 'P1K', 'P2X0', 'P2Y0', 'P2DX', 'P2DY', 'P2VX', 'P2VY', 'P2W', 'P2T0', 'P2T1', 'P2S', 'P2Z', 'P2K', 'P3X0', 'P3Y0', 'P3DX', 'P3DY', 'P3VX', 'P3VY', 'P3W', 'P3T0', 'P3T1', 'P3S', 'P3Z', 'P3K', 'P4X0', 'P4Y0', 'P4DX', 'P4DY', 'P4VX', 'P4VY', 'P4W', 'P4T0', 'P4T1', 'P4S', 'P4Z', 'P4K', 'P5X0', 'P5Y0', 'P5DX', 'P5DY', 'P5VX', 'P5VY', 'P5W', 'P5T0', 'P5T1', 'P5S', 'P5Z', 'P5K', 'P6X0', 'P6Y0', 'P6DX', 'P6DY', 'P6VX', 'P6VY', 'P6W', 'P6T0', 'P6T1', 'P6S', 'P6Z', 'P6K', 'P7X0', 'P7Y0', 'P7DX', 'P7DY', 'P7VX', 'P7VY', 'P7W', 'P7T0', 'P7T1', 'P7S', 'P7Z', 'P7K', 'P8X0', 'P8Y0', 'P8DX', 'P8DY', 'P8VX', 'P8VY', 'P8W', 'P8T0', 'P8T1', 'P8S', 'P8Z', 'P8K', 'P9X0', 'P9Y0', 'P9DX', 'P9DY', 'P9VX', 'P9VY', 'P9W', 'P9T0', 'P9T1', 'P9S', 'P9Z', 'P9K', 'P10X0', 'P10Y0', 'P10DX', 'P10DY', 'P10VX', 'P10VY', 'P10W', 'P10T0', 'P10T1', 'P10S', 'P10Z', 'P10K', 'P11X0', 'P11Y0', 'P11DX', 'P11DY', 'P11VX', 'P11VY', 'P11W', 'P11T0', 'P11T1', 'P11S', 'P11Z', 'P11K', 'P12X0', 'P12Y0', 'P12DX', 'P12DY', 'P12VX', 'P12VY', 'P12W', 'P12T0', 'P12T1', 'P12S', 'P12Z', 'P12K', 'P13X0', 'P13Y0', 'P13DX', 'P13DY', 'P13VX', 'P13VY', 'P13W', 'P13T0', 'P13T1', 'P13S', 'P13Z', 'P13K', 'P14X0', 'P14Y0', 'P14DX', 'P14DY', 'P14VX', 'P14VY', 'P14W', 'P14T0', 'P14T1', 'P14S', 'P14Z', 'P14K', 'P15X0', 'P15Y0', 'P15DX', 'P15DY', 'P15VX', 'P15VY', 'P15W', 'P15T0', 'P15T1', 'P15S', 'P15Z', 'P15K']
def wire(n_):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300);vi2=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,450);vi3=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,550)
def lnk(a,o,b):return MEL.connect_material_expressions(a,o,b,'VS') or MEL.connect_material_expressions(a,o,b,'')
ok_=False
if globals().get("MERGE",True):
    try:
        c_w=cust(dm,fill(FLIGHT),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3,[("INFO",CT.CMOT_FLOAT4),("INFO2",CT.CMOT_FLOAT4),("INFO3",CT.CMOT_FLOAT4)]);wire(c_w)
        ok_=lnk(c_w,'INFO',vi) and lnk(c_w,'INFO2',vi2) and lnk(c_w,'INFO3',vi3);log(f"merged node, INFO outputs linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    H3="return float3(P.x,P.y,P.z-100000.0)-W0;";H4="return float4(0,0,0,0);"
    pre="float4 INFO=float4(0,0,0,0);float4 INFO2=float4(0,0,0,0);float4 INFO3=float4(0,0,0,0);\n"
    c_w=cust(dm,fill(pre+FLIGHT),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(pre+FLIGHT.replace(H3,H4).replace("return X-W0;","return INFO;")),INS,-900,300,"PlumeInfo",CT.CMOT_FLOAT4)
    c_j=cust(dm,fill(pre+FLIGHT.replace(H3,H4).replace("return X-W0;","return INFO2;")),INS,-900,450,"PlumeInfo2",CT.CMOT_FLOAT4)
    c_k=cust(dm,fill(pre+FLIGHT.replace(H3,H4).replace("return X-W0;","return INFO3;")),INS,-900,150,"PlumeInfo3",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i);wire(c_j);wire(c_k);ok_=lnk(c_i,'',vi) and lnk(c_j,'',vi2) and lnk(c_k,'',vi3);log(f"three nodes, interpolators linked {ok_}")
ta=node(dm,unreal.MaterialExpressionTextureObject,-700,-500);ta.set_editor_property("texture",TX["T_CV_SandBillow3A"]);ts(ta,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
tb=node(dm,unreal.MaterialExpressionTextureObject,-700,-350);tb.set_editor_property("texture",TX["T_CV_SandBillow3B"]);ts(tb,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
scn=node(dm,unreal.MaterialExpressionSceneColor,-700,-200)
GUV="float4 dcl=mul(float4(G.xyz-PW,0.0),View.TranslatedWorldToClip);float2 nd=(SP*2.0-1.0)*float2(1.0,-1.0);float4 cg=float4(nd*PD,0.0,PD)+dcl;float2 uv=(cg.xy/max(cg.w,1.0))*float2(0.5,-0.5)+0.5;float ok=(G.w>0.5&&cg.w>1.0&&uv.x>0.002&&uv.x<0.998&&uv.y>0.002&&uv.y<0.998)?1.0:0.0;return float3(saturate(uv),ok);"
spn=node(dm,unreal.MaterialExpressionScreenPosition,-1300,-700);pdn=node(dm,unreal.MaterialExpressionPixelDepth,-1300,-600);pwn=node(dm,unreal.MaterialExpressionWorldPosition,-1300,-500)
c_g=cust(dm,GUV,["G","PW","SP","PD"],-1000,-650,"PlumeGroundUV",CT.CMOT_FLOAT3)
gw=[MEL.connect_material_expressions(vi3,"",c_g,"G"),MEL.connect_material_expressions(pwn,"",c_g,"PW"),MEL.connect_material_expressions(spn,"",c_g,"SP"),MEL.connect_material_expressions(pdn,"",c_g,"PD")]
cm=node(dm,unreal.MaterialExpressionComponentMask,-800,-650,r=True,g=True,b=False,a=False);gw.append(MEL.connect_material_expressions(c_g,"",cm,""))
scg=node(dm,unreal.MaterialExpressionSceneColor,-700,-650)
gok=ts(scg,"input_mode",unreal.MaterialSceneAttributeInputMode.COORDINATES)
cg_ok=False
for pin in ("","Input","UV","Coordinates","Offset Fraction"):
    try:
        if MEL.connect_material_expressions(cm,"",scg,pin):cg_ok=True;break
    except Exception:pass
log(f"ground colour wires {gw} scenecolor coordinates mode {gok} linked {cg_ok}")
if not (gok and cg_ok and all(gw)):
    log("ground colour sampling NOT available, plume uses the pixel-behind colour");c_g=node(dm,unreal.MaterialExpressionConstant3Vector,-1000,-650)
PSRC={"U":SRC["U"],"INFO":vi,"INFO2":vi2,"SC":scn,"TA":ta,"TB":tb,"SCG":scg,"GUV":c_g}
def pwire(n_):
    r=[]
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));r.append(MEL.connect_material_expressions(PSRC[k],"",n_,k))
    return r
pok=False
try:
    c_e=cust(dm,fill(PIX),["U","INFO","INFO2","SC","TA","TB","SCG","GUV"],-300,-200,"PlumeShade",CT.CMOT_FLOAT3,[("OPA",CT.CMOT_FLOAT1)]);log(f"shade wires {pwire(c_e)}")
    df=node(dm,unreal.MaterialExpressionDepthFade,-50,300,fade_distance_default=200.0)
    pok=MEL.connect_material_expressions(c_e,"OPA",df,"Opacity");log(f"shade node with OPA output linked {pok}")
    if not pok:MEL.delete_material_expression(dm,c_e);MEL.delete_material_expression(dm,df)
except Exception as ex:log(f"shade node with OPA failed {ex}");pok=False
if not pok:
    c_e=cust(dm,fill("float OPA=0.0;\n"+PIX),["U","INFO","INFO2","SC","TA","TB","SCG","GUV"],-300,-200,"PlumeShade",CT.CMOT_FLOAT3);pwire(c_e)
    c_o=cust(dm,fill("float OPA=0.0;\n"+PIX.replace("return max(c,0.0);","return OPA;").replace("return sc*SHDKV;","return OPA;")),["U","INFO","INFO2","SC","TA","TB","SCG","GUV"],-300,100,"PlumeAlpha",CT.CMOT_FLOAT1);pwire(c_o)
    df=node(dm,unreal.MaterialExpressionDepthFade,-50,300,fade_distance_default=200.0);MEL.connect_material_expressions(c_o,"",df,"Opacity");log("two pixel nodes")
log(f"wire {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":log("material only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandPlumeB.glb")
SM=first_mesh(R+"/Models/SandPlumeB")
if SM is None or globals().get("REIMPORT",False):
    t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandPlumeB")
    t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
    AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
    SM=first_mesh(R+"/Models/SandPlumeB")
if SM is None:log("stopping: mesh not imported");wd();raise SystemExit
smes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    bs=smes.get_lod_build_settings(SM,0);bs.set_editor_property("use_full_precision_u_vs",True);bs.set_editor_property("recompute_normals",False);bs.set_editor_property("recompute_tangents",False);smes.set_lod_build_settings(SM,0,bs);log("full precision uvs on")
except Exception as ex:log(f"build settings failed {ex}")
try:
    ns=SM.get_editor_property("nanite_settings");ns.set_editor_property("enabled",False);SM.set_editor_property("nanite_settings",ns)
except Exception as ex:log(f"nanite off failed {ex}")
gm=EAL.load_asset(R+"/Materials/M_CV_SandPlume")
sl=[str(m.get_editor_property("material_slot_name")) for m in SM.get_editor_property("static_materials")]
log(f"slots {sl}")
ig=next((i for i,n in enumerate(sl) if "Streak" in n),0);ib=next((i for i,n in enumerate(sl) if "Billow" in n),1)
SM.set_material(ig,gm);SM.set_material(ib,dm)
ts(SM,"positive_bounds_extension",unreal.Vector(500000,500000,60000));ts(SM,"negative_bounds_extension",unreal.Vector(500000,500000,15000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} sections {SM.get_num_sections(0)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)} streaks slot {ig} billow slot {ib}")
if dc is None:log("stopping: SandPlume component not found (run throw22 first)");wd();raise SystemExit
dc.modify();ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"affect_distance_field_lighting",False)
save_bp();log("PLUMEBILLOW1 DONE");wd()
