import os, unreal
R="/Game/CobraVanguard";FX=R+"/FX";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;FU=unreal.FXConverterUtilitiesLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();SEC=unreal.ScriptExecutionCategory;IT=unreal.NiagaraScriptInputType;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude",globals().get("LOGNAME","build_grain_test3.txt"))
L=[];FAILED=[]
def log(m):unreal.log("[CobraVanguard] GRAIN3 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
LS=unreal.EditorLoadingAndSavingUtils
log(f"dirty before {[p.get_name() for p in LS.get_dirty_content_packages()]} {[p.get_name() for p in LS.get_dirty_map_packages()]}")
E="/Niagara/Enums/";P="/Niagara/Modules/";D="/Niagara/DynamicInputs/"
def A(p):return FU.create_asset_data(p)
def args(p,v=None):return unreal.CreateScriptContextArgs(A(p),v) if v else unreal.CreateScriptContextArgs(A(p))
def en(p,v):return FU.create_script_input_enum(p,v)
def fl(v):return FU.create_script_input_float(v)
def vec(x,y,z):return FU.create_script_input_vector(unreal.Vector(x,y,z))
def bo(v):return FU.create_script_input_bool(v)
def sp(s,mn,pn,inp,*e):
    try:r=s.set_parameter(pn,inp,*e)
    except Exception as ex:r=f"EXC {ex}"
    log(f"  {mn}.{pn} -> {r}")
    if r is not True:FAILED.append(f"{mn}.{pn}")
    return r is True
def dyn(path,typ,ins,ver=None):
    c=FU.create_script_context(args(path,ver))
    for k,v in ins.items():
        r=c.set_parameter(k,v)
        if r is not True:FAILED.append(f"di {path.split('/')[-1]}.{k}");log(f"    di {path.split('/')[-1]}.{k} -> {r}")
    return FU.create_script_input_dynamic(c,typ)
def rr(a,b):return dyn(D+"UniformRange/V2/RandomRangeFloat.RandomRangeFloat",IT.FLOAT,{"Minimum":fl(a),"Maximum":fl(b)},[1,0])
def mul(a,b):return dyn(D+"Multiply/Multiply_Float.Multiply_Float",IT.FLOAT,{"A":a,"B":b})
def add(a,b):return dyn(D+"Add/Add_Float.Add_Float",IT.FLOAT,{"A":a,"B":b})
def age_lerp(a,b):return dyn(D+"Lerp/Lerp_Float.Lerp_Float",IT.FLOAT,{"A":fl(a),"B":fl(b),"Alpha":FU.create_script_input_linked_parameter("Particles.NormalizedAge",IT.FLOAT)},[1,0])
NS="NPC_CV"
CONST=globals().get("CONST")
def npcp(n):return fl(CONST[n]) if CONST else FU.create_script_input_linked_parameter(f"NPC.{NS}.{n}",IT.FLOAT)
mat=EAL.load_asset(FX+"/M_CV_GrainTest");sph=unreal.load_asset("/Engine/BasicShapes/Sphere")
M5=globals().get("MODE5")
DN="M_CV_GrainDust3" if globals().get("MODE8") else ("M_CV_GrainDust2" if M5 else "M_CV_GrainDust");DP=f"{FX}/{DN}"
if EAL.does_asset_exist(DP):dmat=EAL.load_asset(DP);log("dust material exists, reused")
else:
    dmat=AT.create_asset(DN,FX,unreal.Material,unreal.MaterialFactoryNew())
    dmat.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT)
    pc=MEL.create_material_expression(dmat,unreal.MaterialExpressionParticleColor,-700,0)
    if M5:dmat.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT);log(f"dust emissive (unlit) {MEL.connect_material_property(pc,'',MP.MP_EMISSIVE_COLOR)}")
    else:log(f"dust basecolor {MEL.connect_material_property(pc,'',MP.MP_BASE_COLOR)}")
    tc=MEL.create_material_expression(dmat,unreal.MaterialExpressionTextureCoordinate,-900,300)
    cu=MEL.create_material_expression(dmat,unreal.MaterialExpressionCustom,-700,300)
    cu.set_editor_property("code","float d=length(UV-0.5)*2.0; float f=saturate(1.0-d); return f*f*(3.0-2.0*f);")
    cu.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT1);cu.set_editor_property("description","SoftDisc")
    ci=unreal.CustomInput();ci.set_editor_property("input_name","UV");cu.set_editor_property("inputs",[ci])
    log(f"dust uv {MEL.connect_material_expressions(tc,'',cu,'UV')}")
    mu=MEL.create_material_expression(dmat,unreal.MaterialExpressionMultiply,-450,300)
    log(f"dust a {MEL.connect_material_expressions(cu,'',mu,'A')} {MEL.connect_material_expressions(pc,'A',mu,'B')}")
    df=MEL.create_material_expression(dmat,unreal.MaterialExpressionDepthFade,-250,300);df.set_editor_property("fade_distance_default",300.0)
    log(f"dust depthfade {MEL.connect_material_expressions(mu,'',df,'Opacity')} {MEL.connect_material_property(df,'',MP.MP_OPACITY)}")
    rc=MEL.create_material_expression(dmat,unreal.MaterialExpressionConstant,-450,150);rc.set_editor_property("r",1.0)
    MEL.connect_material_property(rc,"",MP.MP_ROUGHNESS)
    dmat.set_editor_property("used_with_niagara_sprites",True)
    MEL.recompile_material(dmat);log(f"dust material saved {EAL.save_loaded_asset(dmat)}")
