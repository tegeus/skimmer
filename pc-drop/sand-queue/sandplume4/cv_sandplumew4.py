import os,sys,math,unreal
STEP=globals().get("STEP","apply");VAR=globals().get("VAR","sp4")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();CT=unreal.CustomMaterialOutputType
PD=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HERE=globals().get("HERE",os.path.join(PD,"Scripts","claude","sandplume4"));sys.path.insert(0,HERE)
import importlib,sandplume_hlsl as H;importlib.reload(H)
OUT=os.path.join(PD,"Scripts","claude","logs");os.makedirs(OUT,exist_ok=True);L=[]
def log(m):unreal.log("[CobraVanguard] SANDPLUME "+str(m));L.append(str(m))
def wd():open(os.path.join(OUT,"sandplume4.log"),"a",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    import re as _re
    _left=sorted(set(_re.findall(r"\b[A-Z][A-Z0-9]*V\b",code))-set(_re.findall(r"#define\s+(\w+)",code))|set(t_ for t_ in ("SANDCOL","SUNV","KSV","K1V","GSMACRO") if t_ in code))
    if _left:
        log(f"STOP: node {d} still has unfilled names {_left}");raise RuntimeError(f"unfilled names in {d}: {_left}")
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
log(f"STEP {STEP} VAR {VAR}")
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
def mpc_set_default(name,val):
    arr=list(mpc.get_editor_property("scalar_parameters"));hit=False
    for p in arr:
        if str(p.get_editor_property("parameter_name"))==name:p.set_editor_property("default_value",float(val));hit=True
    if not hit:
        p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",name);p.set_editor_property("default_value",float(val));arr.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",arr);log(f"MPC {name}={val} saved {EAL.save_loaded_asset(mpc,False)}")
if STEP in ("hide","show"):setvis("SandPlumeW",STEP=="show");save_bp();wd();raise SystemExit
if STEP in ("off","back"):mpc_set_default("SPOn",0.0);setvis("SandPlumeW",False);save_bp();log("sand plume off (SPOn 0, hidden): throw20 alone");wd();raise SystemExit
if STEP=="on":mpc_set_default("SPOn",1.0);setvis("SandPlumeW",True);save_bp();wd();raise SystemExit
if STEP in ("fill","unfill"):mpc_set_default("PlFill",1.0 if STEP=="fill" else 0.0);wd();raise SystemExit
names=[str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]
if "PlFill" not in names:mpc_set_default("PlFill",0.0);names.append("PlFill")
mpc_set_default("PlSWT",-100.0)
if "PlSWT" not in names:names.append("PlSWT")
if "SPOn" not in names:mpc_set_default("SPOn",1.0);names.append("SPOn")
for nm,dv in (("PlLSZ",0.0),("PlLVZ",0.0),("PlLWD",0.0),("PlLandOn",1.0)):
    if nm not in names:mpc_set_default(nm,dv);names.append(nm)
if STEP in ("landoff","landon"):mpc_set_default("PlLandOn",1.0 if STEP=="landon" else 0.0);wd();raise SystemExit
miss=[n for _,n in H.MPCIN if n not in names]
if miss:log(f"stopping: {len(miss)} MPC values missing, run plpool first: {miss[:5]}");wd();raise SystemExit
KV=dict(H.KV,**H.VARS.get(VAR,{}))
for k in list(KV):
    for g in (k,k[:-1]):
        if g in globals() and g not in ("H","L","P","T","G"):KV[k]=float(globals()[g]);log(f"knob {k}={KV[k]}");break
BR=float(globals().get("BR",1.0));FS=float(globals().get("FS",0.3))
LI,LS=10.0,unreal.Vector(0.45,-0.55,0.70)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);LI=float(dl.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z)
    log(f"sun {LI} dir {LS}")
except Exception as ex:log(f"sun read {ex}")
el=max(LS.z,0.05);KS=BR*LI*(0.25+el)/math.pi;K1=FS*LI/math.pi
SUN=(LS.x,LS.y,LS.z);log(f"knobs {KV} BR {BR} KS {KS:.3f} K1 {K1:.3f}")
MP_=R+"/Materials/M_CV_SandPlumeW"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandPlumeW",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
dm.modify();MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-2400,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-2400,100,coordinate_index=0),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-2400,200,coordinate_index=1),
"W0":w0,"OP":node(dm,unreal.MaterialExpressionObjectPositionWS,-2400,300),
"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-2400,400),
"T":node(dm,unreal.MaterialExpressionTime,-2400,500)}
TSRC=globals().get("TSRC","mpc");log(f"time source {TSRC}")
if TSRC=="mpc":
    _t=node(dm,unreal.MaterialExpressionCollectionParameter,-2400,500);_t.set_editor_property("collection",mpc);_t.set_editor_property("parameter_name","ThrT");SRC["T"]=_t
