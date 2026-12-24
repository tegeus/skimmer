import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_slide7.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SLIDE7 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SLIDE7 stop Play first");raise SystemExit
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

AT=unreal.AssetToolsHelpers.get_asset_tools()
import json
BK=os.path.join(os.path.dirname(OUT),"slide7_backup.json")
def cust(m,code,ins,x,y,d):
    c=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=F3);l=[]
    for nm in ins:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);l.append(ci)
    c.set_editor_property("inputs",l);return c
def addin(e,nm):
    l=list(e.get_editor_property("inputs"));names=[str(c.get_editor_property("input_name")) for c in l]
    if nm not in names:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);l.append(ci);e.set_editor_property("inputs",l)
def cfind(m,desc,live=True):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
def texo(m,rt,x,y):
    t=node(m,unreal.MaterialExpressionTextureObject,x,y,texture=rt);ts(t,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);return t
TM=EAL.load_asset(M+"/M_CV_TrackSim");NM=EAL.load_asset(M+"/M_CV_SandNear");SM2=EAL.load_asset(M+"/M_CV_Sand");SM=EAL.load_asset(M+"/M_CV_ScrapeSim")
RT0=EAL.load_asset(M+"/RT_CV_Track0");RT1=EAL.load_asset(M+"/RT_CV_Track1")
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d in ((SM2,"TrackTint"),(NM,"ScrapeTint"),(SM,"ScrapeSim2")):
        e=cfind(m,d)
        if e and d in b:m.modify();e.set_editor_property("code",b[d]);MEL.recompile_material(m);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    mb=EAL.load_asset(M+"/MI_CV_TrackB");mb.modify();MEL.set_material_instance_parent(mb,TM);MEL.update_material_instance(mb);log(f"MI_CV_TrackB parent back to M_CV_TrackSim saved {EAL.save_loaded_asset(mb)}")
    log("SLIDE7 RESTORE DONE (set TrackOn 0 to hide the track)");wd();raise SystemExit
add_mpc("TrackDbg",0.0)
ot=cfind(TM,"TrackSim");otn=cfind(TM,"TrackSim7")
tf=cfind(SM2,"TrackTint");nt=cfind(NM,"ScrapeTint");ss=cfind(SM,"ScrapeSim2")
log(f"found TrackSim {ot is not None} TrackSim7 {otn is not None} TrackTint {tf is not None} ScrapeTint {nt is not None} ScrapeSim2 {ss is not None}")
if not os.path.exists(BK):
    json.dump({"TrackTint":str(tf.get_editor_property("code")) if tf else "","ScrapeTint":str(nt.get_editor_property("code")) if nt else "","ScrapeSim2":str(ss.get_editor_property("code")) if ss else ""},open(BK,"w"));log("backup written")
