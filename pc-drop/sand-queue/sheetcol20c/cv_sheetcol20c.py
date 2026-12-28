import os,re,json,unreal
STEP=globals().get("STEP","apply");DBG=int(globals().get("DBG",0));FD0=float(globals().get("FD0",12000.0));FD1=float(globals().get("FD1",18000.0))
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
PD_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT=os.path.join(PD_,"Scripts","claude","diag_sheetcol20c.txt");L=[]
BK=os.path.join(PD_,"Scripts","claude","sheetcol20c_backup.json")
def log(m):unreal.log("[CobraVanguard] SHEETCOL20C "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def walk(m):
    seen={};st=[]
    for pn in dir(unreal.MaterialProperty):
        if not pn.startswith("MP_"):continue
        try:e=MEL.get_material_property_input_node(m,getattr(unreal.MaterialProperty,pn))
        except Exception:e=None
        if e:st.append(e)
    while st:
        e=st.pop();k=e.get_path_name()
        if k in seen:continue
        seen[k]=e
        try:
            for x in MEL.get_inputs_for_material_expression(m,e):
                if x:st.append(x)
        except Exception:pass
    return list(seen.values())
def desc(e):
    try:return f"{e.get_class().get_name()}:{e.get_editor_property('description')}"
    except Exception:return e.get_class().get_name()
def stats(m):
    try:s=MEL.get_statistics(m);log(f"stats ps {s.num_pixel_shader_instructions} vs {s.num_vertex_shader_instructions}")
    except Exception as ex:log(f"stats {ex}")
M=EAL.load_asset(R+"/Materials/M_CV_SandSheet")
if not M:log("STOP: M_CV_SandSheet not found, nothing changed");wd();raise SystemExit
for p in ("shading_model","blend_mode","translucency_lighting_mode","two_sided"):
    try:log(f"{p} {M.get_editor_property(p)}")
    except Exception as ex:log(f"{p} ? {ex}")
for pn in ("MP_BASE_COLOR","MP_EMISSIVE_COLOR","MP_SUBSURFACE_COLOR","MP_OPACITY","MP_NORMAL"):
    try:e=MEL.get_material_property_input_node(M,getattr(unreal.MaterialProperty,pn));log(f"{pn} <- {desc(e) if e else 'none'}")
    except Exception as ex:log(f"{pn} ? {ex}")
ex_=walk(M)
ns=[e for e in ex_ if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="SheetSceneLit"]
if not ns:log("STOP: SheetSceneLit not found, nothing changed");wd();raise SystemExit
n=ns[0];code=str(n.get_editor_property("code"));log("live SheetSceneLit:\n"+code)
ff=[e for e in ex_ if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="SheetFarFade"]
if not os.path.exists(BK):json.dump({"code":code},open(BK,"w"));log("backup written")
orig=json.load(open(BK))["code"]
def done(msg):
    MEL.recompile_material(M);stats(M);log(f"{msg}, saved {EAL.save_loaded_asset(M,False)}");wd();raise SystemExit
if STEP=="back":
    M.modify();n.set_editor_property("code",orig)
    if ff:
        src=[x for x in MEL.get_inputs_for_material_expression(M,ff[0]) if x]
        if src:MEL.connect_material_property(src[0],"",unreal.MaterialProperty.MP_OPACITY)
        MEL.delete_material_expression(M,ff[0]);log("far fade removed")
    done("throw20 restored to its code before sheetcol20c")
if "PreExposure" not in orig:log("NOTE: the backed-up code has no PreExposure division")
base=re.sub(r"/max\(View\.PreExposure,1e-6\)","",orig)
if STEP=="dbg":
    if DBG==1:
        mk=re.search(r"ALB\*0\.62\*\(([0-9.]+)\+",orig);KS=mk.group(1) if mk else "1.0"
        nc=f"return float3(0.60,0.42,0.26)*{KS};//DBG1 flat mid-tan, physical units\n"
    elif DBG==2:nc="return SC;//DBG2 raw scene colour behind, no PreExposure division\n"
    elif DBG==3:nc="return SC/max(View.PreExposure,1e-6);//DBG3 scene colour divided by PreExposure (as live)\n"
    elif DBG==4:nc="return float3(1,1,1)*View.PreExposure*0.1;//DBG4 PreExposure x0.1 as grey\n"
    else:log("STOP: DBG must be 1 to 4");wd();raise SystemExit
    M.modify();n.set_editor_property("code",nc);done(f"debug {DBG} applied")
nc=base.replace("//COLCAP20B","//COLCAP20C")
M.modify();n.set_editor_property("code",nc)
if not ff:
    op=MEL.get_material_property_input_node(M,unreal.MaterialProperty.MP_OPACITY)
    if op is None:log("STOP: opacity has no input, colour changed but no fade");done("colour only")
    f=MEL.create_material_expression(M,unreal.MaterialExpressionCustom,-300,500)
    f.set_editor_property("description","SheetFarFade");f.set_editor_property("output_type",unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins=[]
    for nm in ("A","WP","CPOS"):
        ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);ins.append(ci)
    f.set_editor_property("inputs",ins)
    wp=MEL.create_material_expression(M,unreal.MaterialExpressionWorldPosition,-600,560);cp=MEL.create_material_expression(M,unreal.MaterialExpressionCameraPositionWS,-600,620)
    log(f"fade wires {MEL.connect_material_expressions(op,'',f,'A')} {MEL.connect_material_expressions(wp,'',f,'WP')} {MEL.connect_material_expressions(cp,'',f,'CPOS')} {MEL.connect_material_property(f,'',unreal.MaterialProperty.MP_OPACITY)}")
    ff=[f]
ff[0].set_editor_property("code",f"return A*saturate(({FD1:.1f}-length(WP-CPOS))/{FD1-FD0:.1f});")
done(f"throw20 colour without the second PreExposure division, far fade {FD0/100:.0f}-{FD1/100:.0f} m")
