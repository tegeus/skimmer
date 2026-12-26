import os, unreal
R="/Game/CobraVanguard";FX=R+"/FX";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;FU=unreal.FXConverterUtilitiesLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();SEC=unreal.ScriptExecutionCategory;IT=unreal.NiagaraScriptInputType;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude",globals().get("LOGNAME","walltest.txt"))
L=[];FAILED=[]
def log(m):unreal.log("[CobraVanguard] WALLTEST "+str(m));L.append(str(m))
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
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
MN="M_CV_DbgSprite";MPATH=f"{FX}/{MN}"
if EAL.does_asset_exist(MPATH):dbm=EAL.load_asset(MPATH);log("dbg material reused")
else:
    dbm=AT.create_asset(MN,FX,unreal.Material,unreal.MaterialFactoryNew())
    dbm.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
    pc=MEL.create_material_expression(dbm,unreal.MaterialExpressionParticleColor,-400,0)
    log(f"dbg emissive {MEL.connect_material_property(pc,'',MP.MP_EMISSIVE_COLOR)}")
    dbm.set_editor_property("used_with_niagara_sprites",True)
    MEL.recompile_material(dbm);log(f"dbg material saved {EAL.save_loaded_asset(dbm)}")
NN=globals().get("NN","NS_CV_WallTest")
if EAL.does_asset_exist(f"{FX}/{NN}"):log(f"{NN} exists: delete it in the content browser first (not in use) or set NN");wd();raise SystemExit
ns=AT.create_asset(NN,FX,unreal.NiagaraSystem,unreal.NiagaraSystemFactoryNew());log(f"system {ns.get_path_name()}")
def U(n):return FU.create_script_input_linked_parameter("User."+n,IT.FLOAT)
def fade():
    v=dyn(D+"TypeConversions/VectorLengthSafe.VectorLengthSafe",IT.FLOAT,{"Vector":FU.create_script_input_linked_parameter("Engine.Owner.Velocity",IT.VEC3)})
    v=dyn(D+"Math/Max_Float.Max_Float",IT.FLOAT,{"A":v,"B":U("Speed")})
    f=add(mul(v,fl(1.0/14000.0)),fl(-6000.0/14000.0))
    f=dyn(D+"Math/Min_Float.Min_Float",IT.FLOAT,{"A":f,"B":fl(1.0)})
    return dyn(D+"Math/Max_Float.Max_Float",IT.FLOAT,{"A":f,"B":fl(0.0)})
def addvel(em,name,mode,v=None,spd=None):
    av=FU.create_script_context(args(P+"Spawn/Velocity/AddVelocity.AddVelocity"));em.add_module_script("AddVelocityInCone",av,SEC.PARTICLE_SPAWN);m=name+".AddVelocity"
    if mode=="lin":
        sp(av,m,"Velocity Mode",en(E+"Utility/ENiagara_VelocityMode.ENiagara_VelocityMode","Linear"));sp(av,m,"Velocity",vec(*v))
    else:
        sp(av,m,"Velocity Mode",en(E+"Utility/ENiagara_VelocityMode.ENiagara_VelocityMode","In Cone"))
        sp(av,m,"Cone Angle Mode",en(E+"Angles/ENiagara_AngleInput.ENiagara_AngleInput","Degrees"))
        sp(av,m,"Velocity Speed",spd);sp(av,m,"Cone Angle",fl(22.0));sp(av,m,"Cone Axis",vec(0,0,1));sp(av,m,"Rotation Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","World"))