src=ot or otn
code0=str(src.get_editor_property("code"));GSP=code0[:code0.index("float W=102400.0;")]
TS7=GSP+r"""float W=102400.0;
#define TC(sx,sy,vx,vy) (float2(sx,sy)-(length(float2(vx,vy))>0.001?normalize(float2(vx,vy)):float2(1,0))*25000.0*saturate(length(float2(vx,vy))/10000.0))
float2 C=TC(SX,SY,VX,VY);float2 Pc=TC(PSX,PSY,PVX,PVY);
float2 base=C-W*0.5;float2 bp=Pc-W*0.5;
float2 q=base+frac((UV*W-base)/W)*W;
float2 T0=(all(q>=bp)&&all(q<bp+W))?Texture2DSampleLevel(P,PSampler,UV,0).rg:float2(0,0);
float Ws=25600.0;float2 bs=float2(CX,CY)-Ws*0.5;float r=0.0;float g=0.0;
if(all(q>=bs+300.0)&&all(q<bs+Ws-300.0)){
 float2 o4[4]={float2(50,50),float2(-50,50),float2(50,-50),float2(-50,-50)};
 for(int i=0;i<4;i++){float3 s=Texture2DSampleLevel(S,SSampler,frac((q+o4[i])/Ws),0).rgb;r=max(r,saturate(abs(s.b)));g=max(g,saturate(-s.r/60.0));}
}
float dt=clamp(DT,0.004,0.08);float tf=floor(T*60.0);
float hq=frac(sin(dot(q+tf*1.37,float2(12.9898,78.233)))*43758.5453);
float hq2=frac(sin(dot(q*float2(1.7,1.0)+tf*0.91,float2(39.3468,11.135)))*43758.5453);
float R=max(T0.r-(hq<dt*12.5?0.004:0.0),r);float Gg=max(T0.g-(hq2<dt*6.25?0.004:0.0),g);
if(DB>1.5&&DB<2.5){R=r;Gg=g;}
float k=(GS(q)<-800.0?0.0:1.0)*saturate(SO)*saturate(TO);
return float3(R*k,Gg*k,0);
"""
ins0=cinputs(TM,src)
TM.modify()
if otn:otn.set_editor_property("code",TS7);c=otn;log("TrackSim7 code updated")
else:
    c=cust(TM,TS7,["UV","P","S","G","SX","SY","VX","VY","PSX","PSY","PVX","PVY","CX","CY","DT","SO","TO","T","DB"],-400,400,"TrackSim7")
    log(f"  UV {MEL.connect_material_expressions(node(TM,unreal.MaterialExpressionTextureCoordinate,-900,700),'',c,'UV')}")
    log(f"  P = RT_CV_Track0 (fixed) {MEL.connect_material_expressions(texo(TM,RT0,-900,800),'',c,'P')}")
    log(f"  S = RT_CV_Scrape0 {MEL.connect_material_expressions(texo(TM,EAL.load_asset(M+'/RT_CV_Scrape0'),-900,900),'',c,'S')}")
    gsrc=ins0.get("G");log(f"  G {gsrc.get_editor_property('texture').get_name() if gsrc else None} {MEL.connect_material_expressions(gsrc,'',c,'G') if gsrc else False}")
    for ii,(pn_,mn) in enumerate((("SX","ShipX"),("SY","ShipY"),("VX","ShipVX"),("VY","ShipVY"),("PSX","TrkSX"),("PSY","TrkSY"),("PVX","TrkVX"),("PVY","TrkVY"),("CX","SimCX"),("CY","SimCY"),("DT","SimDT"),("SO","ScrapeOn"),("TO","TrackOn"),("DB","TrackDbg"))):
        log(f"  {pn_} {MEL.connect_material_expressions(mpin(TM,mn,-1400,600+ii*110),'',c,pn_)}")
    log(f"  T {MEL.connect_material_expressions(node(TM,unreal.MaterialExpressionTime,-900,1000),'',c,'T')}")
    if ot:ot.set_editor_property("description","TrackSimOld")
