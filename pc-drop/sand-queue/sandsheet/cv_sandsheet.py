import os, unreal
STEP=globals().get("STEP","apply")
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
MP_=R+"/Materials/M_CV_SandSheet"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandSheet",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
ts(dm,"two_sided",True);ts(dm,"tangent_space_normal",False)
ts(dm,"translucency_lighting_mode",unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
ts(dm,"used_with_static_lighting",False)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),
"T":node(dm,unreal.MaterialExpressionTime,-1800,500),"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
for i,(k,nm) in enumerate((("VX","ShipVX"),("VY","ShipVY"),("WX","WingX"),("WY","WingY"),("WZ","WingZ"),("WD","WingDig"),("DRY","SandDry"))):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,1000+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
WPO='\nfloat s1=D.x;float s2=D.y;float s3=E.y;\nfloat2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;\nfloat L=s1<0.6?0.45:1.3;float a=frac(T/L+s3)*L;\nfloat sv=saturate((V-1500.0)/30000.0);\nfloat amt=saturate((WD-5.0)/40.0)*saturate(DRY)*saturate((V-1500.0)/6000.0);\n\nfloat vz0=lerp(6000.0,15000.0,sv)*(0.55+0.9*s2*s2);\nfloat c=6.0+2.0*frac(s1*5.37+s3*2.11);\nfloat e=1.0-exp(-c*a);\nfloat h4=frac(sin(s1*71.3+s3*19.7)*43758.5);\nfloat2 hor=-vel*a+(0.35*vel+r*sd*vz0*(0.04+0.16*h4)+f*(s2-0.5)*900.0)*e/c;\nfloat z=(vz0+980.0/c)*e/c-980.0*a/c;\nfloat3 C=float3(WX,WY,WZ+max(WD,0.0))+float3(hor,max(z,30.0));\nfloat sz=lerp(300.0,900.0,saturate(a/0.6))*(0.7+0.6*frac(s1*7.3+s2*3.1))*step(0.001,amt);\nfloat3 d=normalize(C-CP);float3 rr=normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));float3 up=cross(rr,d);\nfloat ang=s2*6.2832;float2 cs=float2(cos(ang),sin(ang));float2 q=U-0.5;q=float2(q.x*cs.x-q.y*cs.y,q.x*cs.y+q.y*cs.x);\nfloat3 X=C+(q.x*rr+q.y*up)*sz;\nreturn X-W0;\n'
OPA='\nfloat s1=D.x;float s2=D.y;float s3=E.y;\nfloat2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;\nfloat L=s1<0.6?0.45:1.3;float a=frac(T/L+s3)*L;\nfloat sv=saturate((V-1500.0)/30000.0);\nfloat amt=saturate((WD-5.0)/40.0)*saturate(DRY)*saturate((V-1500.0)/6000.0);\n\nfloat lf=saturate(a/0.04)*(1.0-saturate((a/L-0.55)/0.45));\nfloat2 q=U-0.5;float rd=length(q)*2.0;\nfloat n=frac(sin(dot(floor(U*5.0)+s1*17.0,float2(12.9898,78.233)))*43758.55);\nfloat disc=saturate(1.0-rd);disc=disc*disc*(0.6+0.4*n);\nreturn amt*lf*disc*lerp(0.6,0.25,saturate(a/0.8));\n'
COL='\nfloat s1=D.x;return lerp(float3(0.70,0.57,0.42),float3(0.80,0.67,0.51),s1);\n'
c_w=cust(dm,WPO,["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","T","CP","W0"],-900,600,"SheetFlight",F3)
c_o=cust(dm,OPA,["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","T"],-900,300,"SheetAlpha",F1)
c_c=cust(dm,COL,["D"],-900,0,"SheetColour",F3)
for n_ in (c_w,c_o,c_c):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
df=node(dm,unreal.MaterialExpressionDepthFade,-500,300,fade_distance_default=200.0);MEL.connect_material_expressions(c_o,"",df,"Opacity")
up=node(dm,unreal.MaterialExpressionConstant3Vector,-500,450,constant=unreal.LinearColor(0,0,1,1))
log(f"wire {MEL.connect_material_property(c_c,'',unreal.MaterialProperty.MP_BASE_COLOR)} {MEL.connect_material_property(up,'',unreal.MaterialProperty.MP_NORMAL)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.connect_material_property(node(dm,unreal.MaterialExpressionConstant,-500,0,r=1.0),"",unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(node(dm,unreal.MaterialExpressionConstant,-500,80,r=0.2),"",unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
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
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {SM.get_num_uv_channels(0)} verts {SM.get_num_vertices(0)}")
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
