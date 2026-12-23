import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_wisplines.txt")
STEP=globals().get("STEP","fix")
L=[]
def log(m):unreal.log("[CobraVanguard] WISPLINES "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] WISPLINES stop Play first");raise SystemExit
def comps(f):
    bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard");SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary;n=0
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is not None and o.get_name().replace("_GEN_VARIABLE","").startswith("Wisp_"):f(o);n+=1
    unreal.BlueprintEditorLibrary.compile_blueprint(bp);bp.modify();log(f"bp parts {n} saved {EAL.save_loaded_asset(bp,False)}")
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();k=0
    for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
        if a.get_class().get_name().startswith("BP_CobraVanguard"):
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if c.get_name().startswith("Wisp_"):f(c);k+=1
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level();log(f"level parts {k}")
def shadow(v):
    def f(o):o.set_editor_property("cast_shadow",v)
    comps(f);log(f"cast_shadow {v}")
def vis(v):
    def f(o):o.set_editor_property("visible",v)
    comps(f);log(f"visible {v}")
FADE=("return bu*gd*","float fd2=1.0-smoothstep(1200.0,3500.0,distance(q,r==0?a0:b0));\nreturn fd2*bu*gd*")
def fade(on):
    m=EAL.load_asset(M+"/M_CV_Wisp6");n=MEL.get_material_property_input_node(m,MP.MP_OPACITY);code=str(n.get_editor_property("code"))
    a,b=FADE if on else (FADE[1],FADE[0])
    if a in code:m.modify();n.set_editor_property("code",code.replace(a,b));MEL.recompile_material(m);log(f"fade {on} saved {EAL.save_loaded_asset(m)}")
    else:log(f"fade {on}: anchor NOT FOUND (already applied, or wispsoft not in)")
if STEP=="hide":vis(False)
elif STEP=="show":vis(True)
elif STEP=="noshadow":shadow(False)
elif STEP=="shadow":shadow(True)
elif STEP=="fix":vis(True);shadow(False);fade(True)
elif STEP=="restore":shadow(True);fade(False)
log(f"WISPLINES {STEP.upper()} DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
