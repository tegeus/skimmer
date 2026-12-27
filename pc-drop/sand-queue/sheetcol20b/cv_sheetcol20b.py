import os,re,json,unreal
STEP=globals().get("STEP","apply");CAP=globals().get("CAP",1.05);LG=globals().get("LG",1.0);TA=globals().get("TA",1.05);TB=globals().get("TB",0.72);SHD=globals().get("SHD",0.72);SKK=globals().get("SKK",0.8)
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
PD_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT=os.path.join(PD_,"Scripts","claude","diag_sheetcol20b.txt");L=[]
BK=os.path.join(PD_,"Scripts","claude","sheetcol20b_backup.json")
def log(m):unreal.log("[CobraVanguard] SHEETCOL20B "+str(m));L.append(str(m))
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
def stats(m):
    try:s=MEL.get_statistics(m);log(f"stats ps {s.num_pixel_shader_instructions} vs {s.num_vertex_shader_instructions}")
    except Exception as ex:log(f"stats {ex}")
M=EAL.load_asset(R+"/Materials/M_CV_SandSheet")
ns=[e for e in walk(M) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="SheetSceneLit"] if M else []
log(f"STEP {STEP} CAP {CAP} LG {LG} TA {TA} TB {TB} SHD {SHD} SKK {SKK}")
if not ns:log("STOP: SheetSceneLit not found in M_CV_SandSheet, nothing changed");wd();raise SystemExit
n=ns[0];code=str(n.get_editor_property("code"))
if STEP=="back":
    if os.path.exists(BK):
        M.modify();n.set_editor_property("code",json.load(open(BK))["code"]);MEL.recompile_material(M);stats(M);log(f"throw20 colour restored, saved {EAL.save_loaded_asset(M,False)}")
    else:log("no backup, nothing changed")
    wd();raise SystemExit
orig=json.load(open(BK))["code"] if os.path.exists(BK) else code
if "COLCAP20B" not in code and not os.path.exists(BK):json.dump({"code":code},open(BK,"w"));log("backup written")
ml=re.search(r"dot\(CV,(float3\([-0-9.]+,[-0-9.]+,[-0-9.]+\))\)",orig);mk=re.search(r"ALB\*0\.62\*\(([0-9.]+)\+([0-9.]+)\*fs\)",orig)
if not ml or not mk:log("STOP: could not read sun constants from the old code, nothing changed");wd();raise SystemExit
LS=ml.group(1);KS=mk.group(1);K1=mk.group(2);pre="/max(View.PreExposure,1e-6)" if "PreExposure" in orig else ""
nc=(f"float3 sc=SC{pre};\n"
    "float sky=saturate(((SC.b-SC.r)/max(dot(SC,float3(0.3,0.59,0.11)),1e-6)-0.05)*3.0);\n"
    f"float sh=lerp({SHD:.4f},1.0,saturate(0.5+0.5*dot(CV,{LS})));\n"
    f"float k=lerp({TA:.4f},{TB:.4f},saturate(TX*1.5));\n"
    f"float3 g=sc*min({LG:.4f}*k*sh,{CAP:.4f});\n"
    f"float fs=pow(saturate(-dot(CV,{LS})),3.0);\n"
    f"float3 sk=ALB*0.62*({KS}+{K1}*fs)*{SKK:.4f}*k*sh;\n"
    "return lerp(g,sk,sky);//COLCAP20B\n")
M.modify();n.set_editor_property("code",nc);MEL.recompile_material(M);stats(M)
log(f"throw20 colour capped at {CAP} x ground, saved {EAL.save_loaded_asset(M,False)}");wd()
