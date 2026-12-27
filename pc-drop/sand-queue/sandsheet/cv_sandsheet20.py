import os, unreal
STEP=globals().get("STEP","mat");UNLIT=globals().get("UNLIT",True);PREX=globals().get("PREX",True);LG=globals().get("LG",1.1)
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sandsheet.txt");L=[]
def log(m):unreal.log("[CobraVanguard] SANDSHEET "+str(m));L.append(str(m))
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
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
HERE=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","sandsheet")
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
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")
if STEP in ("hide","show"):
    cs,_=comps();n=0
    for h,o in cs:
        if o.get_name().startswith("SandSheet"):o.modify();ts(o,"visible",STEP=="show");ts(o,"hidden_in_game",STEP=="hide");n+=1
    log(f"{STEP} {n}");save_bp();wd();raise SystemExit
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
names=[str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]
need=["ShipVX","ShipVY","WingX","WingY","WingZ","WingDig","SandDry"]
log(f"mpc has {[(k,k in names) for k in need]}")
if not all(k in names for k in need):log("missing MPC parameter, stopping");wd();raise SystemExit
HN=['ThrT', 'ThrCS', 'ThrLD', 'ThrPS', 'ThrPE', 'ThrHX', 'ThrHY', 'ThrHZ', 'ThrHD', 'ThrHVX', 'ThrHVY', 'ThrPX', 'ThrPY', 'ThrPZ', 'ThrPD', 'ThrPVX', 'ThrPVY']
add=[k for k in HN if k not in names]
if add:
    arr=list(mpc.get_editor_property("scalar_parameters"))
    for k in add:
        p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",k);p.set_editor_property("default_value",0.0);arr.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",arr);log(f"mpc +{add} saved {EAL.save_loaded_asset(mpc,False)}")
