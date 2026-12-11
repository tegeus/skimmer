import os, json, unreal
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools()
F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
HERE=os.path.dirname(os.path.abspath(__file__))
DIAG=[]
def log(m):unreal.log("[CobraVanguard] SANDNEAR "+str(m));DIAG.append(str(m))
def wd():
    try:open(os.path.join(HERE,"diag_sand_near.txt"),"w",encoding="utf-8").write("\n".join(DIAG)+"\n")
    except Exception as e:unreal.log_warning(str(e))
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p}: {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t)
    l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
EXR=os.path.join(HERE,"T_CV_GroundFine.exr");GLB=os.path.join(HERE,"SM_CV_SandNear.glb")
for f in (EXR,GLB):
    if not os.path.isfile(f):unreal.log_error("[CobraVanguard] missing "+f);raise SystemExit
def imp(fn,dest,name,opts=None):
    t=unreal.AssetImportTask()
    for k,v in (("filename",fn),("destination_path",dest),("destination_name",name),("automated",True),("replace_existing",True),("save",True)):t.set_editor_property(k,v)
    if opts is not None:t.set_editor_property("options",opts)
    AT.import_asset_tasks([t]);return list(t.get_editor_property("imported_object_paths"))
log(f"tex import {imp(EXR,R+'/Textures','T_CV_GroundFine')}")
GT=EAL.load_asset(R+"/Textures/T_CV_GroundFine")
ts(GT,"srgb",False)
ok=False
for nm in ("TC_SINGLE_FLOAT","TC_HDR_F32","TC_HDR"):
    if hasattr(unreal.TextureCompressionSettings,nm):
        if ts(GT,"compression_settings",getattr(unreal.TextureCompressionSettings,nm)):log("compression "+nm);break
ts(GT,"mip_gen_settings",unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS);ts(GT,"never_stream",True)
ts(GT,"filter",unreal.TextureFilter.TF_BILINEAR);ts(GT,"address_x",unreal.TextureAddress.TA_WRAP);ts(GT,"address_y",unreal.TextureAddress.TA_WRAP)
EAL.save_loaded_asset(GT);log(f"T_CV_GroundFine {GT.blueprint_get_size_x()}x{GT.blueprint_get_size_y()}")
MP=R+"/Models/SM_CV_SandNear"
log(f"mesh import {imp(GLB,R+'/Models','SM_CV_SandNear')}")
SM=EAL.load_asset(MP+"/StaticMeshes/SM_CV_SandNear") if EAL.does_asset_exist(MP+"/StaticMeshes/SM_CV_SandNear") else None
if SM is None:
    for p in EAL.list_assets(R+"/Models",recursive=True,include_folder=False):
        if "SandNear" in p:
            a=EAL.load_asset(p)
            if isinstance(a,unreal.StaticMesh):SM=a;break
if SM is None:log("NO MESH");wd();raise SystemExit
log("mesh "+SM.get_path_name())
try:
    ns=SM.get_editor_property("nanite_settings");ns.set_editor_property("enabled",False);SM.set_editor_property("nanite_settings",ns)
except Exception as e:log(f"nanite {e}")
SES=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    bs=SES.get_lod_build_settings(SM,0)
    for k,v in (("use_full_precision_u_vs",True),("recompute_normals",False),("recompute_tangents",True),("generate_lightmap_u_vs",False),("remove_degenerates",False),("use_high_precision_tangent_basis",False)):
        try:bs.set_editor_property(k,v)
        except Exception as e:log(f"bs {k} {e}")
    SES.set_lod_build_settings(SM,0,bs);log("build settings set")
