import os, re, math, unreal
STEP=globals().get("STEP","apply")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();CT=unreal.CustomMaterialOutputType
PD_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT=os.path.join(PD_,"Scripts","claude","diag_sandbillow3.txt");L=[]
HERE=os.path.join(PD_,"Scripts","claude","billow3")
def log(m):unreal.log("[CobraVanguard] SANDBILLOW3 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t,extra=()):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l)
    if extra:
        ol=[]
        for nm,tp in extra:
            o=unreal.CustomOutput();o.set_editor_property("output_name",nm);o.set_editor_property("output_type",tp);ol.append(o)
        n.set_editor_property("additional_outputs",ol)
    return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
def grains_comp():
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is not None and o.get_name().startswith("SandGrains"):return o
    return None
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")
def first_mesh(path):
    for p in EAL.list_assets(path,True,False):
        a=EAL.load_asset(p)
        if isinstance(a,unreal.StaticMesh):return a
    return None
dc=grains_comp()
log(f"SandGrains component {dc.get_name() if dc else None}, mesh now {dc.get_editor_property('static_mesh').get_path_name() if dc and dc.get_editor_property('static_mesh') else None}")
if STEP=="back":
    old=first_mesh(R+"/Models/SandGrainsT")
    if dc is None or old is None:log("back: component or SM_CV_SandGrainsT missing");wd();raise SystemExit
    dc.modify();ts(dc,"static_mesh",old);save_bp();log("back to SM_CV_SandGrainsT (grains only, no billows)");wd();raise SystemExit
import json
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
GM_=EAL.load_asset(R+"/Materials/M_CV_SandGrains")
GBK=os.path.join(PD_,"Scripts","claude","billow2b_grain_backup.json")
ge=[e for e in walk(GM_) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="GrainSceneLit"] if GM_ else []
if not ge:log("grain colour node GrainSceneLit not found, grains unchanged")
else:
    gc=str(ge[0].get_editor_property("code"))
    if STEP=="grainback":
        if os.path.exists(GBK):GM_.modify();ge[0].set_editor_property("code",json.load(open(GBK))["code"]);MEL.recompile_material(GM_);log(f"grain colour restored, saved {EAL.save_loaded_asset(GM_,False)}")
        else:log("no grain backup")
        wd();raise SystemExit
    if "SKYCAP" in gc:log("grain sky colour already capped")
    else:
        mm=re.search(re.escape("float3 sk=float3(1.39,0.90,0.49)*L*Q.z*")+"([0-9.]+);",gc)
        if not mm:log("grain sky line not found, grains unchanged")
        else:
            json.dump({"code":gc},open(GBK,"w"))
            k=float(mm.group(1))*0.75
            gc=gc.replace(mm.group(0),f"float3 sk=lerp(float3(1,1,1),float3(1.39,0.90,0.49),0.7)*L*Q.z*{k:.4f};//SKYCAP")
            GM_.modify();ge[0].set_editor_property("code",gc);MEL.recompile_material(GM_)
            try:st=MEL.get_statistics(GM_);log(f"grain material ps {st.num_pixel_shader_instructions} vs {st.num_vertex_shader_instructions}")
            except Exception as ex:log(f"grain stats {ex}")
            log(f"grain sky colour capped (k {k:.4f}), saved {EAL.save_loaded_asset(GM_,False)}")
if STEP=="grainback":wd();raise SystemExit
KV={'BNMV': 2048.0, 'BNV': 1024.0, 'BLV': 2.2, 'BV0V': 21000.0, 'BV1V': 31000.0, 'BRKV': 0.85, 'BFWV': 0.7, 'BOUTV': 0.6, 'BUPV': 1.0, 'BKV': 0.0008, 'BXJV': 300.0, 'BWXV': 300.0, 'BS0V': 400.0, 'BS1V': 2200.0, 'BTGV': 0.25, 'BSSV': 0.45, 'BGRV': 0.8, 'BFGV': 1.2, 'BFTV': 0.8, 'BALV': 0.95, 'BNC0V': 4500.0, 'BNC1V': 3000.0, 'SHADV': 0.55, 'BAMV': 0.9, 'BSUNV': 0.95, 'BGKV': 1.12, 'BSATV': 1.0, 'BWRMV': 0.4, 'BSF0V': 0.8, 'BSF1V': 0.6, 'SHDKV': 0.55, 'GH0V': 0.15, 'KSKYV': 0.85, 'LSAV': 6000.0, 'BSKV': 0.35, 'BSKUV': 0.12, 'BFALV': 2500.0, 'BFT0V': 0.3, 'BTOPAV': 0.7, 'BFOOTV': 0.7, 'BTOPLV': 1.25, 'BSFHV': 0.6, 'LSBV': 30000.0, 'LS0V': 0.1, 'TW0V': 0.25, 'TWRV': 1.05, 'TK0V': 0.25, 'BJAV': 0.7, 'BTHKV': 0.3, 'BTK0V': 0.5}
for k in list(KV):
    KV[k]=float(globals().get(k[:-1],KV[k]))
log(f"look {KV}")
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
names=[str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]
MP=[("VX","ShipVX"),("VY","ShipVY"),("WZ","WingZ"),("WD","WingDig"),("DRY","SandDry"),("TT","ThrT"),("CS","ThrCS"),("LD","ThrLD"),("PS","ThrPS"),("PE","ThrPE"),("HX","ThrHX"),("HY","ThrHY"),("HZ","ThrHZ"),("HD","ThrHD"),("HVX","ThrHVX"),("HVY","ThrHVY"),("PX","ThrPX"),("PY","ThrPY"),("PZ","ThrPZ"),("PD","ThrPD"),("PVX","ThrPVX"),("PVY","ThrPVY"),("QW","PlWs")]
miss=[n for _,n in MP if n not in names]
if miss:log(f"stopping: MPC values missing {miss}");wd();raise SystemExit
LS=unreal.Vector(0.0,-0.88,0.47)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z);log(f"sun {dl.get_name()} dir {LS}")
    else:log("sun not found, default")