NN=globals().get("NN_OVERRIDE","NS_CV_SandGrainTest3");i=3
while EAL.does_asset_exist(f"{FX}/{NN}"):i+=1;NN=f"NS_CV_SandGrainTest{i}"
ns=AT.create_asset(NN,FX,unreal.NiagaraSystem,unreal.NiagaraSystemFactoryNew());log(f"system {ns.get_path_name()}")
def mesh_renderer(em,name):
    mr=FU.create_mesh_renderer_properties()
    me=unreal.NiagaraMeshRendererMeshProperties();me.set_editor_property("Mesh",sph)
    ms=unreal.Array(unreal.NiagaraMeshRendererMeshProperties);ms.append(me);mr.set_editor_property("Meshes",ms)
    mr.set_editor_property("bOverrideMaterials",True)
    om=unreal.NiagaraMeshMaterialOverride();om.set_editor_property("ExplicitMat",mat)
    oa=unreal.Array(unreal.NiagaraMeshMaterialOverride);oa.append(om);mr.set_editor_property("OverrideMaterials",oa)
    if not globals().get("NOMV"):mr.set_editor_property("MotionVectorSetting",unreal.NiagaraRendererMotionVectorSetting.DISABLE)
    em.add_renderer("MeshRenderer",mr)
def sprite_renderer(em,name):
    sr=unreal.NiagaraSpriteRendererProperties();sr.set_editor_property("Material",dmat)
    if not globals().get("NOMV"):sr.set_editor_property("MotionVectorSetting",unreal.NiagaraRendererMotionVectorSetting.DISABLE)
    em.add_renderer("SpriteRenderer",sr);log(f"{name} sprite renderer {[type(r).__name__ for r in em.get_all_renderers()]}")