else:log("mpc throw-hold params present")
TP=R+"/Textures/T_CV_SandStreak"
PNG=os.path.join(HERE,"T_CV_SandStreak.png")
ti=unreal.AssetImportTask();ti.set_editor_property("filename",PNG);ti.set_editor_property("destination_path",R+"/Textures");ti.set_editor_property("destination_name","T_CV_SandStreak")
ti.set_editor_property("automated",True);ti.set_editor_property("replace_existing",True);ti.set_editor_property("save",False);AT.import_asset_tasks([ti])
tx=EAL.load_asset(TP);tx.modify();ts(tx,"srgb",False);ts(tx,"compression_settings",unreal.TextureCompressionSettings.TC_GRAYSCALE);ts(tx,"lod_group",unreal.TextureGroup.TEXTUREGROUP_EFFECTS)
log(f"texture {tx.get_path_name()} {tx.blueprint_get_size_x() if hasattr(tx,'blueprint_get_size_x') else ''} saved {EAL.save_loaded_asset(tx,False)}")
MP_=R+"/Materials/M_CV_SandSheet"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandSheet",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT if UNLIT else unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
ts(dm,"two_sided",True);ts(dm,"tangent_space_normal",False)
LM=globals().get("LM","TLM_VOLUMETRIC_PER_VERTEX_DIRECTIONAL");log(f"lighting {LM} {ts(dm,'translucency_lighting_mode',getattr(unreal.TranslucencyLightingMode,LM))}")
ts(dm,"used_with_static_lighting",False)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),
"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
for i,(k,nm) in enumerate((("VX","ShipVX"),("VY","ShipVY"),("WX","WingX"),("WY","WingY"),("WZ","WingZ"),("WD","WingDig"),("DRY","SandDry"),("TT","ThrT"),("CS","ThrCS"),("LD","ThrLD"),("PS","ThrPS"),("PE","ThrPE"),("HX","ThrHX"),("HY","ThrHY"),("HZ","ThrHZ"),("HD","ThrHD"),("HVX","ThrHVX"),("HVY","ThrHVY"),("PX","ThrPX"),("PY","ThrPY"),("PZ","ThrPZ"),("PD","ThrPD"),("PVX","ThrPVX"),("PVY","ThrPVY"))):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,1000+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
WPO='\nfloat L_=D.x<0.75?0.3:0.7;float a_=frac(TT/L_+E.y)*L_;float tq=TT-a_;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat T=TT;VX=hv.x;VY=hv.y;WX=Hs.x+hv.x*(TT-le);WY=Hs.y+hv.y*(TT-le);WD=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;WZ=Hs.z-max(WD,0.0);\n\nfloat s1=D.x;float s2=D.y;float s3=E.y;\nfloat on=step(frac(s2*7.77+s1*3.3),0.58);\nfloat2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;\nfloat L=s1<0.75?0.3:0.7;float a=frac(T/L+s3)*L;\nfloat sv=saturate((V-3000.0)/27000.0);\nfloat spI=saturate((V-2500.0)/37500.0);float I=pow(spI,1.3)*saturate((WD-5.0)/40.0)*saturate(DRY);float amt=step(frac(s2*7.77+s1*3.3),0.58*saturate(I*IMPCV+0.12))*step(0.0005,I);\nfloat h4=frac(sin(s1*71.3+s3*19.7)*43758.5);float h5=frac(sin(s2*37.1+s3*91.3)*24634.6);\nfloat vz0=VZKV*lerp(2500.0,22000.0,pow(I,0.8))*(0.5+1.0*s2*s2);\nfloat c=CDRV+2.0*h5;float ex=exp(-c*a);float e=1.0-ex;\nfloat2 vh0=0.35*vel+r*sd*vz0*(0.01+0.04*h4)+f*(h5-0.5)*400.0;\n\nfloat2 hor=-vel*a+vh0*e/c+f*(h4-0.5)*1000.0+r*sd*(h5-0.3)*350.0;\nfloat z=(vz0+GRVV/c)*e/c-GRVV*a/c;\nfloat2 tw=P.xy-float2(WX,WY);float2 inw=length(tw)>1.0?normalize(tw):-r*sd;float3 C=float3(float2(WX,WY)+inw*clamp(WD*2.0,100.0,400.0)*frac(s3*13.7+s1*5.3),WZ+max(WD,0.0))+float3(hor,max(z,20.0));\nfloat3 vw=float3(vh0*ex-vel,(vz0+GRVV/c)*ex-GRVV/c);\nfloat young=saturate(1.0-a/0.2);\nfloat dc=length(C-CP);\nfloat sz=lerp(150.0,650.0,saturate(a/0.4))*(0.6+0.8*frac(s1*7.3+s2*3.1))*(IMPLV+(1.0-IMPLV)*sqrt(I))*step(0.001,amt)*lerp(0.35,1.0,saturate((dc-1500.0)/3500.0));\nfloat3 d=(C-CP)/max(dc,1.0);\nfloat3 sp=P-CP;float ss=max(dot(sp,sp),1.0);float tr=dot(C-CP,sp)/ss;float tl=saturate(tr);float pd=length(C-CP-sp*tl);\nsz*=lerp(1.0,smoothstep(150.0+250.0*tl,350.0+450.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nfloat h6=frac(sin(s1*13.9+s2*57.1+s3*7.7)*31415.9);float orl=saturate(lerp(ORLV,ORLOV,saturate(a/0.35))+(h6-0.5)*JITV);float3 vo=vw+float3(vel*(1.0-orl),0.0);float3 ax=vo-d*dot(vo,d);ax=length(ax)>1.0?normalize(ax):normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));\nfloat3 ay=normalize(cross(ax,d));\nfloat2 q=U-0.5;\nfloat clp=step(CLPV,h6);float asp=lerp(lerp(ASPAV,ASPBV,young)*(0.45+1.1*h4*h4)*lerp(1.0,0.6,abs(ax.z)*VCAPV),1.1,clp);float wd=WIDV*lerp(0.75+0.5*h5,1.3,clp);float3 X=C+(q.x*ax*asp+q.y*ay*wd)*sz;\nreturn X-W0;\n'
CARD='\nfloat L_=D.x<0.75?0.3:0.7;float a_=frac(TT/L_+E.y)*L_;float tq=TT-a_;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat T=TT;VX=hv.x;VY=hv.y;WX=Hs.x+hv.x*(TT-le);WY=Hs.y+hv.y*(TT-le);WD=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;WZ=Hs.z-max(WD,0.0);\n\nfloat s1=D.x;float s2=D.y;float s3=E.y;\nfloat on=step(frac(s2*7.77+s1*3.3),0.58);\nfloat2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;\nfloat L=s1<0.75?0.3:0.7;float a=frac(T/L+s3)*L;\nfloat sv=saturate((V-3000.0)/27000.0);\nfloat spI=saturate((V-2500.0)/37500.0);float I=pow(spI,1.3)*saturate((WD-5.0)/40.0)*saturate(DRY);float amt=step(frac(s2*7.77+s1*3.3),0.58*saturate(I*IMPCV+0.12))*step(0.0005,I);\nfloat h4=frac(sin(s1*71.3+s3*19.7)*43758.5);float h5=frac(sin(s2*37.1+s3*91.3)*24634.6);\nfloat vz0=VZKV*lerp(2500.0,22000.0,pow(I,0.8))*(0.5+1.0*s2*s2);\nfloat c=CDRV+2.0*h5;float ex=exp(-c*a);float e=1.0-ex;\nfloat2 vh0=0.35*vel+r*sd*vz0*(0.01+0.04*h4)+f*(h5-0.5)*400.0;\n\nfloat lf=saturate(a/0.08)*(1.0-saturate((a/L-0.45)/0.55));\nfloat ground=saturate((a-0.01)/0.06);\nreturn min((0.55+0.45*sqrt(I))*amt*lf*lerp(0.6,0.2,saturate(a/0.5))*lerp(0.45,1.0,ground)*AKV,1.0);\n'
SUNE='\nfloat fs=pow(saturate(-dot(CV,LS)),3.0);\nreturn ALB*(K0+K1*fs);\n'
TUV='\nfloat s1=D.x;float s2=D.y;float k=floor(frac(s1*17.3+s2*5.1)*4.0);\nfloat2 uv=U;if(frac(s2*9.1)>0.5)uv.x=1.0-uv.x;\nreturn (uv+float2(fmod(k,2.0),floor(k*0.5)))*0.5;\n'
COL='\nfloat s1=D.x;float s2=D.y;return lerp(float3(0.70,0.57,0.42),float3(0.82,0.69,0.53),s1)*(0.92+0.16*s2);\n'
KV=dict(IMPLV=globals().get("IMPL",0.55),IMPCV=globals().get("IMPC",2.4),ORLOV=globals().get("ORLO",0.3),JITV=globals().get("JIT",0.5),CLPV=globals().get("CLP",0.6),VCAPV=globals().get("VCAP",1.0),ORLV=globals().get("ORL",0.2),VZKV=globals().get("VZK",1.0),CDRV=globals().get("CDR",4.0),GRVV=globals().get("GRV",1600.0),ASPAV=globals().get("ASPA",2.5),ASPBV=globals().get("ASPB",3.0),WIDV=globals().get("WID",1.0),AKV=globals().get("AK",3.5))
for _k,_v in KV.items():WPO=WPO.replace(_k,f"{float(_v):.4f}");CARD=CARD.replace(_k,f"{float(_v):.4f}")
log(f"look {KV}")
c_w=cust(dm,WPO,["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","TT","CS","LD","PS","PE","HX","HY","HZ","HD","HVX","HVY","PX","PY","PZ","PD","PVX","PVY","CP","W0"],-900,600,"SheetFlight",F3)
c_o=cust(dm,CARD,["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","TT","CS","LD","PS","PE","HX","HY","HZ","HD","HVX","HVY","PX","PY","PZ","PD","PVX","PVY"],-900,300,"SheetAlpha",F1)
c_s=cust(dm,TUV,["U","D"],-1100,420,"SheetUV",unreal.CustomMaterialOutputType.CMOT_FLOAT2)
smp=node(dm,unreal.MaterialExpressionTextureSample,-850,420);smp.set_editor_property("texture",tx)
try:smp.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
except Exception as ex:log(f"sampler type {ex}")
c_c=cust(dm,COL,["D"],-900,0,"SheetColour",F3)
for n_ in (c_w,c_o,c_c,c_s):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
mo=node(dm,unreal.MaterialExpressionMultiply,-650,350);MEL.connect_material_expressions(c_o,"",mo,"A");MEL.connect_material_expressions(c_s,"",smp,"UVs");MEL.connect_material_expressions(smp,"R",mo,"B")
df=node(dm,unreal.MaterialExpressionDepthFade,-500,300,fade_distance_default=200.0);MEL.connect_material_expressions(mo,"",df,"Opacity")
up=node(dm,unreal.MaterialExpressionConstant3Vector,-500,450,constant=unreal.LinearColor(0,0,1,1))
import math
LI,LS=10.0,unreal.Vector(0.0,-0.88,0.47)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);LI=float(dl.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z)
        log(f"sun {dl.get_name()} {LI} dir {LS}")
    else:log("sun not found, default 10 lux pitch -28")