except Exception as ex:log(f"sun read {ex}")
def fill(c):
    for k in sorted(KV,key=len,reverse=True):c=c.replace(k,f"{float(KV[k]):.6f}")
    return c.replace("SUNV",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})")
FLIGHT='float bi=floor(E.y*BNMV);float sh=fmod(bi,2.0);float bk=floor(bi*0.5);\n[branch]if(bk>BNV-0.5||(sh>0.5&&SHADV<0.001)){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat b1=frac(sin(bk*12.9898+78.233)*43758.5453);\nfloat ab=frac(TT/BLV+b1)*BLV;float tq=TT-ab;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat dd=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;\nfloat zg=(gc>0.5&&WD>0.0)?WZ+WD:Hs.z+0.5*max(dd,0.0);\nfloat V=length(hv);float2 f=V>10.0?hv/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sdn=dot(Hs.xy-P.xy,r)>0.0?1.0:-1.0;float2 ow=r*sdn;\nfloat lsf=smoothstep(LSAV,LSBV,V);float spI=saturate((V-2500.0)/37500.0)*(LS0V+(1.0-LS0V)*lsf);float tqf=saturate((abs(QW)-TW0V)/TWRV);\nfloat I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*tqf);\nfloat bimp=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(BTK0V+(1.0-BTK0V)*tqf)*smoothstep(BV0V,BV1V,V);\nfloat b3=frac(sin(bk*12.9898+234.699)*43758.5453);\n[branch]if(b3>saturate(pow(max(bimp,0.0),0.6)*BRKV)||bimp<0.05){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat b2=frac(sin(bk*12.9898+156.466)*43758.5453);float b4=frac(sin(bk*12.9898+312.932)*43758.5453);float b5=frac(sin(bk*12.9898+391.165)*43758.5453);\nfloat b6=frac(sin(bk*12.9898+469.398)*43758.5453);float b7=frac(sin(bk*12.9898+547.631)*43758.5453);float b8=frac(sin(bk*12.9898+625.864)*43758.5453);\nfloat b9=frac(sin(bk*12.9898+704.097)*43758.5453);float b10=frac(sin(bk*12.9898+782.33)*43758.5453);float b11=frac(sin(bk*12.9898+860.563)*43758.5453);\nfloat b12=frac(sin(bk*12.9898+938.796)*43758.5453);float b13=frac(sin(bk*12.9898+1017.03)*43758.5453);float sk=b13<BSKV?1.0:0.0;\nfloat clen=clamp(dd*4.0,150.0,600.0);\nfloat2 lp=Hs.xy+hv*(tq-le)-ow*clen*b2+f*(b9-0.5)*80.0;\nfloat vf=V*BFWV;float vo=V*BOUTV*(0.15+1.8*b5*b5);float vu=V*BUPV*(0.4+b6)*bimp*(sk>0.5?BSKUV:1.0);vo*=(sk>0.5?1.6:1.0);\nfloat k=BKV;float hf=sk>0.5?0.5:pow(b7,0.7);\nfloat3 C=float3(lp+f*(log(1.0+k*vf*ab)/k+(b4-0.5)*2.0*BXJV)+ow*(log(1.0+k*vo*ab)/k*(0.5+0.7*b10)+b11*BWXV)+r*(b12-0.5)*400.0,zg+max(log(1.0+k*vu*ab)/k-BFALV*pow(max(ab-BFT0V,0.0),2.0),0.0)*hf+b8*150.0*(1.0-sk));\nfloat a2=ab+0.02;\nfloat3 C2=float3(lp+f*log(1.0+k*vf*a2)/k+ow*log(1.0+k*vo*a2)/k*(0.5+0.7*b10),zg+log(1.0+k*vu*a2)/k*hf);\nfloat3 C1=float3(lp+f*log(1.0+k*vf*ab)/k+ow*log(1.0+k*vo*ab)/k*(0.5+0.7*b10),zg+log(1.0+k*vu*ab)/k*hf);\nfloat3 dv=C2-C1+float3(0,0,0.1);\nfloat g=sqrt(-2.0*log(max(b8,1e-4)))*cos(6.2831853*b9);\nfloat s=(BS0V+(BS1V*bimp-BS0V)*(1.0-exp(-ab/BTGV)))*exp(BSSV*g)*(1.0+BGRV*ab);\nfloat bvr=frac(b1*91.7+0.31);float bva=frac(b1*57.3+0.77);float st=1.0+BFGV*(0.35+1.3*bvr)*exp(-ab/BFTV);\nC.z+=0.45*s*rsqrt(st);\nfloat an=ab/BLV;\nfloat al=BALV*saturate(ab/0.04)*saturate((BLV-ab)/(0.5*BLV))*(1.0-pow(an,1.5));\nfloat pc=length(P-CP);\nfloat nf=lerp(1.0,saturate((length(C-CP)-BNC0V)/BNC1V),saturate((25000.0-pc)/10000.0));\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(C-CP,spp)/ss;float tl=saturate(tr);float pd=length(C-CP-spp*tl);\nnf*=lerp(1.0,smoothstep(0.3*s,0.7*s+150.0,pd),smoothstep(0.3,0.6,tl)*(1.0-step(1.02,tr)));\n[branch]if(nf<0.25||al<0.002){INFO=float4(0,0,0,0);INFO2=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\ns*=nf;al*=min(1.0,nf/0.4);\nfloat3 SN=SUNV;\nfloat H90=max(BUPV*V*bimp*0.7/k*0.02,600.0);\nfloat hz=sk>0.5?0.0:saturate((C.z-zg)/max(clamp(0.16*V,600.0,6000.0)*1.6,1500.0));al*=lerp(1.0,BTOPAV,hz);\nfloat tile=floor(b11*8.0);float fl=b12<0.5?-1.0:1.0;\nfloat3 X;\nif(sh>0.5){\n float hgt=max(C.z-zg,0.0);float3 Cs=float3(C.xy-SN.xy*hgt/max(SN.z,0.2),zg+40.0);\n float3 ax=float3(1,0,0)*fl;float3 ay=float3(0,1,0);float sz=s*1.25;\n X=Cs+ax*(U.x-0.5)*2.0*sz+ay*(U.y-0.5)*2.0*sz;\n INFO=float4(al*SHADV,tile+0.5,ab,-1.0);INFO2=float4(0,0,1,0);\n}else{\n float3 vd=normalize(C-CP);float3 R=normalize(cross(float3(0,0,1),vd));float3 Uu=cross(vd,R);\n float ex=dot(dv,R);float ey=dot(dv,Uu);float el=sqrt(ex*ex+ey*ey);\n if(st<1.05||el<0.01){ex=0.0;ey=1.0;}else{ex/=el;ey/=el;}float jr=(bva-0.5)*BJAV;float cj=cos(jr),sj=sin(jr);float ex2=ex*cj-ey*sj;ey=ex*sj+ey*cj;ex=ex2;\n float3 A=ex*R+ey*Uu;float3 Cx=(ey*R-ex*Uu)*fl;\n float ra=s*sqrt(st);float rc=s*rsqrt(st);\n X=C+Cx*(U.x-0.5)*2.0*rc+A*(U.y-0.5)*2.0*ra;\n INFO=float4(al,tile+0.5,ab,hz);INFO2=float4(dot(SN,Cx),dot(SN,A),-dot(SN,vd),0);\n}\nreturn X-W0;\n'
PIX='float t=floor(INFO.y);float2 uv=float2((frac(t*0.25)*4.0+saturate(U.x))*0.25,(floor(t*0.25)+1.0-saturate(U.y))*0.5);\nfloat4 A=Texture2DSampleLevel(TA,TASampler,uv,0.0);float4 B=Texture2DSampleLevel(TB,TBSampler,uv,0.0);\nfloat at=B.z;float ag=INFO.z;\nfloat3 sc=SC/max(View.PreExposure,1e-6);float L0=max(dot(sc,float3(0.3,0.59,0.11)),1e-6);float gnd=saturate(((sc.r-sc.b)/L0-GH0V)*4.0);\nfloat3 base=lerp(lerp(float3(1,1,1),float3(1.39,0.90,0.49),0.7)*L0*KSKYV*0.75,sc,gnd);\nif(INFO.w<0.0){OPA=saturate(pow(at,0.6)*INFO.x);return sc*SHDKV;}\nfloat sx=INFO2.x;float sy=INFO2.y;float sz=INFO2.z;\nfloat Ld=max(sx,0.0)*A.x+max(-sx,0.0)*A.y+max(sy,0.0)*A.z+max(-sy,0.0)*A.w+max(sz,0.0)*B.x+max(-sz,0.0)*B.y;\nfloat m6=(A.x+A.y+A.z+A.w+B.x+B.y)/6.0;\nfloat L=lerp(1.0,BAMV*(0.5+0.5*m6)+BSUNV*Ld,saturate(at*1.5))*lerp(BFOOTV,BTOPLV,INFO.w)*(1.0-BTHKV*at*at);\nfloat sf=saturate((ag-BSF0V)/BSF1V+BSFHV*INFO.w);\nOPA=saturate(lerp(pow(saturate(at*1.3),0.8),pow(at,1.8)*0.75,sf)*INFO.x);\nfloat3 c=base*BGKV*min(L,lerp(1.0,4.0,gnd));float lm=dot(c,float3(0.3,0.59,0.11));c=lm+(c-lm)*(BSATV+BWRMV*saturate(1.0-L));\nreturn max(c,0.0);\n'
TX={}
for nm in ("T_CV_SandBillow4A","T_CV_SandBillow4B"):
    tp=R+"/Textures/SandBillow/"+nm
    if not EAL.does_asset_exist(tp) or globals().get("REIMPORT",False):
        t=unreal.AssetImportTask();t.set_editor_property("filename",os.path.join(HERE,nm+".png"));t.set_editor_property("destination_path",R+"/Textures/SandBillow")
        t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True);AT.import_asset_tasks([t])
    tx=EAL.load_asset(tp)
    if tx is None:log(f"stopping: texture {nm} not imported");wd();raise SystemExit
    tx.modify();ts(tx,"srgb",False);ts(tx,"compression_settings",unreal.TextureCompressionSettings.TC_DEFAULT);ts(tx,"lod_group",unreal.TextureGroup.TEXTUREGROUP_EFFECTS)
    log(f"texture {nm} saved {EAL.save_loaded_asset(tx,False)} {tx.blueprint_get_size_x()}x{tx.blueprint_get_size_y()}");TX[nm]=tx