def emit(sc,name,rgb,y,vel=None,acc=None,grav=None,drag=None,grow=None,size=400.0,life=(2.5,3.0),rate=None,wing=False,addvel_first=False):
    em=sc.add_empty_emitter(name);log(f"emitter {name} colour {rgb} y {y} vel {vel} acc {acc} grav {grav} drag {drag} grow {grow} size {size} wing {wing} first {addvel_first}")
    em.set_sim_target(unreal.NiagaraSimTarget.GPU_COMPUTE_SIM);em.set_local_space(False)
    sr=unreal.NiagaraSpriteRendererProperties();sr.set_editor_property("Material",dbm);sr.set_editor_property("MotionVectorSetting",unreal.NiagaraRendererMotionVectorSetting.DISABLE);em.add_renderer("SpriteRenderer",sr)
    s=em.find_or_add_module_script("EmitterState",args(P+"Emitter/EmitterState.EmitterState",[1,0]),SEC.EMITTER_UPDATE)
    sp(s,name+".EmitterState","Life Cycle Mode",en(E+"ENiagaraEmitterLifeCycleMode.ENiagaraEmitterLifeCycleMode","Self"))
    sp(s,name+".EmitterState","Loop Behavior",en(E+"ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions","Infinite"))
    sp(s,name+".EmitterState","Loop Duration",fl(2.0))
    s=em.find_or_add_module_script("SpawnRate",args(P+"Emitter/SpawnRate.SpawnRate",[1,0]),SEC.EMITTER_UPDATE);sp(s,name+".SpawnRate","SpawnRate",rate if rate is not None else fl(20.0))
    if addvel_first:addvel(em,name,*vel)
    ip=em.find_or_add_module_script("InitializeParticle",args(P+"Spawn/Initialization/V2/InitializeParticle.InitializeParticle"),SEC.PARTICLE_SPAWN);n=name+".InitializeParticle"
    sp(ip,n,"Lifetime Mode",en(E+"ENiagara_LifetimeMode.ENiagara_LifetimeMode","Random"));sp(ip,n,"Lifetime Min",fl(life[0]));sp(ip,n,"Lifetime Max",fl(life[1]))
    sp(ip,n,"Color Mode",en(E+"ENiagara_ColorInitializationMode.ENiagara_ColorInitializationMode","Direct Set"))
    sp(ip,n,"Color",dyn(D+"LinearColor/MakeLinearColorFromVectorAndFloat.MakeLinearColorFromVectorAndFloat",IT.LINEAR_COLOR,{"Vector (RGB)":vec(*rgb),"Float (Alpha)":fl(1.0)}))
    sp(ip,n,"Mass Mode",en(E+"ENiagara_MassInitializationMode.ENiagara_MassInitializationMode","Direct Set"));sp(ip,n,"Mass",fl(1.0))
    sp(ip,n,"Sprite Size Mode",en(E+"ENiagara_SizeScaleMode.ENiagara_SizeScaleMode","Random Uniform"));sp(ip,n,"Uniform Sprite Size Min",fl(size));sp(ip,n,"Uniform Sprite Size Max",fl(size))
    if wing:
        sp(ip,n,"Position Mode",en(E+"ENiagara_PositionInitializationMode.ENiagara_PositionInitializationMode","Direct Set"))
        c=FU.create_script_context(args(D+"Transforms/ConvertVectorToPosition.ConvertVectorToPosition"))
        log(f"  {n}.WingPos link -> {c.set_parameter('Input Position',FU.create_script_input_linked_parameter('User.WingPos',IT.VEC3))}")
        sp(ip,n,"Position",FU.create_script_input_dynamic(c,IT.POSITION))
    em.find_or_add_module_script("ParticleState",args(P+"Update/Lifetime/ParticleState.ParticleState",[1,1]),SEC.PARTICLE_UPDATE)
    if not wing:
        sl=FU.create_script_context(args(P+"Spawn/Location/V2/ShapeLocation.ShapeLocation"));em.add_module_script("ShapeLocation",sl,SEC.PARTICLE_SPAWN);m=name+".ShapeLocation"
        sp(sl,m,"Shape Primitive",en(E+"Location/ENiagara_LocationShapes.ENiagara_LocationShapes","Ring / Disc"))
        sp(sl,m,"Ring Radius",fl(1.0));sp(sl,m,"Disc Coverage",fl(1.0));sp(sl,m,"Offset",vec(0.0,y,300.0))
        sp(sl,m,"Offset Coordinate Space",en(E+"ENiagaraCoordinateSpace.ENiagaraCoordinateSpace","Local"))
    if vel and not addvel_first:addvel(em,name,*vel)
    if acc:s=em.find_or_add_module_script("AccelerationForce",args(P+"Update/Forces/AccelerationForce.AccelerationForce"),SEC.PARTICLE_UPDATE);sp(s,name+".AccelerationForce","Acceleration",vec(*acc))
    if grav:s=em.find_or_add_module_script("GravityForce",args(P+"Update/Forces/GravityForce.GravityForce"),SEC.PARTICLE_UPDATE);sp(s,name+".GravityForce","Gravity",vec(0,0,grav))
    if drag:s=em.find_or_add_module_script("Drag",args(P+"Update/Forces/Drag.Drag",[1,1]),SEC.PARTICLE_UPDATE);sp(s,name+".Drag","Drag",fl(drag))
    if grow:
        s=em.find_or_add_module_script("ScaleSpriteSize",args(P+"Update/Size/ScaleSpriteSize.ScaleSpriteSize"),SEC.PARTICLE_UPDATE)
        sp(s,name+".ScaleSpriteSize","Scale Factor",dyn(D+"TypeConversions/Vector2DFromFloat.Vector2DFromFloat",IT.VEC2,{"Value":age_lerp(*grow)},[1,0]))
    if vel or acc or grav or drag:em.find_or_add_module_script("SolveForcesAndVelocity",args(P+"Solvers/SolveForcesAndVelocity.SolveForcesAndVelocity"),SEC.PARTICLE_UPDATE)
    log(f"  {name} modules {[str(x) for x in em.get_all_modules()] if hasattr(em,'get_all_modules') else 'n/a'}")
