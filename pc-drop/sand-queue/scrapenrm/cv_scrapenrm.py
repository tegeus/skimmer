import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_scrapenrm.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SCRAPENRM "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SCRAPENRM stop Play first");raise SystemExit
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p}: {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():ts(e,a,b)
    return e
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
def cinputs(m,e):
    nms=[str(c.get_editor_property("input_name")) for c in e.get_editor_property("inputs")]
    return dict(zip(nms,MEL.get_inputs_for_material_expression(m,e)))
mpc=EAL.load_asset(M+"/MPC_CV")
pn={str(p.get_editor_property("parameter_name")):float(p.get_editor_property("default_value")) for p in mpc.get_editor_property("scalar_parameters")}
for k in ("ScrapeOn","GrooveOn","ShipVX","ShipVY","Thrust","TrailYaw","TrailPressure","WingX","WingY","WingDig","SandDry","WingZ","WingSX","WingFX","WingUZ","SimCX","SimV","OldSpray","OldPlumes","NearDepth"):log(f"mpc {k} {'default '+str(pn[k]) if k in pn else 'MISSING'}")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
def set_mpc(name,val):
    a=list(mpc.get_editor_property("scalar_parameters"))
    for p in a:
        if str(p.get_editor_property("parameter_name"))==name:p.set_editor_property("default_value",val)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc {name}={val} saved {EAL.save_loaded_asset(mpc)}")
def add_mpc(name,val=0.0):
    a=list(mpc.get_editor_property("scalar_parameters"))
    if any(str(p.get_editor_property("parameter_name"))==name for p in a):log(f"mpc {name} exists");return
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",name);p.set_editor_property("default_value",val);a.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc +{name} saved {EAL.save_loaded_asset(mpc)}")

NR=[('float2 q=WP.xy;\n', '#define SNH(c) frac(sin(dot(c,float2(127.1,311.7)))*43758.5453)\n#define SNV(p) lerp(lerp(SNH(floor(p)),SNH(floor(p)+float2(1,0)),smoothstep(0.0,1.0,frac(p).x)),lerp(SNH(floor(p)+float2(0,1)),SNH(floor(p)+float2(1,1)),smoothstep(0.0,1.0,frac(p).x)),smoothstep(0.0,1.0,frac(p).y))\nfloat2 q=WP.xy;\n'), ('m=lerp(smoothstep(0.0,0.45,tk.r),m,wsim);float kr=1.0+1.5*m;', 'm=lerp(smoothstep(0.0,0.45,tk.r),m,wsim);float sd0=SD(q).r*inn;float dpt=saturate(-sd0/60.0);float kr=(1.0+0.6*m)*(0.55+0.9*SNV(q/900.0+float2(2.2,8.4)))*(1.0+1.2*dpt);float chn=saturate(max(m,abs(sd0)/40.0))*wsim;float2 o1=float2(1.7,4.1);float2 o2=float2(6.3,0.9);float2 dn=float2(SNV((q+float2(15,0))/60.0+o1)-SNV((q-float2(15,0))/60.0+o1),SNV((q+float2(0,15))/60.0+o1)-SNV((q-float2(0,15))/60.0+o1))*0.2+float2(SNV((q+float2(55,0))/220.0+o2)-SNV((q-float2(55,0))/220.0+o2),SNV((q+float2(0,55))/220.0+o2)-SNV((q-float2(0,55))/220.0+o2))*0.28;gx+=dn.x*chn/kr;gy+=dn.y*chn/kr;')]
TR=[('lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.35*wsim)', 'lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.6*wsim)')]
PNR=[("*","return normalize(Nn);")]
PCR=[("*","return C;")]
import json
BK=os.path.join(os.path.dirname(OUT),"scrapenrm_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
SM=EAL.load_asset(M+"/M_CV_ScrapeSim");
SN=EAL.load_asset(M+"/M_CV_SandNear")
T=[(SN,"ScrapeNormal",NR),(SN,"ScrapeTint",TR)]
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d,_ in T:
        e=cfind(m,d);k=m.get_name()+"."+d
        if e and k in b:m.modify();e.set_editor_property("code",b[k]);MEL.recompile_material(m);stats(m,d);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    log("SCRAPENRM RESTORE DONE");wd();raise SystemExit
nodes={(m.get_name(),d):cfind(m,d) for m,d,_ in T}
log("found "+" ".join(f"{k[0]}.{k[1]} {e is not None}" for k,e in nodes.items()))
if not os.path.exists(BK):json.dump({k[0]+"."+k[1]:str(e.get_editor_property("code")) for k,e in nodes.items() if e},open(BK,"w"));log("backup written")
allok=True
for m,d,R in T:
    e=nodes[(m.get_name(),d)]
    if e is None:allok=False;continue
    c=str(e.get_editor_property("code"));n=0
    for a,b in R:
        if a=='*':c=b;n+=1;continue
        if b in c and a not in c:n+=1;continue
        if c.count(a)!=1:log(f"{d}: line NOT FOUND: {a[:70]}");allok=False;continue
        c=c.replace(a,b);n+=1
    m.modify();e.set_editor_property("code",c);MEL.recompile_material(m);stats(m,d);log(f"{d}: {n}/{len(R)} edits, saved {EAL.save_loaded_asset(m)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for n_ in ("RT_CV_Scrape0","RT_CV_Scrape1","RT_CV_Track0","RT_CV_Track1","RT_CV_SandTrail"):
    rt=EAL.load_asset(M+"/"+n_)
    if rt:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
log("RTs cleared");log("SCRAPENRM APPLY DONE" if allok else "SCRAPENRM PARTIAL - send me the log");wd()