MP_=R+"/Materials/M_CV_SandBillow"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandBillow",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False);ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
for i,(k,nm) in enumerate(MP):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,800+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
INS=['U', 'D', 'E', 'P', 'CP', 'W0', 'VX', 'VY', 'WZ', 'WD', 'DRY', 'TT', 'CS', 'LD', 'PS', 'PE', 'HX', 'HY', 'HZ', 'HD', 'HVX', 'HVY', 'PX', 'PY', 'PZ', 'PD', 'PVX', 'PVY', 'QW']
def wire(n_):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300);vi2=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,450)
def lnk(a,o,b):return MEL.connect_material_expressions(a,o,b,'VS') or MEL.connect_material_expressions(a,o,b,'')
ok_=False
if globals().get("MERGE",True):
    try:
        c_w=cust(dm,fill(FLIGHT),INS,-900,600,"BillowFlight",CT.CMOT_FLOAT3,[("INFO",CT.CMOT_FLOAT4),("INFO2",CT.CMOT_FLOAT4)]);wire(c_w)
        ok_=lnk(c_w,'INFO',vi) and lnk(c_w,'INFO2',vi2);log(f"merged node, INFO outputs linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    H3="return float3(P.x,P.y,P.z-100000.0)-W0;";H4="return float4(0,0,0,0);"
    pre="float4 INFO=float4(0,0,0,0);float4 INFO2=float4(0,0,0,0);\n"
    c_w=cust(dm,fill(pre+FLIGHT),INS,-900,600,"BillowFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(pre+FLIGHT.replace(H3,H4).replace("return X-W0;","return INFO;")),INS,-900,300,"BillowInfo",CT.CMOT_FLOAT4)
    c_j=cust(dm,fill(pre+FLIGHT.replace(H3,H4).replace("return X-W0;","return INFO2;")),INS,-900,450,"BillowInfo2",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i);wire(c_j);ok_=lnk(c_i,'',vi) and lnk(c_j,'',vi2);log(f"three nodes, interpolators linked {ok_}")
ta=node(dm,unreal.MaterialExpressionTextureObject,-700,-500);ta.set_editor_property("texture",TX["T_CV_SandBillow4A"]);ts(ta,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
tb=node(dm,unreal.MaterialExpressionTextureObject,-700,-350);tb.set_editor_property("texture",TX["T_CV_SandBillow4B"]);ts(tb,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
scn=node(dm,unreal.MaterialExpressionSceneColor,-700,-200)
PSRC={"U":SRC["U"],"INFO":vi,"INFO2":vi2,"SC":scn,"TA":ta,"TB":tb}
def pwire(n_):
    r=[]
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));r.append(MEL.connect_material_expressions(PSRC[k],"",n_,k))
    return r
pok=False
try:
    c_e=cust(dm,fill(PIX),["U","INFO","INFO2","SC","TA","TB"],-300,-200,"BillowShade",CT.CMOT_FLOAT3,[("OPA",CT.CMOT_FLOAT1)]);log(f"shade wires {pwire(c_e)}")
    df=node(dm,unreal.MaterialExpressionDepthFade,-50,300,fade_distance_default=200.0)
    pok=MEL.connect_material_expressions(c_e,"OPA",df,"Opacity");log(f"shade node with OPA output linked {pok}")
    if not pok:MEL.delete_material_expression(dm,c_e);MEL.delete_material_expression(dm,df)
except Exception as ex:log(f"shade node with OPA failed {ex}");pok=False
if not pok:
    c_e=cust(dm,fill("float OPA=0.0;\n"+PIX),["U","INFO","INFO2","SC","TA","TB"],-300,-200,"BillowShade",CT.CMOT_FLOAT3);pwire(c_e)
    c_o=cust(dm,fill("float OPA=0.0;\n"+PIX.replace("return max(c,0.0);","return OPA;").replace("return sc*SHDKV;","return OPA;")),["U","INFO","INFO2","SC","TA","TB"],-300,100,"BillowAlpha",CT.CMOT_FLOAT1);pwire(c_o)
    df=node(dm,unreal.MaterialExpressionDepthFade,-50,300,fade_distance_default=200.0);MEL.connect_material_expressions(c_o,"",df,"Opacity");log("two pixel nodes")
log(f"wire {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":log("material only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandGrainsB.glb")
SM=first_mesh(R+"/Models/SandGrainsB")
if SM is None or globals().get("REIMPORT",False):
    t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandGrainsB")
    t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
    AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
    SM=first_mesh(R+"/Models/SandGrainsB")
if SM is None:log("stopping: mesh not imported");wd();raise SystemExit
smes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    bs=smes.get_lod_build_settings(SM,0);bs.set_editor_property("use_full_precision_u_vs",True);bs.set_editor_property("recompute_normals",False);bs.set_editor_property("recompute_tangents",False);smes.set_lod_build_settings(SM,0,bs);log("full precision uvs on")
except Exception as ex:log(f"build settings failed {ex}")
try:
    ns=SM.get_editor_property("nanite_settings");ns.set_editor_property("enabled",False);SM.set_editor_property("nanite_settings",ns)
except Exception as ex:log(f"nanite off failed {ex}")
gm=EAL.load_asset(R+"/Materials/M_CV_SandGrains")
sl=[str(m.get_editor_property("material_slot_name")) for m in SM.get_editor_property("static_materials")]
log(f"slots {sl}")
ig=next((i for i,n in enumerate(sl) if "Grain" in n),0);ib=next((i for i,n in enumerate(sl) if "Billow" in n),1)
SM.set_material(ig,gm);SM.set_material(ib,dm)
ts(SM,"positive_bounds_extension",unreal.Vector(60000,60000,12000));ts(SM,"negative_bounds_extension",unreal.Vector(60000,60000,2000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} sections {SM.get_num_sections(0)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)} grains slot {ig} billow slot {ib}")
if dc is None:log("stopping: SandGrains component not found (run throw21 first)");wd();raise SystemExit
dc.modify();ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"affect_distance_field_lighting",False)
save_bp();log("SANDBILLOW3 DONE");wd()
