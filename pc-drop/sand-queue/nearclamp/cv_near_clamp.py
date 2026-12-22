import os, unreal
M="/Game/CobraVanguard/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_nearclamp.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] NEARCLAMP "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] NEARCLAMP stop Play first");raise SystemExit
NM=EAL.load_asset(M+"/M_CV_SandNear")
for k in ("max_world_position_offset_displacement","always_evaluate_world_position_offset","two_sided","used_with_nanite"):
    try:log(f"before {k} {NM.get_editor_property(k)}")
    except Exception as e:log(f"before {k} ? {e}")
v=2600.0 if STEP=="restore" else 0.0
NM.modify();NM.set_editor_property("max_world_position_offset_displacement",v)
MEL.recompile_material(NM);log(f"after max_world_position_offset_displacement {NM.get_editor_property('max_world_position_offset_displacement')} saved {EAL.save_loaded_asset(NM)}")
SM=EAL.load_asset("/Game/CobraVanguard/Meshes/SM_CV_SandNear") or next((EAL.load_asset(a) for a in EAL.list_assets("/Game/CobraVanguard",True,False) if a.split(".")[-1]=="SM_CV_SandNear"),None)
if SM:
    for k in ("positive_bounds_extension","negative_bounds_extension"):log(f"mesh {k} {SM.get_editor_property(k)}")
    try:log(f"mesh nanite {SM.get_editor_property('nanite_settings').get_editor_property('enabled')}")
    except Exception as e:log(f"mesh nanite ? {e}")
else:log("mesh SM_CV_SandNear not found")
log(f"NEARCLAMP {STEP.upper()} DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
