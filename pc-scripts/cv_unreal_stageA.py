import unreal
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
def log(m):unreal.log("[CobraVanguard] STAGEA "+str(m))
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if ues.get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first, then run this script again");raise SystemExit
MPC=EAL.load_asset(R+"/Materials/MPC_CV")
_ps=list(MPC.get_editor_property("scalar_parameters"));_have=[str(p.get_editor_property("parameter_name")) for p in _ps]
for _n in("ShipVX","ShipVY","ShipK"):
    if _n not in _have:
        _p=unreal.CollectionScalarParameter();_p.set_editor_property("parameter_name",_n);_p.set_editor_property("default_value",0.0);_ps.append(_p)
MPC.set_editor_property("scalar_parameters",_ps);EAL.save_loaded_asset(MPC)
SWAY="""float3 d=LP;float hz=saturate(d.z/1500.0);
float ph=dot(OP.xy,float2(0.0013,0.0017));
float g=0.55+0.3*sin(Tm*0.37+ph)+0.25*sin(Tm*0.91+ph*1.7)+0.15*sin(Tm*2.1+ph*0.6);
float2 wd=normalize(float2(0.8,0.6));
float tb=hz*hz*(10.0+22.0*g)*W;
float az=atan2(d.y,d.x);
float a=A*A;
float fl=a*(sin(Tm*2.6+az*3.0+ph*5.0)*0.6+sin(Tm*5.1+az*5.0+ph*3.0)*0.3)*W*(9.0+10.0*g);
float2 lat=float2(-wd.y,wd.x)*a*sin(Tm*1.9+az*2.0+ph*4.0)*W*8.0;
float3 o=float3(wd*(tb+a*(14.0+26.0*g)*W)+lat,fl-a*6.0*g*W);
float2 S=float2(SX,SY);float2 v=float2(VX,VY);float vl=length(v);
float2 vd=vl>1.0?v/vl:float2(1.0,0.0);
float2 rp=OP.xy-S;
float t=vl>1.0?clamp(dot(rp,-vd)/vl,0.0,3.0):0.0;
float2 cp=S-v*t;float2 rd=OP.xy-cp;float dd=length(rd);float2 rn=rd/max(dd,1.0);
float c=saturate(1.0-dd/3500.0);c=min(c*c*(1.0+2.0*saturate(1.0-dd/1500.0)),1.3);
float k=saturate(K);float e=exp(-t*1.4);
float gu=k*k*c*e;
float sh=sin(Tm*(13.0+9.0*k)+ph*7.0+az*3.0);
float2 bd=normalize(vd*0.8+rn*0.35);float2 bp=float2(-bd.y,bd.x);
if(KD<0.5){
o.xy+=(rn*(0.65+0.35*cos(t*5.5))*110.0+float2(-rn.y,rn.x)*sh*35.0)*gu*a;
o.z+=gu*a*(sh*30.0-20.0);
}else if(KD<1.5){
float hb=saturate(d.z/350.0);hb*=hb;float sw=cos(t*4.5);
o.xy+=(bd*230.0*sw+bp*sh*18.0)*gu*hb;
o.z-=gu*hb*70.0*abs(sw);
}else if(KD<2.5){
float hb=saturate(d.z/140.0);hb*=hb;float sw=cos(t*5.5);
o.xy+=(bd*140.0*sw+bp*sh*20.0)*gu*hb;
o.z-=gu*hb*45.0*abs(sw);
}
return o;"""
def node(m,cls,x,y,**kw):
    e=MEL.create_material_expression(m,cls,x,y)
    for k,v in kw.items():e.set_editor_property(k,v)
    return e
def mpcp(m,n,x,y):
    cp=node(m,unreal.MaterialExpressionCollectionParameter,x,y);cp.set_editor_property("collection",MPC);cp.set_editor_property("parameter_name",n)
    ad=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(cp,"",ad,"A");return ad