log(f"track emissive -> TrackSim7 {MEL.connect_material_property(c,'',MP.MP_EMISSIVE_COLOR)}")
MEL.recompile_material(TM);stats(TM,"M_CV_TrackSim");log(f"track sim saved {EAL.save_loaded_asset(TM)}")
CP=M+"/M_CV_TrackCopy"
CM=EAL.load_asset(CP) if EAL.does_asset_exist(CP) else AT.create_asset("M_CV_TrackCopy",M,unreal.Material,unreal.MaterialFactoryNew())
CM.modify();ts(CM,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
cc=cfind(CM,"TrackCopy")
if cc is None:
    cc=cust(CM,"return float3(Texture2DSampleLevel(P,PSampler,UV,0).rg,0);",["UV","P"],-400,0,"TrackCopy")
    log(f"  copy UV {MEL.connect_material_expressions(node(CM,unreal.MaterialExpressionTextureCoordinate,-900,0),'',cc,'UV')}")
    log(f"  copy P = RT_CV_Track1 (fixed) {MEL.connect_material_expressions(texo(CM,RT1,-900,100),'',cc,'P')}")
    log(f"copy emissive {MEL.connect_material_property(cc,'',MP.MP_EMISSIVE_COLOR)}")
MEL.recompile_material(CM);stats(CM,"M_CV_TrackCopy");log(f"copy saved {EAL.save_loaded_asset(CM)}")
for nm,par in (("MI_CV_TrackA",TM),("MI_CV_TrackB",CM)):
    mi=EAL.load_asset(M+"/"+nm);mi.modify();MEL.set_material_instance_parent(mi,par);MEL.update_material_instance(mi)
    p=mi.get_editor_property("parent");log(f"{nm} parent {p.get_name() if p else None} saved {EAL.save_loaded_asset(mi)}")
DBGL=r"""float2 tkr=Texture2DSampleLevel(TK,TKSampler,frac(q/TW),0).rg;float ted=min(min(q.x-tb2.x,tb2.x+TW-q.x),min(q.y-tb2.y,tb2.y+TW-q.y));
if(TDB>0.5){float3 dcol=float3(0.25,0.25,0.25)+float3(1,0,1)*saturate(tkr.x)+float3(0,1,1)*saturate(tkr.y);if(abs(ted)<300.0)dcol=float3(1,1,0);return dcol;}
"""
if tf:
    fc=str(tf.get_editor_property("code"))
    if "TDB" not in fc:fc=fc.replace("float3 c=Cb*",DBGL+"float3 c=Cb*",1)
    SM2.modify();addin(tf,"TDB");tf.set_editor_property("code",fc)
    log(f"far TDB wired {MEL.connect_material_expressions(mpin(SM2,'TrackDbg',-2200,-1700),'',tf,'TDB')} debug in code {'TDB>0.5' in fc}")
    MEL.recompile_material(SM2);stats(SM2,"M_CV_Sand");log(f"M_CV_Sand saved {EAL.save_loaded_asset(SM2)}")
if nt:
    tc=str(nt.get_editor_property("code"))
    if "TDB" not in tc:tc=tc.replace("float flo=",DBGL+"float flo=",1)
    NM.modify();addin(nt,"TDB");nt.set_editor_property("code",tc)
    log(f"near TDB wired {MEL.connect_material_expressions(mpin(NM,'TrackDbg',-3000,-2200),'',nt,'TDB')} debug in code {'TDB>0.5' in tc}")
if ss:
    sc=str(ss.get_editor_property("code"));A1=r"""float2 lp=q/450.0;float2 li=floor(lp);float2 lq=frac(lp);lq=lq*lq*(3.0-2.0*lq);""";A3=r"""float lob=saturate((lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y)-0.5)*1.6+0.5);"""
    if A1 in sc and A3 in sc:SM.modify();ss.set_editor_property("code",sc.replace(A1,r"""float2 lr=float2(q.x*0.8+q.y*0.6,q.y*0.8-q.x*0.6);float2 lp=lr/380.0;float2 li=floor(lp);float2 lq=frac(lp);lq=lq*lq*(3.0-2.0*lq);""").replace(A3,r"""float n1=lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y);
float2 lp2=float2(lr.x*0.6-lr.y*0.8,lr.x*0.8+lr.y*0.6)/160.0+7.1;li=floor(lp2);lq=frac(lp2);lq=lq*lq*(3.0-2.0*lq);
float n2=lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y);
float lob=saturate((0.65*n1+0.35*n2-0.5)*1.8+0.6);"""));log("sim lobe noise rotated, 2 octaves")
    elif "float n2=" in sc:log("sim lobe noise already updated")
    else:log("sim lobe lines NOT FOUND - is slide6 in?")
    MEL.recompile_material(SM);stats(SM,"M_CV_ScrapeSim");log(f"sim saved {EAL.save_loaded_asset(SM)}")
MEL.recompile_material(NM);stats(NM,"M_CV_SandNear");log(f"near saved {EAL.save_loaded_asset(NM)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for rt in (RT0,RT1):unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
log("track RTs cleared");log("SLIDE7 APPLY DONE");wd()
