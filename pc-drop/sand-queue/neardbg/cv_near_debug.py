import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_neardbg.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] NEARDBG "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] NEARDBG stop Play first");raise SystemExit
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p}: {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():ts(e,a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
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
def outname(m,p):
    try:return str(MEL.get_material_property_input_node_output_name(m,p) or "")
    except Exception:return ""
mpc=EAL.load_asset(M+"/MPC_CV")
a=list(mpc.get_editor_property("scalar_parameters"))
if not any(str(p.get_editor_property("parameter_name"))=="NearDbg" for p in a):
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name","NearDbg");p.set_editor_property("default_value",0.0);a.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc NearDbg added saved {EAL.save_loaded_asset(mpc)}")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
NM=EAL.load_asset(M+"/M_CV_SandNear");SM=EAL.load_asset(M+"/M_CV_Sand")
cn={str(e.get_editor_property("description")):e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionCustom)}
np_=cn.get("NearPatch");code=str(np_.get_editor_property("code"));log("--- NearPatch ---\n"+code+"\n---")
GSL=[l for l in code.splitlines() if l.startswith("#define GS(")][0];log(f"GS line {GSL}")
nms=[str(c.get_editor_property("input_name")) for c in np_.get_editor_property("inputs")]
GT=dict(zip(nms,MEL.get_inputs_for_material_expression(NM,np_))).get("G").get_editor_property("texture");log(f"ground tex {GT.get_path_name()}")
for e in walk(SM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="NearHole":log("--- NearHole ---\n"+str(e.get_editor_property("code"))+"\n---")
BAND="""float neb=smoothstep(16500.0,17500.0,ch)*(s>150.0?1.0:0.0);
z+=neb*(NO>1.5?2000.0:0.0);
"""
if "float neb=" not in code:
    if "return float3(p,z)-WP;" in code:NM.modify();np_.set_editor_property("code",code.replace("return float3(p,z)-WP;",BAND+"return float3(p,z)-WP;"));log("NearPatch test band added (only active at NearOn=2)")
    else:log("NearPatch anchor missing, band test not added")
else:log("NearPatch already has a band: NOT changed, check it")
COMMON=GSL+"""
float2 S=float2(SX,SY);float2 C=floor(S/400.0+0.5)*400.0;float2 dd=abs(WP.xy-C);float ch=max(dd.x,dd.y);
float2 la=floor(WP.xy/400.0)*400.0;float2 lf=(WP.xy-la)/400.0;
float hm=lerp(lerp(GS(la),GS(la+float2(400.0,0)),lf.x),lerp(GS(la+float2(0,400.0)),GS(la+float2(400.0,400.0)),lf.x),lf.y);
float ht=GS(WP.xy);
#define DCOL(d) (lerp(float3(0,0,0),((d)<0.0?float3(1,0,0):float3(0,1,0))*saturate(abs(d)/500.0+0.15),step(0.1,frac(abs(d)/100.0))))
"""
NEAR=COMMON+"""if(DB<0.5)return Cb;
if(DB<1.5){float3 c=ch<4800.0?float3(1,0.2,0.2):(ch<9600.0?float3(0.2,1,0.2):float3(0.2,0.3,1));
 if(ch>16500.0&&frac(ch/200.0)<0.5)c=float3(1,1,1);if(abs(ch-18000.0)<60.0)c=float3(1,1,0);return c;}
if(DB<2.5)return DCOL(WP.z-hm);
return DCOL(WP.z-ht);"""
SAND=COMMON+"""if(DB<0.5)return Cb;
if(DB<1.5){float3 c=float3(1,0,1)*(0.6+0.4*step(0.5,frac(ch/1000.0)));if(abs(ch-18000.0)<60.0)c=float3(1,1,0);return c;}
if(DB<2.5)return DCOL(WP.z-hm);
return DCOL(WP.z-ht);"""
def add(m,code,desc):
    have={str(e.get_editor_property("description")):e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom)}
    if desc in have:have[desc].set_editor_property("code",code);log(f"{m.get_name()} {desc} code updated");return
    m.modify()
    b0=MEL.get_material_property_input_node(m,MP.MP_BASE_COLOR);bo=outname(m,MP.MP_BASE_COLOR);log(f"{m.get_name()} base {b0}:{bo}")
    tx=node(m,unreal.MaterialExpressionTextureObject,-5200,-2600,texture=GT);ts(tx,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    wp=node(m,unreal.MaterialExpressionWorldPosition,-5200,-2500)
    c=cust(m,code,["Cb","WP","G","SX","SY","DB"],-3000,-2600,desc,F3)
    for src,o,pin in ((b0,bo,"Cb"),(wp,"","WP"),(tx,"","G"),(mpin(m,"ShipX",-5400,-2400),"","SX"),(mpin(m,"ShipY",-5400,-2300),"","SY"),(mpin(m,"NearDbg",-5400,-2200),"","DB")):log(f"  {pin} {MEL.connect_material_expressions(src,o,c,pin)}")
    log(f"  base wired {MEL.connect_material_property(c,'',MP.MP_BASE_COLOR)}")
add(NM,NEAR,"DbgNear");add(SM,SAND,"DbgSand")
for m in (NM,SM):MEL.recompile_material(m);log(f"{m.get_name()} saved {EAL.save_loaded_asset(m)}")
log("NEARDBG DONE");wd()