except Exception as e:log(f"build settings {e}")
ts(SM,"positive_bounds_extension",unreal.Vector(0,0,8000));ts(SM,"negative_bounds_extension",unreal.Vector(0,0,8000))
EAL.save_loaded_asset(SM)
FL=1.0
try:
    d=SM.get_static_mesh_description(0)
    n=d.get_vertex_instance_count();log(f"vertex instances {n} uv ch {SES.get_num_uv_channels(SM,0)}")
    S=[]
    for i in range(0,n,max(1,n//40)):
        vi=unreal.VertexInstanceID(i);v=d.get_vertex_instance_vertex(vi);p=d.get_vertex_position(v);uv=d.get_vertex_instance_uv(vi,0)
        S.append((p.x,p.y,p.z,uv.x,uv.y))
    zs=[s[2] for s in S];log(f"z range {min(zs)} {max(zs)}")
    import itertools
    best=None
    for a,b,c in itertools.combinations(S,3):
        du1=(b[3]-a[3],b[4]-a[4]);du2=(c[3]-a[3],c[4]-a[4]);dp1=(b[0]-a[0],b[1]-a[1]);dp2=(c[0]-a[0],c[1]-a[1])
        ju=du1[0]*du2[1]-du1[1]*du2[0];jp=dp1[0]*dp2[1]-dp1[1]*dp2[0]
        if abs(ju)>1.0 and abs(jp)>1.0:best=(ju,jp,a,b,c);break
    if best:
        FLc=1.0 if best[0]*best[1]>0 else -1.0
        log(f"uv det {best[0]:.1f} pos det {best[1]:.1f} -> flip check {FLc} (kept 1) sample {S[:3]}")
    try:
        t=d.get_polygon_triangles(unreal.PolygonID(0)) if hasattr(d,"get_polygon_triangles") else []
        log(f"tri0 {t}")
    except Exception as e:log(f"tri {e}")
except Exception as e:log(f"mesh description {e}")
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
pr=list(mpc.get_editor_property("scalar_parameters"));have=[str(p.get_editor_property("parameter_name")) for p in pr]
for nm,dv in (("NearOn",1.0),("NearDepth",1.0),("NearFlip",FL),("WindDir",60.0),("WindSpeed",8.0),("WindGust",0.5)):
    if nm in have:
        if nm=="NearFlip":
            for p in pr:
                if str(p.get_editor_property("parameter_name"))==nm:p.set_editor_property("default_value",dv)
        continue
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",nm);p.set_editor_property("default_value",dv);pr.append(p)
mpc.set_editor_property("scalar_parameters",pr);EAL.save_loaded_asset(mpc);log("MPC NearOn NearDepth NearFlip WindDir WindSpeed WindGust")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
RT=EAL.load_asset(R+"/Materials/RT_CV_SandTrail")
GS="#define GS(q) Texture2DSampleLevel(G,GSampler,frac(float2((q).x/204800.0+0.5,-(q).y/204800.0+0.5))+0.00048828125,0).r\n"
WPO=GS+"""
float2 S=float2(SX,SY);float2 C=floor(S/400.0+0.5)*400.0;
float s=U1.x*100.0;float2 o=float2(U0.x,U0.y*FL)*100.0;
float H=96.0*s;float ch=max(abs(o.x),abs(o.y));
float m=saturate((ch/H-0.7)/0.25);
float2 od=floor(frac(o/(2.0*s)+0.0001)*2.0+0.0001);
float2 p=C+o;
#define HT(q) (GS(q)+Texture2DSampleLevel(Tr,TrSampler,frac((q)/204800.0),0).r*60.0*DS*(1.0-smoothstep(15000.0,17000.0,max(abs((q).x-C.x),abs((q).y-C.y)))))
float h0=HT(p);float hl=h0;
if(od.x>0.5&&od.y>0.5)hl=0.25*(HT(p+float2(s,s))+HT(p+float2(-s,s))+HT(p+float2(s,-s))+HT(p+float2(-s,-s)));
else if(od.x>0.5)hl=0.5*(HT(p+float2(s,0))+HT(p-float2(s,0)));
else if(od.y>0.5)hl=0.5*(HT(p+float2(0,s))+HT(p-float2(0,s)));
float lift=5.0*smoothstep(17000.0,18000.0,ch*(s>150.0?1.0:0.0));
float z=lerp(h0,hl,m)+lift-(1.0-saturate(NO))*200000.0;
return float3(p,z)-WP;
"""
GN=GS+"""
float e=100.0;
float hx=GS(WP.xy+float2(e,0))-GS(WP.xy-float2(e,0));
float hy=GS(WP.xy+float2(0,e))-GS(WP.xy-float2(0,e));
return normalize(float3(-hx,-hy,2.0*e));
"""
PUSH="""
float2 C=floor(float2(SX,SY)/400.0+0.5)*400.0;
float2 d=abs(WP.xy-C);float ch=max(d.x,d.y);
return float3(0,0,-2500.0*saturate(NO)*(1.0-smoothstep(17600.0,18400.0,ch)));
"""
def walk(m):
    seen={};st=[]
    for pn in dir(unreal.MaterialProperty):
        if not pn.startswith("MP_"):continue
        try:e=MEL.get_material_property_input_node(m,getattr(unreal.MaterialProperty,pn))
        except Exception:e=None
        if e:st.append(e)
    while st:
        e=st.pop()
        k=e.get_path_name()
        if k in seen:continue
        seen[k]=e
        try:
            for x in MEL.get_inputs_for_material_expression(m,e):
                if x:st.append(x)
        except Exception:pass
    return list(seen.values())
SAND=EAL.load_asset(R+"/Materials/M_CV_Sand")
NP=R+"/Materials/M_CV_SandNear"
FRESH=not EAL.does_asset_exist(NP)
NM=EAL.duplicate_asset(R+"/Materials/M_CV_Sand",NP) if FRESH else EAL.load_asset(NP)
log(f"near material {NM.get_path_name() if NM else None} fresh {FRESH}")
if NM is None:wd();raise SystemExit
if not FRESH:
    up=0
    for e in walk(NM):
        if isinstance(e,unreal.MaterialExpressionCustom):
            dd=str(e.get_editor_property("description"))
            if dd=="NearPatch":e.set_editor_property("code",WPO);up+=1
            elif dd=="NearGroundNormal":e.set_editor_property("code",GN);up+=1
    log(f"updated code in {up} nodes")
    gto=[e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionTextureObject) and e.get_editor_property("texture")==GT]
    log(f"ground tex nodes {len(gto)}")
else:
    log(f"duplicated {NM.get_path_name() if NM else None}")
    w=MEL.get_material_property_input_node(NM,unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    log(f"near wpo before {w.get_editor_property('description') if w and isinstance(w,unreal.MaterialExpressionCustom) else w}")
    gto=node(NM,unreal.MaterialExpressionTextureObject,-2600,-900,texture=GT);ts(gto,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    rto=node(NM,unreal.MaterialExpressionTextureObject,-2600,-800,texture=RT);ts(rto,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    wp=node(NM,unreal.MaterialExpressionWorldPosition,-2600,-1000)
    try:wp.set_editor_property("world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    except Exception as e:log(f"wp mode {e}")
    u0=node(NM,unreal.MaterialExpressionTextureCoordinate,-2600,-1100,coordinate_index=0)
    u1=node(NM,unreal.MaterialExpressionTextureCoordinate,-2600,-1200,coordinate_index=1)
    wc=cust(NM,WPO,["WP","U0","U1","SX","SY","G","Tr","FL","DS","NO"],-2200,-1000,"NearPatch",F3)
    for pin,src in (("WP",wp),("U0",u0),("U1",u1),("G",gto),("Tr",rto)):MEL.connect_material_expressions(src,"",wc,pin)
    for i,(pin,nm) in enumerate((("SX","ShipX"),("SY","ShipY"),("FL","NearFlip"),("DS","NearDepth"),("NO","NearOn"))):MEL.connect_material_expressions(mpin(NM,nm,-3000,-1300-i*110),"",wc,pin)
    MEL.connect_material_property(wc,"",unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    pwp=node(NM,unreal.MaterialExpressionWorldPosition,-2600,-600)
    gn=cust(NM,GN,["WP","G"],-2200,-600,"NearGroundNormal",F3)
    MEL.connect_material_expressions(pwp,"",gn,"WP");MEL.connect_material_expressions(gto,"",gn,"G")
    rew=0
    for e in walk(NM):
        if not isinstance(e,unreal.MaterialExpressionCustom) or e==gn or e==wc:continue
        names=[str(c.get_editor_property("input_name")) for c in e.get_editor_property("inputs")]
        try:ins=MEL.get_inputs_for_material_expression(NM,e)
        except Exception as ex:log(f"inputs {ex}");continue
        for nm,src in zip(names,ins):
            if src is not None and isinstance(src,unreal.MaterialExpressionVertexNormalWS):
                if MEL.connect_material_expressions(gn,"",e,nm):rew+=1;log(f"N rewired {e.get_editor_property('description')}.{nm}")
    log(f"normal inputs rewired {rew}")
for k,v in (("two_sided",False),("used_with_nanite",False),("used_with_static_lighting",False)):ts(NM,k,v)
MEL.recompile_material(NM);EAL.save_loaded_asset(NM)
w=MEL.get_material_property_input_node(SAND,unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
if w and isinstance(w,unreal.MaterialExpressionCustom) and str(w.get_editor_property("description"))=="NearPush":log("M_CV_Sand push already in")
else:
    if w:log(f"M_CV_Sand had WPO {w} - replaced")
    pw=node(SAND,unreal.MaterialExpressionWorldPosition,-2600,-1400)
    try:pw.set_editor_property("world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    except Exception as e:log(f"wp mode {e}")
    pc=cust(SAND,PUSH,["WP","SX","SY","NO"],-2200,-1400,"NearPush",F3)
    MEL.connect_material_expressions(pw,"",pc,"WP")
    for i,(pin,nm) in enumerate((("SX","ShipX"),("SY","ShipY"),("NO","NearOn"))):MEL.connect_material_expressions(mpin(SAND,nm,-3000,-1500-i*110),"",pc,pin)
    MEL.connect_material_property(pc,"",unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    log("M_CV_Sand: ground under the near patch pushed down")
for k,v in (("max_world_position_offset_displacement",2600.0),):ts(SAND,k,v);ts(NM,k,v)
MEL.recompile_material(SAND);EAL.save_loaded_asset(SAND);MEL.recompile_material(NM);EAL.save_loaded_asset(NM)
SM.set_material(0,NM);EAL.save_loaded_asset(SM)
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
dc=None;root=None
for h in SS.k2_gather_subobject_data_for_blueprint(bp):
    o=SDL.get_object(SDL.get_data(h))
    if o is None:continue
    if isinstance(o,unreal.SceneComponent) and root is None and not isinstance(o,unreal.SceneCaptureComponent2D):root=h
    if o.get_name().startswith("SandNear"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("SandNear"));dc=SDL.get_object(SDL.get_data(h))
ts(dc,"static_mesh",SM);dc.set_material(0,NM)
for k,v in (("cast_shadow",True),("receives_decals",True),("render_custom_depth",False),("visible",True),("hidden_in_game",False),("generate_overlap_events",False),("absolute_rotation",True),("absolute_scale",True),("bounds_scale",1.0)):ts(dc,k,v)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
BEL.compile_blueprint(bp);EAL.save_loaded_asset(bp)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();lv=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor):
    if a.get_class().get_name().startswith("BP_CobraVanguard"):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name().startswith("SandNear"):
                lv.append(c.get_name());c.modify();c.set_visibility(True);c.set_hidden_in_game(False);c.set_material(0,NM)
if lv:unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
log(f"placed ship {lv}")
try:
    pts=json.load(open(os.path.join(HERE,"ground_check.json")))
    gm=EAL.load_asset(R+"/Models/SM_CV_TileGroundL1") or None
    if gm is None:
        for p in EAL.list_assets(R,recursive=True,include_folder=False):
            if p.split(".")[-1]=="SM_CV_TileGroundL1":gm=EAL.load_asset(p);break
    d=gm.get_static_mesh_description(0) if gm else None
    if d:
        nv=d.get_vertex_count();idx={}
        for i in range(nv):
            q=d.get_vertex_position(unreal.VertexID(i));idx[(round(q.x),round(q.y))]=q.z
        err=[];miss=0
        for x,y,z in pts:
            k=(round(x),round(y))
            if k in idx:err.append(abs(idx[k]-z))
            else:miss+=1
        log(f"ground check: {len(err)} matched, {miss} missing, max err cm {max(err) if err else None}; mesh verts {nv}")
except Exception as e:log(f"ground check {e}")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
wd();log("SAND NEAR V3 DONE")