except Exception as ex:log(f"sun read {ex}")
EF=globals().get("EF",0.4);FS=globals().get("FS",1.0)
el=max(LS.z,0.05);K0=EF*LI*el/math.pi;K1=FS*LI/math.pi
sc=SUNE.replace("LS",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})").replace("K0",f"{K0:.4f}").replace("K1",f"{K1:.4f}")
cv=node(dm,unreal.MaterialExpressionCameraVectorWS,-1300,-200)
if UNLIT:
    KS=LI*(0.25+el)/math.pi
    sl=("float3 sc=SC"+("/max(View.PreExposure,1e-6)" if PREX else "")+";\nfloat sky=saturate(((SC.b-SC.r)/max(dot(SC,float3(0.3,0.59,0.11)),1e-6)-0.05)*3.0);\nfloat3 g=sc*(dot(ALB,float3(0.3,0.59,0.11))/0.65)*LGV*lerp(TAV,TBV,saturate(TX*1.5));\nfloat fs=pow(saturate(-dot(CV,LS)),3.0);\nfloat3 sk=ALB*0.62*(KSV+K1*fs);\nreturn lerp(g,sk,sky);\n").replace("LS",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})").replace("KSV",f"{KS:.4f}").replace("K1",f"{K1:.4f}").replace("LGV",f"{LG:.4f}").replace("TAV",f"{globals().get('TA',1.3):.4f}").replace("TBV",f"{globals().get('TB',0.75):.4f}")
    scn=node(dm,unreal.MaterialExpressionSceneColor,-1300,-350)
    c_e=cust(dm,sl,["ALB","CV","SC","TX"],-900,-250,"SheetSceneLit",F3);log(f"tx wire {MEL.connect_material_expressions(smp,'R',c_e,'TX')}");log(f"unlit scene-matched, LG {LG} KS {KS:.3f} prex {PREX} sc wire {MEL.connect_material_expressions(scn,'',c_e,'SC')}")