def build(sc,name,src,f,dust,scale,life):
    em=sc.add_empty_emitter(name);log(f"emitter {name}")
    em.set_sim_target(unreal.NiagaraSimTarget.GPU_COMPUTE_SIM);em.set_local_space(False)
    sprite_renderer(em,name) if dust else mesh_renderer(em,name)
    s=em.find_or_add_module_script("EmitterState",args(P+"Emitter/EmitterState.EmitterState",[1,0]),SEC.EMITTER_UPDATE)
    sp(s,name+".EmitterState","Life Cycle Mode",en(E+"ENiagaraEmitterLifeCycleMode.ENiagaraEmitterLifeCycleMode","Self"))
    sp(s,name+".EmitterState","Loop Behavior",en(E+"ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions","Infinite"))
    sp(s,name+".EmitterState","Loop Duration",fl(2.0))
    s=em.find_or_add_module_script("SpawnRate",args(P+"Emitter/SpawnRate.SpawnRate",[1,0]),SEC.EMITTER_UPDATE)
    SKIP=globals().get("SKIP",set())
    M7=globals().get("MODE7")
    if M7:
        def U(n):return FU.create_script_input_linked_parameter("User."+n,IT.FLOAT)
        if src=="wake":
            spd=dyn(D+"TypeConversions/VectorLengthSafe.VectorLengthSafe",IT.FLOAT,{"Vector":FU.create_script_input_linked_parameter("Engine.Owner.Velocity",IT.VEC3)})
            spd=dyn(D+"Math/Max_Float.Max_Float",IT.FLOAT,{"A":spd,"B":U("Speed")})
            base=dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":mul(spd,fl(1.5)),"B":fl(40000.0)})
            grain=add(add(mul(base,add(fl(0.3),mul(U("Gate"),fl(0.7)))),mul(U("Thrust"),mul(U("Gate"),fl(15000.0)))),fl(300.0))
        else:grain=mul(U("WingDig"),fl(250.0))
        rate=dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":mul(grain,fl(0.25)),"B":fl(800.0)}) if dust else mul(grain,fl(f))
    elif "rate" in SKIP:rate=fl(2000.0*f)
    elif (M5 or globals().get("MODE4")) and src=="wake":
        spd=dyn(D+"TypeConversions/VectorLengthSafe.VectorLengthSafe",IT.FLOAT,{"Vector":FU.create_script_input_linked_parameter("Engine.Owner.Velocity",IT.VEC3)})
        if globals().get("MODE6"):spd=dyn(D+"Math/Max_Float.Max_Float",IT.FLOAT,{"A":spd,"B":FU.create_script_input_linked_parameter("User.Speed",IT.FLOAT)})
        rate=mul(dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":mul(spd,fl(0.5)),"B":fl(20000.0)}),fl(f))
        if M5:
            def U(n):return FU.create_script_input_linked_parameter("User."+n,IT.FLOAT)
            gate=add(fl(0.25),mul(U("Gate"),fl(0.75)))
            rate=add(mul(rate,gate),mul(U("Thrust"),mul(U("Gate"),fl(6000.0*f))))
        if globals().get("MODE6") and (f==1.0 or dust):rate=add(rate,fl(40.0 if dust else 300.0))
    elif M5 or globals().get("MODE4"):rate=mul(FU.create_script_input_linked_parameter("User.WingDig",IT.FLOAT),fl(60.0*f))
    elif globals().get("USERRATE"):rate=FU.create_script_input_linked_parameter("User.TestRate",IT.FLOAT)
    elif src=="wake":rate=add(mul(npcp("TrailSpeed"),mul(npcp("TrailPressure"),fl(20000.0*f))),mul(npcp("Thrust"),mul(npcp("TrailPressure"),fl(6000.0*f))))
    else:rate=mul(npcp("WingDig"),fl(60.0*f))
    if globals().get("MODE10"):rate=mul(rate,FU.create_script_input_linked_parameter("User.Dry",IT.FLOAT))
    if globals().get("CLOD2") and src=="dig":rate=dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":rate,"B":fl(4000.0*f)})
    sp(s,name+".SpawnRate","SpawnRate",rate)
    ip=em.find_or_add_module_script("InitializeParticle",args(P+"Spawn/Initialization/V2/InitializeParticle.InitializeParticle"),SEC.PARTICLE_SPAWN);n=name+".InitializeParticle"
    if M7 and dust:life=(4.0,7.0);scale=(800.0,2500.0)
    elif M7 and src=="dig":life=(0.8,1.8) if globals().get("CLOD2") else (2.0,4.0);scale=(0.1,0.35) if f==1.0 else scale
    if globals().get("GRAIN3") and src=="dig" and not dust and f<1.0:life=(0.6,1.2)
    sp(ip,n,"Lifetime Mode",en(E+"ENiagara_LifetimeMode.ENiagara_LifetimeMode","Random"));sp(ip,n,"Lifetime Min",fl(life[0]));sp(ip,n,"Lifetime Max",fl(life[1]))
    col=(0.45,0.33,0.20,0.25) if dust else (0.30,0.19,0.09,1.0)
    if globals().get("GRAIN3") and not dust:col=(0.50,0.34,0.18,1.0)
    if M5 and dust:col=(0.62,0.50,0.36,0.45 if M7 else 0.25)
    if globals().get("MODE8") and dust:col=(1.0,0.95,0.9,globals().get("DUSTA",0.45))
    if globals().get("V1LIKE"):col=(0.9,0.8,0.6,1.0) if not dust else (0.9,0.8,0.6,0.8)
    sp(ip,n,"Color Mode",en(E+"ENiagara_ColorInitializationMode.ENiagara_ColorInitializationMode","Direct Set"))
    sp(ip,n,"Color",dyn(D+"LinearColor/MakeLinearColorFromVectorAndFloat.MakeLinearColorFromVectorAndFloat",IT.LINEAR_COLOR,{"Vector (RGB)":vec(*col[:3]),"Float (Alpha)":fl(col[3])}))
    sp(ip,n,"Mass Mode",en(E+"ENiagara_MassInitializationMode.ENiagara_MassInitializationMode","Direct Set"));sp(ip,n,"Mass",fl(1.0))
    if dust:
        if globals().get("MODE8"):sp(ip,n,"Sprite Rotation Mode",en(E+"ENiagara_SpriteRotationMode.ENiagara_SpriteRotationMode","Random"))
        sp(ip,n,"Sprite Size Mode",en(E+"ENiagara_SizeScaleMode.ENiagara_SizeScaleMode","Random Uniform"));sp(ip,n,"Uniform Sprite Size Min",fl(scale[0]));sp(ip,n,"Uniform Sprite Size Max",fl(scale[1]))
    else:
        sp(ip,n,"Mesh Scale Mode",en(E+"ENiagara_SizeScaleMode.ENiagara_SizeScaleMode","Random Uniform"));sp(ip,n,"Mesh Uniform Scale Min",fl(scale[0]));sp(ip,n,"Mesh Uniform Scale Max",fl(scale[1]))
    if src=="dig":
        sp(ip,n,"Position Mode",en(E+"ENiagara_PositionInitializationMode.ENiagara_PositionInitializationMode","Direct Set"))
        c=FU.create_script_context(args(D+"Transforms/ConvertVectorToPosition.ConvertVectorToPosition"))
        if M5 or globals().get("MODE4"):r4=c.set_parameter("Input Position",FU.create_script_input_linked_parameter("User.WingPos",IT.VEC3));log(f"  {n}.WingPos link -> {r4}")
        else:c.set_parameter("Input Position",dyn(D+"TypeConversions/MakeVector.MakeVector",IT.VEC3,{"X":npcp("WingX"),"Y":npcp("WingY"),"Z":npcp("WingZ")}))
        sp(ip,n,"Position",FU.create_script_input_dynamic(c,IT.POSITION))
    em.find_or_add_module_script("ParticleState",args(P+"Update/Lifetime/ParticleState.ParticleState",[1,1]),SEC.PARTICLE_UPDATE)
    if src=="wake" and "shape" not in SKIP:
        sl=FU.create_script_context(args(P+"Spawn/Location/V2/ShapeLocation.ShapeLocation"));em.add_module_script("ShapeLocation",sl,SEC.PARTICLE_SPAWN);m=name+".ShapeLocation"
        sp(sl,m,"Shape Primitive",en(E+"Location/ENiagara_LocationShapes.ENiagara_LocationShapes","Ring / Disc"))
        sp(sl,m,"Ring Radius",fl(900.0));sp(sl,m,"Disc Coverage",fl(1.0));sp(sl,m,"Offset",vec(-700.0,0.0,200.0 if (M7 and dust) else 50.0))
        sp(sl,m,"Offset Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","Local"))
    av=FU.create_script_context(args(P+"Spawn/Velocity/AddVelocity.AddVelocity"));em.add_module_script("AddVelocityInCone",av,SEC.PARTICLE_SPAWN);m=name+".AddVelocity"
    sp(av,m,"Velocity Mode",en(E+"Utility/ENiagara_VelocityMode.ENiagara_VelocityMode","In Cone"))
    sp(av,m,"Cone Angle Mode",en(E+"Angles/ENiagara_AngleInput.ENiagara_AngleInput","Degrees"))
    if dust:sp(av,m,"Velocity Speed",rr(200.0,600.0) if M7 else rr(100.0,400.0));sp(av,m,"Cone Angle",fl(70.0));sp(av,m,"Cone Axis",vec(0,0,1));sp(av,m,"Rotation Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","World"))
    elif src=="wake" and globals().get("V1LIKE"):sp(av,m,"Velocity Speed",rr(500.0,1400.0));sp(av,m,"Cone Angle",fl(55.0));sp(av,m,"Cone Axis",vec(0,0,1))
    elif src=="wake" and M7:sp(av,m,"Velocity Speed",rr(1000.0,3000.0));sp(av,m,"Cone Angle",fl(30.0));sp(av,m,"Cone Axis",vec(-1.0,0.0,1.4))
    elif src=="dig" and M7:sp(av,m,"Velocity Speed",rr(1200.0,3500.0));sp(av,m,"Cone Angle",fl(75.0 if globals().get("GRAIN3") else 40.0));sp(av,m,"Cone Axis",vec(0,0,1));sp(av,m,"Rotation Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","World"))
    elif src=="wake":sp(av,m,"Velocity Speed",rr(600.0,2200.0));sp(av,m,"Cone Angle",fl(35.0));sp(av,m,"Cone Axis",vec(-1.0,0.0,1.1))
    else:sp(av,m,"Velocity Speed",rr(600.0,2000.0));sp(av,m,"Cone Angle",fl(50.0));sp(av,m,"Cone Axis",vec(0,0,1));sp(av,m,"Rotation Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","World"))
    if "inherit" not in SKIP:
        iv=FU.create_script_context(args(P+"Update/Velocity/InheritVelocity.InheritVelocity"));em.add_module_script("InheritVelocity",iv,SEC.PARTICLE_SPAWN)
        k=0.2 if dust else (0.4 if (M7 and src=="wake") else 0.3);sp(iv,name+".InheritVelocity","Inherited Velocity Amount Scale",vec(k,k,k))
    if dust:
        s=em.find_or_add_module_script("AccelerationForce",args(P+"Update/Forces/AccelerationForce.AccelerationForce"),SEC.PARTICLE_UPDATE)
        sp(s,name+".AccelerationForce","Acceleration",vec(400.0,693.0,60.0))
        s=em.find_or_add_module_script("Drag",args(P+"Update/Forces/Drag.Drag",[1,1]),SEC.PARTICLE_UPDATE);sp(s,name+".Drag","Drag",fl(2.0))
        s=em.find_or_add_module_script("ScaleSpriteSize",args(P+"Update/Size/ScaleSpriteSize.ScaleSpriteSize"),SEC.PARTICLE_UPDATE)
        g=age_lerp(1.0,3.0 if M7 else 2.5)
        sp(s,name+".ScaleSpriteSize","Scale Factor",dyn(D+"TypeConversions/Vector2DFromFloat.Vector2DFromFloat",IT.VEC2,{"Value":g},[1,0]))
        s=em.find_or_add_module_script("ScaleColor",args(P+"Update/Color/ScaleColor.ScaleColor"),SEC.PARTICLE_UPDATE)
        sp(s,name+".ScaleColor","Scale Alpha",age_lerp(1.0,0.0))
        em.find_or_add_module_script("SolveForcesAndVelocity",args(P+"Solvers/SolveForcesAndVelocity.SolveForcesAndVelocity"),SEC.PARTICLE_UPDATE)
    else:
        s=em.find_or_add_module_script("GravityForce",args(P+"Update/Forces/GravityForce.GravityForce"),SEC.PARTICLE_UPDATE);sp(s,name+".GravityForce","Gravity",vec(0,0,-980))
        s=em.find_or_add_module_script("Drag",args(P+"Update/Forces/Drag.Drag",[1,1]),SEC.PARTICLE_UPDATE);sp(s,name+".Drag","Drag",fl(0.4))
        em.find_or_add_module_script("SolveForcesAndVelocity",args(P+"Solvers/SolveForcesAndVelocity.SolveForcesAndVelocity"),SEC.PARTICLE_UPDATE)
        s=em.find_or_add_module_script("Collision",args(P+"Collision/Collision.Collision"),SEC.PARTICLE_UPDATE);c=name+".Collision"
        sp(s,c,"GPU Collision Type",en(E+"ENiagara_GPUCollisionType.ENiagara_GPUCollisionType","GPU Depth Buffer"))
        sp(s,c,"Restitution",fl(0.1));sp(s,c,"Friction",fl(0.9));sp(s,c,"Enable Rest State",bo(False))
        sp(s,c,"Radius Calculation Type",en(E+"ENiagaraCollisionRadiusOptions.ENiagaraCollisionRadiusOptions","Mesh"))
        if globals().get("WETKILL"):
            s3=em.find_or_add_module_script("ScaleMeshSize",args(P+"Update/Size/ScaleMeshSize.ScaleMeshSize"),SEC.PARTICLE_UPDATE)
            sp(s3,name+".ScaleMeshSize","Scale Factor",dyn(D+"TypeConversions/VectorFromFloat.VectorFromFloat",IT.VEC3,{"Value":FU.create_script_input_linked_parameter("User.Dry",IT.FLOAT)}))
