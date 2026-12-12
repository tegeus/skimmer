import unreal
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] PLUME7 stop Play first");raise SystemExit
m=EAL.load_asset(R+"/Materials/MPC_CV");a=list(m.get_editor_property("scalar_parameters"))
for nm,dv in globals().get("ADD",{"OldSpray":0.0}).items():
    if any(str(p.get_editor_property("parameter_name"))==nm for p in a):unreal.log(f"[CobraVanguard] PLUME7 mpc {nm} exists");continue
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",nm);p.set_editor_property("default_value",dv);a.append(p)
m.modify();m.set_editor_property("scalar_parameters",a);unreal.log(f"[CobraVanguard] PLUME7 mpc saved {EAL.save_loaded_asset(m)} count {len(a)}")