else:c_e=cust(dm,sc,["ALB","CV"],-900,-250,"SheetSunFloor",F3)
log(f"emis K0 {K0:.3f} K1 {K1:.3f} wire {MEL.connect_material_expressions(c_c,'',c_e,'ALB')} {MEL.connect_material_expressions(cv,'',c_e,'CV')} {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)}")
log(f"wire {MEL.connect_material_property(c_c,'',unreal.MaterialProperty.MP_BASE_COLOR)} {MEL.connect_material_property(up,'',unreal.MaterialProperty.MP_NORMAL)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.connect_material_property(node(dm,unreal.MaterialExpressionConstant,-500,0,r=1.0),"",unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(node(dm,unreal.MaterialExpressionConstant,-500,80,r=0.2),"",unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":log("material only, mesh and component untouched");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandSheet.glb")
t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandSheet")
t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
SM=None
for p in EAL.list_assets(R+"/Models/SandSheet",True,False):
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
ts(SM,"positive_bounds_extension",unreal.Vector(10000,60000,5000));ts(SM,"negative_bounds_extension",unreal.Vector(60000,60000,1000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {smes.get_num_uv_channels(SM,0)}")
cs,root=comps();dc=None
for h,o in cs:
    if o.get_name().startswith("SandSheet"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("SandSheet"));dc=SDL.get_object(SDL.get_data(h));log("component added")
dc.modify()
ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"bounds_scale",1.0)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
ts(dc,"generate_overlap_events",False);ts(dc,"affect_distance_field_lighting",False);ts(dc,"visible",True);ts(dc,"hidden_in_game",False)
save_bp();log("SANDSHEET DONE");wd()
