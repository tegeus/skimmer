import os, unreal
STEP=globals().get("STEP","apply");NG=int(globals().get("NG",50000))
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_graincost.txt");L=[]
def log(m):unreal.log("[CobraVanguard] GRAINCOST "+str(m));L.append(str(m))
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
HERE=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","graincost")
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
        if o.get_name().startswith("GrainCost"):o.modify();ts(o,"visible",STEP=="show");ts(o,"hidden_in_game",STEP=="hide");n+=1
    log(f"{STEP} {n}");save_bp();wd();raise SystemExit
WPO='\nfloat idx=E.y;\nif(idx*80000.0>NGV)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat2 vel=float2(VX,VY);float V=length(vel);float2 f=V>100.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat a=frac(T*0.8+D.x);\nfloat3 C=P+float3(f*(-6000.0*a-500.0*D.y)+r*(-900.0-1600.0*E.x*a),0.0)+float3(0,0,150.0+1800.0*a*(1.0-0.6*a)*(0.4+0.6*D.y));\nfloat3 dv=float3(f,0.6*(1.0-2.0*a));float3 d=normalize(C-CP);float3 ax=dv-d*dot(dv,d);ax=length(ax)>0.001?normalize(ax):float3(1,0,0);float3 ay=normalize(cross(ax,d));\nfloat2 q=U-0.5;return C+q.x*ax*150.0+q.y*ay*25.0-W0;\n'
OPA='\nfloat2 q=abs(U*2.0-1.0);return 0.6*(1.0-q.y)*sqrt(saturate(1.0-q.x));\n'

MP_=R+"/Materials/M_CV_GrainCost"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_GrainCost",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False)
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),
"T":node(dm,unreal.MaterialExpressionTime,-1800,500),"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
for i,(k,nm) in enumerate((("VX","ShipVX"),("VY","ShipVY"))):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,1000+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
c_w=cust(dm,WPO.replace("NGV",f"{float(NG):.1f}"),["U","D","E","P","VX","VY","T","CP","W0"],-900,600,"GrainFlight",F3)
c_o=cust(dm,OPA,["U"],-900,300,"GrainAlpha",F1)
for n_ in (c_w,c_o):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
sc=node(dm,unreal.MaterialExpressionSceneColor,-900,0)
mul=node(dm,unreal.MaterialExpressionMultiply,-500,0,const_b=1.1);MEL.connect_material_expressions(sc,"",mul,"A")
df=node(dm,unreal.MaterialExpressionDepthFade,-500,300,fade_distance_default=200.0);MEL.connect_material_expressions(c_o,"",df,"Opacity")
log(f"wire {MEL.connect_material_property(mul,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)} NG {NG}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="n":log("count changed only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_GrainCost.glb")
t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/GrainCost")
t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
SM=None
for p in EAL.list_assets(R+"/Models/GrainCost",True,False):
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
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)}")
cs,root=comps();dc=None
for h,o in cs:
    if o.get_name().startswith("GrainCost"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("GrainCost"));dc=SDL.get_object(SDL.get_data(h));log("component added")
dc.modify()
ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"bounds_scale",1.0)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
ts(dc,"generate_overlap_events",False);ts(dc,"affect_distance_field_lighting",False);ts(dc,"visible",True);ts(dc,"hidden_in_game",False)
save_bp();log("GRAINCOST DONE");wd()