sc=FU.create_system_conversion_context(ns)
try:
    emit(sc,"V0_white_static",(1,1,1),-2400)
    emit(sc,"V1_red_addvel_linear",(1,0,0),-1800,vel=("lin",(0,0,1500)))
    emit(sc,"V2_green_addvel_cone",(0,1,0),-1200,vel=("cone",None,fl(1500.0)))
    emit(sc,"V3_blue_accel",(0,0,1),-600,acc=(0,0,1000))
    emit(sc,"V4_yellow_addvel_first",(1,1,0),0,vel=("lin",(0,0,1500)),addvel_first=True)
    emit(sc,"V5_cyan_accel_grow",(0,1,1),600,acc=(0,0,1000),grow=(1.0,4.0))
    emit(sc,"V6_magenta_size1500",(1,0,1),1200,acc=(0,0,1000),size=1500.0)
    emit(sc,"V7_orange_fade",(1,0.5,0),1800,acc=(0,0,1000),rate=mul(fade(),fl(40.0)))
    emit(sc,"V8_tan_wallcone",(0.8,0.65,0.45),0,vel=("cone",None,rr(2000.0,3400.0)),grav=-980,drag=0.8,grow=(0.6,3.0),size=700.0,life=(1.0,1.6),rate=fl(40.0),wing=True)
    emit(sc,"V9_brown_wallaccel",(0.45,0.3,0.15),0,acc=(0,0,1500),drag=1.5,grow=(0.6,3.0),size=700.0,life=(1.0,1.6),rate=fl(40.0),wing=True)
    sc.finalize();log("finalized")
finally:
    sc.cleanup();del sc;unreal.SystemLibrary.collect_garbage()
ns.set_editor_property("bFixedBounds",True);ns.set_editor_property("FixedBounds",unreal.Box(unreal.Vector(-15000,-15000,-4000),unreal.Vector(15000,15000,8000)))
log(f"system saved {EAL.save_loaded_asset(ns)}")
try:
    t=unreal.AssetExportTask();t.object=ns;t.filename=OUT.replace(".txt","_export.t3d");t.automated=True;t.prompt=False;t.replace_identical=True
    log(f"t3d export {unreal.Exporter.run_asset_export_task(t)} -> {t.filename}")
    if os.path.exists(t.filename):
        x=open(t.filename,encoding="utf-8",errors="ignore").read()
        for k in ("Velocity Speed","Velocity Mode","Acceleration","Uniform Sprite Size","Scale Factor","SolveForcesAndVelocity","AddVelocity","1500","Linear","In Cone"):log(f"  t3d count {k!r}: {x.count(k)}")
except Exception as ex:log(f"t3d export failed {ex}")
log(f"FAILED {FAILED}")
wd()
