import os, re, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_nearedge1.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] NEAREDGE "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] NEAREDGE stop Play first");raise SystemExit
DRY=globals().get("DRY",False);FIXY=globals().get("FIXY",True);EDGE=globals().get("EDGE",True)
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
PAT=re.compile(r"(\(\s*\(?[a-z]\)?\.y\s*/[^,]*?\)\)\s*)\+\s*([0-9.eE+-]+|[A-Za-z_]\w*)\s*,\s*0\s*\)")
def fixy(line):
    if not line.lstrip().startswith("#define GS"):return line,"not GS"
    if "TVM[" in line:return line,"tv1 atlas macro (TVM), already (hx,-hy), skipped"
    if re.search(r"-\s*\(?[a-z]\)?\.y\s*/",line):return line,"-y form, half texel already right"
    m=PAT.search(line)
    if not m:return line,"GS +y form NOT RECOGNISED, left unchanged"
    h=m.group(2);new=line[:m.start()]+m.group(1)+f"+float2({h},-({h})),0)"+line[m.end():]
    return new,"fixed y half texel"
EDGECODE="""float neb=smoothstep(16500.0,17500.0,ch)*(s>150.0?1.0:0.0);
float ngx=GS(p+float2(200.0,0.0))-GS(p-float2(200.0,0.0));float ngy=GS(p+float2(0.0,200.0))-GS(p-float2(0.0,200.0));
z+=neb*(30.0+0.35*max(abs(ngx),abs(ngy)));
"""
for path in (M+"/M_CV_SandNear",M+"/M_CV_Sand",M+"/M_CV_ScrapeSim"):
    if not EAL.does_asset_exist(path):log(f"{path} missing");continue
    m=EAL.load_asset(path);ch=False
    for e in walk(m):
        if isinstance(e,unreal.MaterialExpressionCustom):
            d=str(e.get_editor_property("description"));code=str(e.get_editor_property("code"));out=[]
            for ln in code.split("\n"):
                if "Texture2DSample" in ln and ("#define" in ln or "Texture2DSampleLevel(G" in ln):log(f"{m.get_name()}.{d} SAMPLE: {ln.strip()}")
                if FIXY and ln.lstrip().startswith("#define GS"):
                    nl,why=fixy(ln);log(f"   -> {why}")
                    if nl!=ln:log(f"   new: {nl.strip()}")
                    out.append(nl)
                else:out.append(ln)
            nc="\n".join(out)
            if EDGE and d=="NearPatch":
                if "float neb=" in nc:log("NearPatch edge band already in")
                elif all(k in nc for k in ("float ch=","float z=","return float3(p,z)-WP;")):nc=nc.replace("return float3(p,z)-WP;",EDGECODE+"return float3(p,z)-WP;");log("NearPatch edge band added")
                else:log("NearPatch anchors NOT found, edge band not added. CODE:\n"+nc)
            if d in("NearPatch","NearHole"):log(f"--- {d} code ---\n{nc}\n---")
            if nc!=code:
                log(f"{m.get_name()}.{d} changed{' (dry run, not saved)' if DRY else ''}")
                if not DRY:m.modify();e.set_editor_property("code",nc);ch=True
    for e in walk(m):
        if isinstance(e,unreal.MaterialExpressionTextureObject):
            t=e.get_editor_property("texture")
            if t:log(f"{m.get_name()} texobj {t.get_path_name()} "+(f"{t.blueprint_get_size_x()}x{t.blueprint_get_size_y()}" if hasattr(t,"blueprint_get_size_x") else ""))
    if ch:MEL.recompile_material(m);log(f"{m.get_name()} saved {EAL.save_loaded_asset(m)}")
log("NEAREDGE DONE");wd()
