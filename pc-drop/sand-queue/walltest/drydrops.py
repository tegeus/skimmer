import os, unreal
STEP=globals().get("STEP","apply")
EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_drydrops.txt");L=[]
def log(m):unreal.log("[CobraVanguard] DRYDROPS "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
m=EAL.load_asset("/Game/CobraVanguard/Materials/M_CV_SprayDrops") or EAL.load_asset("/Game/CobraVanguard/M_CV_SprayDrops")
if m is None:
    for p in EAL.list_assets("/Game/CobraVanguard",True,False):
        if p.split(".")[-1]=="M_CV_SprayDrops":m=EAL.load_asset(p);break
log(f"material {m.get_path_name() if m else None}")
mpc=EAL.load_asset("/Game/CobraVanguard/MPC_CV") or [EAL.load_asset(p) for p in EAL.list_assets("/Game/CobraVanguard",True,False) if p.split(".")[-1]=="MPC_CV"][0]
gate=[e for e in MEL.get_material_expressions(m) if isinstance(e,unreal.MaterialExpressionMultiply) and e.get_editor_property("desc")=="DryGate"] if hasattr(MEL,"get_material_expressions") else []
src=MEL.get_material_property_input_node(m,MP.MP_OPACITY);log(f"opacity source {src.get_name() if src else None} desc {src.get_editor_property('desc') if src else ''}")
if STEP=="dump":
    for e in (MEL.get_material_expressions(m) if hasattr(MEL,"get_material_expressions") else []):
        if isinstance(e,unreal.MaterialExpressionCustom):log(f"--- {e.get_editor_property('description')}\n{e.get_editor_property('code')}")
elif STEP=="apply":
    if src is not None and src.get_editor_property("desc")=="DryGate":log("already applied")
    else:
        so=MEL.get_material_property_input_node_output_name(m,MP.MP_OPACITY) if hasattr(MEL,"get_material_property_input_node_output_name") else ""
        p=MEL.create_material_expression(m,unreal.MaterialExpressionCollectionParameter,-600,900);p.set_editor_property("collection",mpc);p.set_editor_property("parameter_name","SandDry")
        om=MEL.create_material_expression(m,unreal.MaterialExpressionOneMinus,-450,900)
        mu=MEL.create_material_expression(m,unreal.MaterialExpressionMultiply,-300,800);mu.set_editor_property("desc","DryGate")
        log(f"wire {MEL.connect_material_expressions(p,'',om,'')} {MEL.connect_material_expressions(src,so or '',mu,'A')} {MEL.connect_material_expressions(om,'',mu,'B')} {MEL.connect_material_property(mu,'',MP.MP_OPACITY)}")
        MEL.recompile_material(m);m.modify();log(f"saved {EAL.save_loaded_asset(m)}")
elif STEP=="restore":
    if src is not None and src.get_editor_property("desc")=="DryGate":
        inner=MEL.get_inputs_for_material_expression(m,src)[0];log(f"restore to {inner.get_name()} {MEL.connect_material_property(inner,'',MP.MP_OPACITY)}")
        MEL.recompile_material(m);m.modify();log(f"saved {EAL.save_loaded_asset(m)}")
    else:log("nothing to restore")
open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