def sway(path,kd):
    m=EAL.load_asset(path)
    if m is None:log(f"missing {path}");return
    P=unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET
    old=MEL.get_material_property_input_node(m,P)
    if old is not None:
        try:MEL.delete_material_expression(m,old)
        except Exception as e:log(f"delete old {e}")
    try:m.set_editor_property("max_world_position_offset_displacement",400.0)
    except Exception as e:log(f"maxwpo {e}")
    X,Y=-1700,2200
    ins=["LP","OP","Tm","A","W","SX","SY","SV","VX","VY","K","KD"]
    s=node(m,unreal.MaterialExpressionCustom,X+900,Y,code=SWAY,description="PlantSway",output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    L=[]
    for k in ins:
        ci=unreal.CustomInput();ci.set_editor_property("input_name",k);L.append(ci)
    s.set_editor_property("inputs",L)
    lp=None
    try:lp=node(m,unreal.MaterialExpressionLocalPosition,X,Y)
    except Exception as e:log(f"no LocalPosition {e}")
    op=node(m,unreal.MaterialExpressionObjectPositionWS,X,Y+100)
    if lp is None:
        wp=node(m,unreal.MaterialExpressionWorldPosition,X-250,Y);lp=node(m,unreal.MaterialExpressionSubtract,X,Y-100)
        MEL.connect_material_expressions(wp,"",lp,"A");MEL.connect_material_expressions(op,"",lp,"B")
    MEL.connect_material_expressions(lp,"",s,"LP");MEL.connect_material_expressions(op,"",s,"OP")
    MEL.connect_material_expressions(node(m,unreal.MaterialExpressionTime,X,Y+200),"",s,"Tm")
    MEL.connect_material_expressions(node(m,unreal.MaterialExpressionVertexColor,X,Y+300),"A",s,"A")
    wp_=node(m,unreal.MaterialExpressionScalarParameter,X,Y+450,parameter_name="Wind",default_value=1.0)
    wa=node(m,unreal.MaterialExpressionAdd,X+200,Y+450,const_b=0.0);MEL.connect_material_expressions(wp_,"",wa,"A");MEL.connect_material_expressions(wa,"",s,"W")
    for i,(pn,pin) in enumerate((("ShipX","SX"),("ShipY","SY"),("ShipSpeed","SV"),("ShipVX","VX"),("ShipVY","VY"),("ShipK","K"))):
        MEL.connect_material_expressions(mpcp(m,pn,X,Y+600+i*110),"",s,pin)
    MEL.connect_material_expressions(node(m,unreal.MaterialExpressionConstant,X,Y+1300,r=float(kd)),"",s,"KD")
    MEL.connect_material_property(s,"",P)
    MEL.recompile_material(m);EAL.save_loaded_asset(m);log(f"{m.get_name()} sway kind {kd}")
    return m
M={}
for base in("Bark","Leaf"):
    src=f"{R}/Materials/M_CV_Palm{base}"
    for pre in("Shrub","Scrub"):
        dst=f"{R}/Materials/M_CV_{pre}{base}"
        if not EAL.does_asset_exist(dst):
            if EAL.duplicate_asset(src,dst) is None:log(f"could not duplicate {dst}")
        M[(pre,base)]=dst
sway(f"{R}/Materials/M_CV_PalmBark",3);sway(f"{R}/Materials/M_CV_PalmLeaf",0)
sway(M[("Shrub","Bark")],1);sway(M[("Shrub","Leaf")],1);sway(M[("Scrub","Bark")],2);sway(M[("Scrub","Leaf")],2)
KIND={"Tamarisk":"Shrub","Acacia":"Shrub","Scrub":"Scrub","Grass":"Scrub","Reeds":"Scrub"}
n=0
for p in EAL.list_assets(R+"/Models",recursive=False,include_folder=False):
    nm=p.split("/")[-1].split(".")[0]
    if not nm.startswith("SM_CV_FloraA_"):continue
    k=next((v for kk,v in KIND.items() if nm[len("SM_CV_FloraA_"):].startswith(kk)),None)
    if k is None:continue
    me=EAL.load_asset(p)
    for i,sm in enumerate(list(me.get_editor_property("static_materials"))):
        mi=sm.get_editor_property("material_interface");mn=mi.get_name() if mi else ""
        b="Leaf" if "Leaf" in mn else ("Bark" if "Bark" in mn else None)
        if b:me.set_material(i,EAL.load_asset(M[(k,b)]))
    EAL.save_loaded_asset(me);n+=1
log(f"flora meshes switched {n}")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
log("STAGEA DONE - now paste cv_bp_graph_v52 into BP_CV_Ship")