def plume_mat():
    PN="M_CV_PlumeStreak";PP=f"{FX}/{PN}"
    if EAL.does_asset_exist(PP):log("plume material exists, reused");return EAL.load_asset(PP)
    m=AT.create_asset(PN,FX,unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("translucency_lighting_mode",unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_PER_VERTEX_DIRECTIONAL)
    pc=MEL.create_material_expression(m,unreal.MaterialExpressionParticleColor,-900,0)
    pr=MEL.create_material_expression(m,unreal.MaterialExpressionParticleRandom,-900,450)
    tc=MEL.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-900,300)
    cu=MEL.create_material_expression(m,unreal.MaterialExpressionCustom,-650,300)
    cu.set_editor_property("code","float2 p=UV*2.0-1.0;float r=R*61.0;float a=exp(-p.x*p.x*9.0);float b=saturate(1.0-p.y*p.y);b*=b;float n=sin(p.x*11.0+r)*sin(p.x*29.0+r*1.7+p.y*4.0)*0.5+0.5;float g=sin(p.y*17.0+r*2.3+p.x*6.0)*0.5+0.5;return a*b*(0.35+0.65*n)*(0.6+0.4*g);")
    cu.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT1);cu.set_editor_property("description","PlumeStreak")
    ci=unreal.CustomInput();ci.set_editor_property("input_name","UV");cj=unreal.CustomInput();cj.set_editor_property("input_name","R");cu.set_editor_property("inputs",[ci,cj])
    log(f"plume uv {MEL.connect_material_expressions(tc,'',cu,'UV')} {MEL.connect_material_expressions(pr,'',cu,'R')}")
    mu=MEL.create_material_expression(m,unreal.MaterialExpressionMultiply,-400,300)
    log(f"plume a {MEL.connect_material_expressions(cu,'',mu,'A')} {MEL.connect_material_expressions(pc,'A',mu,'B')}")
    df=MEL.create_material_expression(m,unreal.MaterialExpressionDepthFade,-200,300);df.set_editor_property("fade_distance_default",150.0)
    log(f"plume df {MEL.connect_material_expressions(mu,'',df,'Opacity')} {MEL.connect_material_property(df,'',MP.MP_OPACITY)} {MEL.connect_material_property(pc,'',MP.MP_BASE_COLOR)}")
    rc=MEL.create_material_expression(m,unreal.MaterialExpressionConstant,-400,150);rc.set_editor_property("r",1.0);MEL.connect_material_property(rc,"",MP.MP_ROUGHNESS)
    m.set_editor_property("used_with_niagara_sprites",True)
    MEL.recompile_material(m);log(f"plume material saved {EAL.save_loaded_asset(m)}");return m
