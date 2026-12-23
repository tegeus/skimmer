import os, unreal
EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
FX="/Game/CobraVanguard/FX"
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_plume13_mats.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] PLUME13 "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] PLUME13 stop Play first");raise SystemExit
def dup(src,dst):
    d=f"{FX}/{dst}"
    if EAL.does_asset_exist(d):log(f"{dst} exists, reused");return EAL.load_asset(d)
    m=EAL.duplicate_asset(f"{FX}/{src}",d);log(f"{dst} duplicated from {src} {m is not None}");return m
def info(m,n):
    for k in ("blend_mode","shading_model","translucency_lighting_mode","tangent_space_normal","used_with_niagara_sprites","used_with_niagara_mesh_particles"):
        try:log(f"  {n} {k} {m.get_editor_property(k)}")
        except Exception as ex:log(f"  {n} {k} ? {ex}")
g=dup("M_CV_GrainTest","M_CV_GrainSand");info(g,"grain before")
g.modify();g.set_editor_property("tangent_space_normal",False)
v=MEL.create_material_expression(g,unreal.MaterialExpressionConstant3Vector,-500,600);v.set_editor_property("constant",unreal.LinearColor(0,0,1,0))
log(f"grain flat normal {MEL.connect_material_property(v,'',MP.MP_NORMAL)}")
try:g.set_editor_property("used_with_niagara_mesh_particles",True)
except Exception as ex:log(f"mesh flag {ex}")
MEL.recompile_material(g);info(g,"grain after");log(f"grain saved {EAL.save_loaded_asset(g,False)}")
for src,dst in (("M_CV_GrainDust3","M_CV_GrainDust4"),("M_CV_PlumeStreak","M_CV_PlumeStreak2")):
    m=dup(src,dst);info(m,dst+" before");m.modify()
    try:m.set_editor_property("translucency_lighting_mode",unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL);log(f"{dst} non-directional")
    except Exception as ex:log(f"{dst} lighting mode {ex}")
    MEL.recompile_material(m);info(m,dst+" after");log(f"{dst} saved {EAL.save_loaded_asset(m,False)}")
log("PLUME13 MATS DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
