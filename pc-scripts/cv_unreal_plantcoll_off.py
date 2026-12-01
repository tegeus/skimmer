import os,unreal
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;BEL=unreal.BlueprintEditorLibrary
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
L=[]
def log(m):unreal.log("[CobraVanguard] PERF "+str(m));L.append(str(m))
if ues.get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first, then run this script again");raise SystemExit
def assoc(h):
    d=SDL.get_data(h);return SDL.get_associated_object(d) if hasattr(SDL,"get_associated_object") else SDL.get_object(d)
CH=unreal.CollisionChannel
def kind(nm):
    if nm.startswith("PalmTree_"):return CH.ECC_DESTRUCTIBLE
    if nm.startswith(("Flora_Scrub","Flora_Tamarisk","Flora_Acacia")):return CH.ECC_PHYSICS_BODY
    if nm.startswith(("ScanRock_big_","ScanRock_big2_")):return CH.ECC_VEHICLE
    return None
def setc(c,ch,on):
    try:
        if not on:c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);c.set_collision_profile_name("NoCollision");return
        c.set_collision_profile_name("Custom");c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
        c.set_collision_object_type(ch);c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
        c.set_collision_response_to_channel(ch,unreal.CollisionResponseType.ECR_BLOCK)
    except Exception as e:log(f"coll {c.get_name()} {e}")
def run(on):
    tile=EAL.load_asset(R+"/Blueprints/BP_CV_DuneTile");stats={}
    for h in SS.k2_gather_subobject_data_for_blueprint(tile):
        c=assoc(h)
        if not isinstance(c,unreal.InstancedStaticMeshComponent):continue
        nm=c.get_name().replace("_GEN_VARIABLE","");ch=kind(nm)
        n=c.get_instance_count()
        stats[nm]=(n,str(c.get_collision_enabled()).split(".")[-1])
        if ch is not None:setc(c,ch,on)
    BEL.compile_blueprint(tile);EAL.save_loaded_asset(tile)
    world=ues.get_editor_world();nt=0;tot=0
    for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor):
        if not a.get_class().get_name().startswith("BP_CV_DuneTile"):continue
        nt+=1
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            nm=c.get_name();ch=kind(nm);tot+=c.get_instance_count()
            if ch is not None:a.modify();c.modify();setc(c,ch,on)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    for k,v in sorted(stats.items()):log(f"{k} instances {v[0]} collision before {v[1]}")
    log(f"tiles in level {nt}, instances in all tiles {tot}")
    try:
        p=os.path.join(unreal.Paths.project_saved_dir(),"diag_perf.txt");open(p,"w").write("\n".join(L))
    except Exception as e:log(f"diag {e}")
    log("PLANT COLLISION "+("ON" if on else "OFF")+" DONE")
run(False)