def build_plume(sc,name,kind):
    em=sc.add_empty_emitter(name);log(f"emitter {name}")
    em.set_sim_target(unreal.NiagaraSimTarget.GPU_COMPUTE_SIM);em.set_local_space(False)
    if kind=="sheet":
        sr=unreal.NiagaraSpriteRendererProperties();sr.set_editor_property("Material",PMAT)
        sr.set_editor_property("alignment",unreal.NiagaraSpriteAlignment.UNALIGNED if S2 else unreal.NiagaraSpriteAlignment.VELOCITY_ALIGNED)
        sr.set_editor_property("MotionVectorSetting",unreal.NiagaraRendererMotionVectorSetting.DISABLE)
        em.add_renderer("SpriteRenderer",sr);log(f"{name} sprite renderer {[type(r).__name__ for r in em.get_all_renderers()]}")
    else:mesh_renderer(em,name)
    s=em.find_or_add_module_script("EmitterState",args(P+"Emitter/EmitterState.EmitterState",[1,0]),SEC.EMITTER_UPDATE)
    sp(s,name+".EmitterState","Life Cycle Mode",en(E+"ENiagaraEmitterLifeCycleMode.ENiagaraEmitterLifeCycleMode","Self"))
    sp(s,name+".EmitterState","Loop Behavior",en(E+"ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions","Infinite"))
    sp(s,name+".EmitterState","Loop Duration",fl(2.0))
    def U(n):return FU.create_script_input_linked_parameter("User."+n,IT.FLOAT)
    def spdx():
        v=dyn(D+"TypeConversions/VectorLengthSafe.VectorLengthSafe",IT.FLOAT,{"Vector":FU.create_script_input_linked_parameter("Engine.Owner.Velocity",IT.VEC3)})
        v=dyn(D+"Math/Max_Float.Max_Float",IT.FLOAT,{"A":v,"B":U("Speed")})
        return dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":mul(v,fl(0.00005)),"B":fl(1.5)})
    x=spdx();x2=mul(x,spdx())
    k=PLUMEK.get(kind,1.0)
    rate=mul(mul(U("WingDig"),add(fl(0.15),mul(x2,fl(2.5)))),fl(8.0*k))
    rate=dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":mul(rate,U("Dry")),"B":fl(2000.0*k)})
    s=em.find_or_add_module_script("SpawnRate",args(P+"Emitter/SpawnRate.SpawnRate",[1,0]),SEC.EMITTER_UPDATE);sp(s,name+".SpawnRate","SpawnRate",rate)
    ip=em.find_or_add_module_script("InitializeParticle",args(P+"Spawn/Initialization/V2/InitializeParticle.InitializeParticle"),SEC.PARTICLE_SPAWN);n=name+".InitializeParticle"
    life=((0.5,1.1) if S2 else (1.2,2.4)) if kind=="sheet" else ((0.7,1.5) if C2 else (2.0,3.2))
    sp(ip,n,"Lifetime Mode",en(E+"ENiagara_LifetimeMode.ENiagara_LifetimeMode","Random"));sp(ip,n,"Lifetime Min",fl(life[0]));sp(ip,n,"Lifetime Max",fl(life[1]))
    col=PLUMECOL[kind]
    sp(ip,n,"Color Mode",en(E+"ENiagara_ColorInitializationMode.ENiagara_ColorInitializationMode","Direct Set"))
    sp(ip,n,"Color",dyn(D+"LinearColor/MakeLinearColorFromVectorAndFloat.MakeLinearColorFromVectorAndFloat",IT.LINEAR_COLOR,{"Vector (RGB)":vec(*col[:3]),"Float (Alpha)":fl(col[3])}))
    sp(ip,n,"Mass Mode",en(E+"ENiagara_MassInitializationMode.ENiagara_MassInitializationMode","Direct Set"));sp(ip,n,"Mass",fl(1.0))
    if kind=="sheet":sp(ip,n,"Sprite Size Mode",en(E+"ENiagara_SizeScaleMode.ENiagara_SizeScaleMode","Random Uniform"));sp(ip,n,"Uniform Sprite Size Min",fl(50.0 if S2 else 90.0));sp(ip,n,"Uniform Sprite Size Max",fl(170.0 if S2 else 260.0))
    else:sp(ip,n,"Mesh Scale Mode",en(E+"ENiagara_SizeScaleMode.ENiagara_SizeScaleMode","Random Uniform"));sp(ip,n,"Mesh Uniform Scale Min",fl(0.03 if C2 else 0.12));sp(ip,n,"Mesh Uniform Scale Max",fl(0.32 if C2 else 0.4))
    sp(ip,n,"Position Mode",en(E+"ENiagara_PositionInitializationMode.ENiagara_PositionInitializationMode","Direct Set"))
    c=FU.create_script_context(args(D+"Transforms/ConvertVectorToPosition.ConvertVectorToPosition"))
    log(f"  {n}.WingPos link -> {c.set_parameter('Input Position',FU.create_script_input_linked_parameter('User.WingPos',IT.VEC3))}")
    sp(ip,n,"Position",FU.create_script_input_dynamic(c,IT.POSITION))
    em.find_or_add_module_script("ParticleState",args(P+"Update/Lifetime/ParticleState.ParticleState",[1,1]),SEC.PARTICLE_UPDATE)
    if globals().get("PLUMESHAPE"):
        sl=FU.create_script_context(args(P+"Spawn/Location/V2/ShapeLocation.ShapeLocation"));em.add_module_script("ShapeLocation",sl,SEC.PARTICLE_SPAWN);m=name+".ShapeLocation"
        sp(sl,m,"Shape Primitive",en(E+"Location/ENiagara_LocationShapes.ENiagara_LocationShapes","Sphere"));sp(sl,m,"Sphere Radius",fl(80.0))
    av=FU.create_script_context(args(P+"Spawn/Velocity/AddVelocity.AddVelocity"));em.add_module_script("AddVelocityInCone",av,SEC.PARTICLE_SPAWN);m=name+".AddVelocity"
    sp(av,m,"Velocity Mode",en(E+"Utility/ENiagara_VelocityMode.ENiagara_VelocityMode","In Cone"))
    sp(av,m,"Cone Angle Mode",en(E+"Angles/ENiagara_AngleInput.ENiagara_AngleInput","Degrees"))
    up=(800.0,1600.0) if kind=="sheet" else ((500.0,2600.0) if C2 else (1000.0,2000.0))
    sp(av,m,"Velocity Speed",mul(rr(*up),add(fl(0.3),mul(spdx(),fl(0.9)))))
    sp(av,m,"Cone Angle",fl(55.0 if (S2 and kind=="sheet") else (65.0 if (C2 and kind=="clod") else 38.0)));sp(av,m,"Cone Axis",vec(0,0,1));sp(av,m,"Rotation Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","World"))
    iv=FU.create_script_context(args(P+"Update/Velocity/InheritVelocity.InheritVelocity"));em.add_module_script("InheritVelocity",iv,SEC.PARTICLE_SPAWN)
    sp(iv,name+".InheritVelocity","Inherited Velocity Amount Scale",vec(0.12,0.12,0.1) if (S2 and kind=="sheet") else (vec(0.3,0.3,0.15) if (C2 and kind=="clod") else vec(0.45,0.45,0.2)))
    s=em.find_or_add_module_script("GravityForce",args(P+"Update/Forces/GravityForce.GravityForce"),SEC.PARTICLE_UPDATE);sp(s,name+".GravityForce","Gravity",vec(0,0,-980))
    s=em.find_or_add_module_script("Drag",args(P+"Update/Forces/Drag.Drag",[1,1]),SEC.PARTICLE_UPDATE);sp(s,name+".Drag","Drag",fl((2.6 if S2 else 0.7) if kind=="sheet" else (0.5 if C2 else 0.12)))
    if kind=="sheet":
        s=em.find_or_add_module_script("AccelerationForce",args(P+"Update/Forces/AccelerationForce.AccelerationForce"),SEC.PARTICLE_UPDATE)
        sp(s,name+".AccelerationForce","Acceleration",vec(200.0,346.0,0.0))
        s=em.find_or_add_module_script("ScaleSpriteSize",args(P+"Update/Size/ScaleSpriteSize.ScaleSpriteSize"),SEC.PARTICLE_UPDATE)
        sp(s,name+".ScaleSpriteSize","Scale Factor",dyn(D+"TypeConversions/Vector2DFromFloat.Vector2DFromFloat",IT.VEC2,{"Value":age_lerp(1.0,1.7 if S2 else 2.4)},[1,0]))
        s=em.find_or_add_module_script("ScaleColor",args(P+"Update/Color/ScaleColor.ScaleColor"),SEC.PARTICLE_UPDATE)
        sp(s,name+".ScaleColor","Scale Alpha",age_lerp(1.0,0.0))
    em.find_or_add_module_script("SolveForcesAndVelocity",args(P+"Solvers/SolveForcesAndVelocity.SolveForcesAndVelocity"),SEC.PARTICLE_UPDATE)
    if kind!="sheet":
        s=em.find_or_add_module_script("Collision",args(P+"Collision/Collision.Collision"),SEC.PARTICLE_UPDATE);c=name+".Collision"
        sp(s,c,"GPU Collision Type",en(E+"ENiagara_GPUCollisionType.ENiagara_GPUCollisionType","GPU Depth Buffer"))
        sp(s,c,"Restitution",fl(0.25 if C2 else 0.05));sp(s,c,"Friction",fl(0.6 if C2 else 0.9));sp(s,c,"Enable Rest State",bo(False))
        if C2:
            s2=em.find_or_add_module_script("ScaleMeshSize",args(P+"Update/Size/ScaleMeshSize.ScaleMeshSize"),SEC.PARTICLE_UPDATE)
            g2=age_lerp(1.0,0.25)
            if globals().get("WETKILL"):g2=mul(g2,FU.create_script_input_linked_parameter("User.Dry",IT.FLOAT))
            sp(s2,name+".ScaleMeshSize","Scale Factor",dyn(D+"TypeConversions/VectorFromFloat.VectorFromFloat",IT.VEC3,{"Value":g2}))
        sp(s,c,"Radius Calculation Type",en(E+"ENiagaraCollisionRadiusOptions.ENiagaraCollisionRadiusOptions","Mesh"))
