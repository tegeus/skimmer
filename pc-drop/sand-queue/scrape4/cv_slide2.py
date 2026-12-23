import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_scrape4.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SCRAPE4 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SCRAPE4 stop Play first");raise SystemExit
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
if STEP=="off":
    set_mpc("ScrapeOn",0.0);log("SCRAPE4 OFF DONE");wd();raise SystemExit
NM=EAL.load_asset(M+"/M_CV_SandNear");GSL=None;GTEX=None
for e in walk(NM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="NearPatch":
        _ls=str(e.get_editor_property("code")).splitlines();_gi=[i for i,l in enumerate(_ls) if l.startswith("#define GS(")][0]
        GSL="\n".join([l for l in _ls[:_gi] if l.strip()]+[_ls[_gi]])
        GTEX=cinputs(NM,e).get("G").get_editor_property("texture")
log(f"ground macro from NearPatch: {GSL}");log(f"ground tex {GTEX.get_path_name() if GTEX else None}")
SIM=GSL+r"""
float W=25600.0;float cs=25.0;
float2 C=float2(CX,CY);float2 Pc=UP>0.5?float2(PX,PY):C;
float2 base=C-W*0.5;float2 bp=Pc-W*0.5;
float2 q=base+frac((UV*W-base)/W)*W;
#define INW(z,b) (all((z)>=(b))&&all((z)<(b)+W))
#define RD(z) ((INW(z,bp)&&INW(z,base))?Texture2DSampleLevel(P,PSampler,frac((z)/W),0).rgb:float3(0,0,0))
#define NAT(z) (GS(z)+Texture2DSampleLevel(Tr,TrSampler,frac((z)/204800.0),0).r*60.0*DS)
#define SEGC(z,A,dd,LL) ((A)+(dd)*clamp(dot((z)-(A),(dd)),-(LL),0.0))
float3 s0=RD(q);float D=s0.r;float F=s0.g;
float2 S=float2(SX,SY);float2 vv=float2(VX,VY);float V=length(vv);
float yr=radians(YW);float2 fw=float2(cos(yr),sin(yr));
float2 dir=V>50.0?vv/V:fw;
float dry=saturate(DR)*step(-800.0,GS(q));
float p=max(WD,0.0)*dry;
float hn0=NAT(q);
float3 Uv=float3(UX,UY,UZ);float2 Sv=float2(SVX,SVY);float2 Fv=float2(FVX,FVY);float2 A=float2(WX,WY);
float2 dxy=q-A;float ws=dot(dxy,Sv);float wf=dot(dxy,Fv);
#define FMIN(w) (-250.0-0.45*(w))
#define FMAX(w) (200.0+0.55*(w))
#define ZW(pz) (WZ+lf-(Uv.x*((pz).x-A.x)+Uv.y*((pz).y-A.y))/max(Uv.z,0.2))
if(UZ>0.0&&dry>0.01&&ws>-1300.0&&ws<400.0&&abs(wf)<1500.0){
 float lf=max(0.0,NAT(A)-WZ-150.0);
 float sw=V*0.09;float w=max(-ws,0.0);float fm=FMIN(w);float fx=FMAX(w);
 float sh=clamp(fm-wf,0.0,sw);float2 qe=q+Fv*sh-Sv*max(ws,0.0);
 float nz=sin(q.x*0.031+sin(q.y*0.027)*2.0)*sin(q.y*0.043+q.x*0.019);
 bool inP=ws<=80.0&&ws>=-1200.0&&wf+sh>=fm&&wf<=fx;
 if(inP){float tg=max((ZW(qe)-hn0)*dry,-150.0);if(tg<0.0){tg*=1.0+0.15*nz;if(D>tg)D=tg;F=1.0;}}
 else{
  float ps=clamp(ws,-1200.0,80.0);float wp=max(-ps,0.0);float pf=clamp(wf,FMIN(wp),FMAX(wp));
  float2 qp=A+Sv*ps+Fv*pf;float tgp=max((ZW(qp)-NAT(qp))*dry,-150.0);
  if(tgp<0.0){
   float dd=length(float2(ws-ps,wf-pf));float bw=clamp(60.0-0.8*tgp,60.0,250.0);
   float side=ws>80.0?1.3:(wf>pf?1.0:0.0);
   float bump=saturate(1.0-abs(dd-bw*0.45)/(bw*0.55));bump=bump*bump*(3.0-2.0*bump)*side*(0.75+0.25*nz);
   float ri=max(0.0,RD(qp).r-tgp);float ad=ri*bump*0.5;
   if(ad>0.0)D=max(D,min(D+ad,-0.5*tgp*bump));F=max(F,saturate(bump));
  }
 }
}
float e=saturate(TH)*saturate(TP)*dry*(1.0-0.8*smoothstep(800.0,4000.0,V));
if(e>0.02){
 float2 E=S-fw*650.0;float Lj=600.0+900.0*e;float ew=180.0+120.0*e;
 float2 c=SEGC(q,E,fw,Lj);float de=length(q-c);float ax=saturate(-dot(c-E,fw)/Lj);float te=smoothstep(-Lj,-Lj+ew,dot(q-E,fw));
 float dep=12.0*e*(1.0-0.6*ax);
 if(de<ew){float tg=-dep*smoothstep(ew,ew*0.3,de);if(D>tg)D=tg;F=max(F,0.6*e);}
 else if(de<ew*2.0){
  float2 qi=c+(q-c)*(ew*0.5/de);float ti=-dep*smoothstep(ew,ew*0.3,ew*0.5);
  float ri=max(0.0,RD(qi).r-ti);float bm=saturate(1.0-abs(de-ew*1.45)/(ew*0.5));
  float Ai=2.0*ew*Lj+3.1416*ew*ew;float Aw=(2.0*Lj+3.1416*1.45*ew)*0.5*ew;
  float ad=ri*bm*te*0.75*Ai/Aw;
  if(ad>0.0)D=max(D,min(D+ad,0.5*dep*bm));F=max(F,bm*0.5*e*te);
 }
}
float bk0=saturate(TH)*saturate(TP)*saturate(DR);float2 BC=S-fw*400.0;
float h0=hn0+D;float T0=0.70*cs;float tb=floor(T*30.0);
float oS=0.0;float iS=0.0;
float2 o4[4]={float2(cs,0),float2(-cs,0),float2(0,cs),float2(0,-cs)};
for(int i=0;i<4;i++){
 float2 z=q+o4[i];float3 sn=RD(z);float nn=NAT(z);float hn=nn+sn.r;
 float2 mid=floor((q+o4[i]*0.5)/25.0+0.25);
 float h1=frac(sin(dot(mid+tb*0.37,float2(127.1,311.7)))*43758.5453);
 float vn=frac(sin(dot(floor(mid/6.0),float2(269.5,183.3)))*43758.5453);
 float Te=T0*(0.85+0.3*vn);float bl=bk0*(1.0-smoothstep(900.0,1600.0,length(q+o4[i]*0.5-BC)));float fd=smoothstep(0.25,0.6,max(max(F,sn.g),bl));float k=0.2*(0.35+0.65*h1);
 float Td=0.62*cs*(0.9+0.2*vn);
 oS+=k*max(0.0,(h0-hn)-lerp(max(Te,hn0-nn),Td,fd));
 iS+=k*max(0.0,(hn-h0)-lerp(max(Te,nn-hn0),Td,fd));
}
D=clamp(D-oS+iS,-200.0,120.0);float fl=(oS+iS)*3.0;
F=max(F*0.9985,saturate(fl*2.0));
float2 rs=abs(q-S);float2 rc=abs(q-C);
float fe=min(1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y)),1.0-smoothstep(W*0.5-1500.0,W*0.5-200.0,max(rc.x,rc.y)));
D*=lerp(0.97,1.0,fe);F*=lerp(0.97,1.0,fe);
return float3(D,F,fl);
"""
SP=M+"/M_CV_ScrapeSim";SM=EAL.load_asset(SP)
old=None
for e in walk(SM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description")) in ("ScrapeSim","ScrapeSim2"):old=e
ins=cinputs(SM,old);log(f"old node {old.get_editor_property('description')} inputs {list(ins.keys())}")
SM.modify()
if GTEX and ins.get("G"):ins["G"].set_editor_property("texture",GTEX)
NEED=["UV","P","G","Tr","CX","CY","PX","PY","UP","SX","SY","WX","WY","WD","T","DS","DR","VX","VY","TH","YW","TP","WZ","SVX","SVY","FVX","FVY","UX","UY","UZ"]
MPCN={"CX":"SimCX","CY":"SimCY","PX":"SimPX","PY":"SimPY","SX":"ShipX","SY":"ShipY","WX":"WingX","WY":"WingY","WD":"WingDig","DS":"NearDepth","DR":"SandDry","VX":"ShipVX","VY":"ShipVY","TH":"Thrust","YW":"TrailYaw","TP":"TrailPressure","WZ":"WingZ","SVX":"WingSX","SVY":"WingSY","FVX":"WingFX","FVY":"WingFY","UX":"WingUX","UY":"WingUY","UZ":"WingUZ"}
c=node(SM,unreal.MaterialExpressionCustom,-400,600,code=SIM,description="ScrapeSim2",output_type=F3);l=[]
for nm in NEED:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);l.append(ci)
c.set_editor_property("inputs",l)
for i,nm in enumerate(NEED):
    src=ins.get(nm)
    if src is None and nm in MPCN:src=mpin(SM,MPCN[nm],-1400,600+i*110)
    if src is None and nm=="T":src=node(SM,unreal.MaterialExpressionTime,-900,600)
    log(f"  {nm} <- {src.get_name() if src else None} {MEL.connect_material_expressions(src,'',c,nm) if src else False}")
log(f"emissive wired {MEL.connect_material_property(c,'',MP.MP_EMISSIVE_COLOR)}")
old.set_editor_property("description","ScrapeSimOld")
MEL.recompile_material(SM)
try:
    st=MEL.get_statistics(SM);log(f"sim compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
    if st.num_pixel_shader_instructions<=0:log("SIM SHADER DID NOT COMPILE - open M_CV_ScrapeSim and send me the error")
except Exception as ex:log(f"stats {ex}")
log(f"sim saved {EAL.save_loaded_asset(SM)}")
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for i in (0,1):unreal.RenderingLibrary.clear_render_target2d(w,EAL.load_asset(f"{M}/RT_CV_Scrape{i}"),unreal.LinearColor(0,0,0,0))
log("rts cleared")
SWPO="float2 q=(WP+W).xy;float g=(WP+W).z;\nfloat Wd=25600.0;float2 b=float2(CX,CY)-Wd*0.5;float inn=(all(q>=b)&&all(q<b+Wd))?saturate(SO):0.0;\nfloat s=Texture2DSampleLevel(P,PSampler,frac(q/Wd),0).r*inn;\nfloat z=g<-820.0?min(g+s,max(g,-832.0)):g+s;\nreturn W+float3(0,0,z-g);"
n=0
for e in walk(NM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeWPO":NM.modify();e.set_editor_property("code",SWPO);n+=1
MEL.recompile_material(NM);log(f"near ScrapeWPO water clamp {n} saved {EAL.save_loaded_asset(NM)}")
if STEP=="on":set_mpc("ScrapeOn",1.0)
log(f"SCRAPE4 {STEP.upper()} DONE");wd()