for i,(k,nm) in enumerate(H.MPCIN):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2800,600+i*60);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
atl=None
for p_ in (R+"/Textures/T_CV_GroundFineAtlas",R+"/Materials/T_CV_GroundFineAtlas"):
    if EAL.does_asset_exist(p_):atl=EAL.load_asset(p_);break
if atl is None:
    for a_ in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(R,True):
        if str(a_.asset_name)=="T_CV_GroundFineAtlas":atl=a_.get_asset();break
H.USE_G=atl is not None;INSX=H.INS_G if atl else H.INS
log("G atlas found: dry-land cut on" if atl else "G atlas not found: dry-land cut off")
if atl:SRC["G"]=node(dm,unreal.MaterialExpressionTextureObject,-2400,450,texture=atl)
c_w=cust(dm,H.fill(H.WPO,KV,SUN),INSX,-1200,600,"SandPlumeFlight",CT.CMOT_FLOAT3)
shared=False
try:
    co=unreal.CustomOutput();co.set_editor_property("output_name","INFO");co.set_editor_property("output_type",CT.CMOT_FLOAT4)
    c_w.set_editor_property("additional_outputs",[co]);shared=True
except Exception as ex:log(f"additional output not available {ex}")
if shared:c_i=c_w
else:
    c_w.set_editor_property("code",H.fill(H.WPO_NOINFO,KV,SUN))
    c_i=cust(dm,H.fill(H.INFOONLY,KV,SUN),INSX,-1200,300,"PlumeInfo",CT.CMOT_FLOAT4)
bad=0
for n_ in ((c_w,) if shared else (c_w,c_i)):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"))
        if not MEL.connect_material_expressions(SRC[k],"",n_,k):bad+=1
log(f"input wires failed {bad}")
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-800,300)
oname='INFO' if shared else ''
ok_=MEL.connect_material_expressions(c_i,oname,vi,'VS') or MEL.connect_material_expressions(c_i,oname,vi,'')
log(f'INFO shared with WPO node: {shared}, interpolator wired: {ok_}')
if shared and not ok_:
    c_w.set_editor_property('additional_outputs',[]);c_w.set_editor_property('code',H.fill(H.WPO_NOINFO,KV,SUN))
    c_i=cust(dm,H.fill(H.INFOONLY,KV,SUN),INSX,-1200,300,'PlumeInfo',CT.CMOT_FLOAT4)
    for ci in c_i.get_editor_property('inputs'):
        k=str(ci.get_editor_property('input_name'));MEL.connect_material_expressions(SRC[k],'',c_i,k)
    ok_=MEL.connect_material_expressions(c_i,'',vi,'VS') or MEL.connect_material_expressions(c_i,'',vi,'');log(f'fell back to a separate INFO node: {ok_}')
c_o=cust(dm,H.fill(H.OPA,KV,SUN),["U","Q"],-500,300,"PlumeAlpha",CT.CMOT_FLOAT1)
MEL.connect_material_expressions(SRC['U'],'',c_o,'U');MEL.connect_material_expressions(vi,'',c_o,'Q')
cv=node(dm,unreal.MaterialExpressionCameraVectorWS,-800,-200)
c_e=cust(dm,H.fill(H.EMI,KV,SUN,KS,K1),["CV","Q","U"],-500,-150,"PlumeLit",CT.CMOT_FLOAT3)
MEL.connect_material_expressions(cv,'',c_e,'CV');MEL.connect_material_expressions(vi,'',c_e,'Q');MEL.connect_material_expressions(SRC['U'],'',c_e,'U')
df=node(dm,unreal.MaterialExpressionDepthFade,-200,300,fade_distance_default=150.0);MEL.connect_material_expressions(c_o,"",df,"Opacity")
log(f"interp {ok_} wire {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":log("material only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandPlumeW.glb")
t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandPlumeW")
t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
SM=None
for p in EAL.list_assets(R+"/Models/SandPlumeW",True,False):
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
ts(SM,"positive_bounds_extension",unreal.Vector(400000,400000,15000));ts(SM,"negative_bounds_extension",unreal.Vector(400000,400000,2000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)}")
cs,root=comps();dc=None
for h,o in cs:
    if o.get_name().startswith("SandPlumeW"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("SandPlumeW"));dc=SDL.get_object(SDL.get_data(h));log("component added under root")
dc.modify()
ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"bounds_scale",1.0)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
ts(dc,"generate_overlap_events",False);ts(dc,"affect_distance_field_lighting",False);ts(dc,"visible",True);ts(dc,"hidden_in_game",False)
save_bp();log("SANDPLUME DONE");wd()