PMAT=plume_mat() if globals().get("PLUME") else None
PLUMEK=globals().get("PLUMEK",{"sheet":1.0,"clod":0.04})
S2=globals().get("SHEET2",False)
C2=globals().get("CLOD2",False)
if C2:PLUMEK=dict(PLUMEK,clod=0.025)
PLUMECOL=globals().get("PLUMECOL",{"sheet":(0.58,0.44,0.29,0.6),"clod":(0.30,0.21,0.12,1.0)})
if globals().get("GRAIN3"):PLUMECOL=dict(PLUMECOL,clod=(0.50,0.35,0.19,1.0))
sc=FU.create_system_conversion_context(ns)
try:
    EMIT=globals().get("EMIT")
    def B(nm,*a):
        if EMIT is None or nm in EMIT:build(sc,nm,*a)
    B("Wake","wake",1.0,False,(0.08,0.3),(1.5,3.0))
    B("WakeClumps","wake",0.15,False,(0.4,0.8),(1.5,3.0))
    B("Dig","dig",1.0,False,(0.08,0.3),(1.5,3.0))
    B("DigClumps","dig",0.15,False,(0.12,0.45) if C2 else (0.4,0.8),(0.6,1.2) if globals().get("GRAIN3") else ((1.0,2.0) if C2 else (1.5,3.0)))
    B("WakeDust","wake",0.15,True,(300.0,800.0),(3.0,5.0))
    B("DigDust","dig",0.15,True,(300.0,800.0),(3.0,5.0))
    if globals().get("PLUME"):
        for nm,kd in (("PlumeSheet","sheet"),("PlumeClods","clod")):
            if kd in globals().get("PLUMEKINDS",("sheet","clod")):build_plume(sc,nm,kd)
    sc.finalize();log("finalized")
finally:
    sc.cleanup();del sc;unreal.SystemLibrary.collect_garbage()
ns.set_editor_property("bFixedBounds",True);ns.set_editor_property("FixedBounds",unreal.Box(unreal.Vector(-15000,-15000,-4000),unreal.Vector(15000,15000,4000)))
log(f"system saved {EAL.save_loaded_asset(ns)}")
log(f"FAILED {FAILED}")
wd()
