import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_slide6.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SLIDE6 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SLIDE6 stop Play first");raise SystemExit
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
if STEP!="off":
    add_mpc("WingPX");add_mpc("WingPY");add_mpc("SimDT",0.0333)
    for _n in ("TrkSX","TrkSY","TrkVX","TrkVY"):add_mpc(_n)
    add_mpc("TrackOn",1.0)
if STEP=="restore":
    import json
    BK=os.path.join(os.path.dirname(OUT),"slide6_display_backup.json")
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK));NM=EAL.load_asset(M+"/M_CV_SandNear");NM.modify()
    for e in walk(NM):
        if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description")) in b:e.set_editor_property("code",b[str(e.get_editor_property("description"))]);log(f"restored {e.get_editor_property('description')}")
    SM2=EAL.load_asset(M+"/M_CV_Sand")
    for e in walk(SM2):
        if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="TrackTint":
            src=cinputs(SM2,e).get("Cb");SM2.modify();log(f"far base colour back to {src.get_name() if src else None} {MEL.connect_material_property(src,'',MP.MP_BASE_COLOR) if src else False}")
            e.set_editor_property("description","TrackTintOff");MEL.recompile_material(SM2);log(f"M_CV_Sand saved {EAL.save_loaded_asset(SM2)}")
    MEL.recompile_material(NM);log(f"near restored saved {EAL.save_loaded_asset(NM)} - now set MPC TrackOn 0 and run ../slide5/cv_slide5.py (STEP apply) to restore the sim");wd();raise SystemExit
if STEP=="off":
    set_mpc("ScrapeOn",0.0);log("SLIDE6 OFF DONE");wd();raise SystemExit
NM=EAL.load_asset(M+"/M_CV_SandNear");GSL=None;GTEX=None
for e in walk(NM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="NearPatch":
        _ls=str(e.get_editor_property("code")).splitlines();_gi=[i for i,l in enumerate(_ls) if l.startswith("#define GS(")][0]
        GSL="\n".join([l for l in _ls[:_gi] if l.strip()]+[_ls[_gi]])
        GTEX=cinputs(NM,e).get("G").get_editor_property("texture")
log(f"ground macro from NearPatch: {GSL}");log(f"ground tex {GTEX.get_path_name() if GTEX else None}")
if STEP=="tintrestore":
    TQ=[("float fl=saturate(s.b*0.3)*inn;","float fl=saturate(s.b*0.8)*inn;"),("float st=frac(dot(q,dd)/150.0-T*2.0+sin(dot(q,float2(-dd.y,dd.x))/70.0)*0.6);","float st=frac(dot(q,dd)/18.0-T*2.5+sin(dot(q,float2(-dd.y,dd.x))/7.0)*0.6);"),("return c*(1.0+(sw-0.5)*0.45*fl);","return c*(1.0+(sw-0.5)*0.22*fl);")]
    for e in walk(NM):
        if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeTint":
            cd=str(e.get_editor_property("code"))
            for a0,b0 in TQ:cd=cd.replace(a0,b0)
            NM.modify();e.set_editor_property("code",cd)
    MEL.recompile_material(NM);log(f"tint restored saved {EAL.save_loaded_asset(NM)}");wd();raise SystemExit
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
float2 Ap=float2(PWX,PWY);float2 dA=A-Ap;float dl=length(dA);
bool okp=dl>1.0&&dl<3000.0&&dl<V*0.2+200.0;
float2 u=okp?dA/dl:(V>1.0?normalize(lerp(Fv,vv/V,saturate(V/600.0))):Fv);
float swl=okp?dl+50.0:min(V*0.034+50.0,1500.0);
if(UZ>0.0&&dry>0.01&&WD>2.0&&length(dxy)<swl+1500.0){
 float2 nI=-Sv-u*dot(-Sv,u);float nl=length(nI);
 float2 pr=float2(-u.y,u.x);nI=nl>0.05?nI/nl:pr*(dot(pr,-Sv)>=0.0?1.0:-1.0);
 float rd=degrees(acos(saturate(UZ)));float kb=saturate((rd-15.0)/35.0);
 float pc=saturate(WD/120.0);float mv=lerp(0.35,1.0,saturate(V/2000.0));
 float Wb=lerp(620.0,320.0,kb)*(0.6+0.4*pc)*mv;float dmax=lerp(95.0,150.0,kb)*sqrt(pc)*mv;
 float s=dot(dxy,u);float l=dot(dxy,nI);
 float nz=sin(q.x*0.031+sin(q.y*0.027)*2.0)*sin(q.y*0.043+q.x*0.019);
 float c=lerp(0.32,0.5,kb);float ex=lerp(4.0,1.15,kb);float ht=0.5*lerp(0.6,1.0,kb);float hi=0.5*lerp(1.3,1.0,kb);
 float xl=l/(Wb*(1.0+0.08*nz));
 if(s>=-swl-150.0&&s<=150.0){
  float hh=xl<c?ht:hi;float ax=abs(xl-c);
  if(ax<hh){float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))*(1.0+0.12*nz)*dry;if(tg<-1.0){if(D>tg)D=tg;F=max(F,saturate(-tg/30.0));}}
  else{
   float ed=(xl<c?(c-ht)-xl:xl-(c+hi))*Wb;float bw2=lerp(150.0,120.0,kb)+0.5*dmax;
   float bb=saturate(1.0-abs(ed-0.4*bw2)/(0.6*bw2));bb=bb*bb*(3.0-2.0*bb);
   float h=min(0.4*dmax*bb*(xl<c?1.3:0.8)*(0.75+0.25*nz),120.0)*dry;
   if(h>0.0&&D>-10.0){D=max(D,h);F=max(F,0.5*bb);}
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
float scd=clamp(max(DT,0.004)/0.05,0.08,1.0);float Bd=0.0;float Fin=0.0;
float oS=0.0;float iS=0.0;
float Fl=0.0;
float2 o8[8]={float2(cs,0),float2(-cs,0),float2(0,cs),float2(0,-cs),float2(cs,cs),float2(cs,-cs),float2(-cs,cs),float2(-cs,-cs)};
for(int i=0;i<8;i++){
 float dg=i>=4?1.41421:1.0;float kw=i>=4?0.5:0.75;
 float2 z=q+o8[i];float3 sn=RD(z);float nn=NAT(z);float hn=nn+sn.r;
 float2 mq=q+o8[i]*0.5;float2 mid=floor(mq/12.5+0.25);
 float h1=frac(sin(dot(mid+tb*0.37,float2(127.1,311.7)))*43758.5453);
 float vn=frac(sin(dot(floor(mid/12.0),float2(269.5,183.3)))*43758.5453);
 float2 rp=mq/700.0+3.3*float2(1.0,1.7);float2 ri=floor(rp);float2 rq=frac(rp);rq=rq*rq*(3.0-2.0*rq);
 float rl=lerp(lerp(frac(sin(dot(ri,float2(127.1,311.7)))*43758.5453),frac(sin(dot(ri+float2(1,0),float2(127.1,311.7)))*43758.5453),rq.x),lerp(frac(sin(dot(ri+float2(0,1),float2(127.1,311.7)))*43758.5453),frac(sin(dot(ri+float2(1,1),float2(127.1,311.7)))*43758.5453),rq.x),rq.y);
 float Te=T0*(0.85+0.3*vn)*dg;float bl=bk0*(1.0-smoothstep(900.0,1600.0,length(mq-BC)));float Fh=h0>=hn?F:sn.g;float Dh=h0>=hn?D:sn.r;float fd=smoothstep(0.25,0.6,max(Fh,bl))*saturate((Dh+60.0)/20.0);float k=lerp(0.2*(0.35+0.65*h1),0.24,fd)*scd*kw;
 float Td=0.4877*cs*(0.9+0.2*vn)*(1.0+0.32*(rl-0.5))*dg;
 float fo=k*max(0.0,(h0-hn)-lerp(max(Te,hn0-nn),Td,fd));float fi=k*max(0.0,(hn-h0)-lerp(max(Te,nn-hn0),Td,fd));
 oS+=fo;iS+=fi;Bd+=fd*(fo+fi);if(fi>0.0)Fin=max(Fin,sn.g);
 float hl=frac(sin(dot(mid*1.3+tb*0.71,float2(91.7,47.3)))*43758.5453);if(hl<0.25*scd)Fl=max(Fl,sn.g*0.85);
}
D=clamp(D-oS+iS,-320.0,160.0);float fl=Bd/scd;
float2 lp=q/450.0;float2 li=floor(lp);float2 lq=frac(lp);lq=lq*lq*(3.0-2.0*lq);
#define LH(o) frac(sin(dot(li+(o),float2(127.1,311.7)))*43758.5453)
float lob=saturate((lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y)-0.5)*1.6+0.5);
F=max(F*pow(0.99,scd),max(min(saturate(iS/scd*0.6*(0.15+1.7*lob)),Fin*0.98),Fl));
float2 rs=abs(q-S);float2 rc=abs(q-C);
float fe=min(1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y)),1.0-smoothstep(W*0.5-1500.0,W*0.5-200.0,max(rc.x,rc.y)));
float hq=frac(sin(dot(q+tb*1.37,float2(12.9898,78.233)))*43758.5453);
float M=saturate(max(abs(s0.b)-(hq<scd/3.2?0.004:0.0),saturate(fl*0.3)));
D*=lerp(0.97,1.0,fe);F*=lerp(0.97,1.0,fe);M*=lerp(0.97,1.0,fe);
return float3(D,F,fl*0.3>0.05?-max(M,0.01):M);
"""
SP=M+"/M_CV_ScrapeSim";SM=EAL.load_asset(SP)
old=None
for e in walk(SM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description")) in ("ScrapeSim","ScrapeSim2"):old=e
ins=cinputs(SM,old);log(f"old node {old.get_editor_property('description')} inputs {list(ins.keys())}")
SM.modify()
if GTEX and ins.get("G"):ins["G"].set_editor_property("texture",GTEX)
NEED=["DT","PWX","PWY","UV","P","G","Tr","CX","CY","PX","PY","UP","SX","SY","WX","WY","WD","T","DS","DR","VX","VY","TH","YW","TP","WZ","SVX","SVY","FVX","FVY","UX","UY","UZ"]
MPCN={"DT":"SimDT","PWX":"WingPX","PWY":"WingPY","CX":"SimCX","CY":"SimCY","PX":"SimPX","PY":"SimPY","SX":"ShipX","SY":"ShipY","WX":"WingX","WY":"WingY","WD":"WingDig","DS":"NearDepth","DR":"SandDry","VX":"ShipVX","VY":"ShipVY","TH":"Thrust","YW":"TrailYaw","TP":"TrailPressure","WZ":"WingZ","SVX":"WingSX","SVY":"WingSY","FVX":"WingFX","FVY":"WingFY","UX":"WingUX","UY":"WingUY","UZ":"WingUZ"}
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

AT=unreal.AssetToolsHelpers.get_asset_tools()
def cust(m,code,ins,x,y,d):
    c=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=F3);l=[]
    for nm in ins:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);l.append(ci)
    c.set_editor_property("inputs",l);return c
RTT=[]
for i in (0,1):
    pth=f"{M}/RT_CV_Track{i}"
    rt=EAL.load_asset(pth) if EAL.does_asset_exist(pth) else AT.create_asset(f"RT_CV_Track{i}",M,unreal.TextureRenderTarget2D,unreal.TextureRenderTargetFactoryNew())
    for kk,vv in (("size_x",512),("size_y",512),("render_target_format",unreal.TextureRenderTargetFormat.RTF_RG16F),("clear_color",unreal.LinearColor(0,0,0,0)),("address_x",unreal.TextureAddress.TA_WRAP),("address_y",unreal.TextureAddress.TA_WRAP)):ts(rt,kk,vv)
    log(f"RT_CV_Track{i} saved {EAL.save_loaded_asset(rt)}");RTT.append(rt)
TSIM=GSL+r"""
float W=102400.0;
#define TC(sx,sy,vx,vy) (float2(sx,sy)-(length(float2(vx,vy))>0.001?normalize(float2(vx,vy)):float2(1,0))*25000.0*saturate(length(float2(vx,vy))/10000.0))
if(CP>0.5)return float3(Texture2DSampleLevel(P,PSampler,UV,0).rg,0);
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
float k=(GS(q)<-800.0?0.0:1.0)*saturate(SO)*saturate(TO);
return float3(R*k,Gg*k,0);
"""
TP=M+"/M_CV_TrackSim"
if EAL.does_asset_exist(TP):
    TM=EAL.load_asset(TP);TM.modify()
    for e in walk(TM):
        if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="TrackSim":e.set_editor_property("code",TSIM);log("track sim code updated")
else:
    TM=AT.create_asset("M_CV_TrackSim",M,unreal.Material,unreal.MaterialFactoryNew());ts(TM,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
    tc=cust(TM,TSIM,["UV","P","S","G","CP","SX","SY","VX","VY","PSX","PSY","PVX","PVY","CX","CY","DT","SO","TO","T"],-400,0,"TrackSim")
    MEL.connect_material_expressions(node(TM,unreal.MaterialExpressionTextureCoordinate,-900,-400),"",tc,"UV")
    pt=node(TM,unreal.MaterialExpressionTextureObjectParameter,-900,-300,parameter_name="Prev",texture=RTT[0]);ts(pt,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(pt,"",tc,"P")
    so=node(TM,unreal.MaterialExpressionTextureObject,-900,-200,texture=EAL.load_asset(M+"/RT_CV_Scrape0"));ts(so,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(so,"",tc,"S")
    go=node(TM,unreal.MaterialExpressionTextureObject,-900,-100,texture=GTEX);ts(go,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(go,"",tc,"G")
    MEL.connect_material_expressions(node(TM,unreal.MaterialExpressionScalarParameter,-900,0,parameter_name="Copy",default_value=0.0),"",tc,"CP")
    for ii,(pn_,mn) in enumerate((("SX","ShipX"),("SY","ShipY"),("VX","ShipVX"),("VY","ShipVY"),("PSX","TrkSX"),("PSY","TrkSY"),("PVX","TrkVX"),("PVY","TrkVY"),("CX","SimCX"),("CY","SimCY"),("DT","SimDT"),("SO","ScrapeOn"),("TO","TrackOn"))):
        MEL.connect_material_expressions(mpin(TM,mn,-1400,-400+ii*110),"",tc,pn_)
    MEL.connect_material_expressions(node(TM,unreal.MaterialExpressionTime,-900,300),"",tc,"T")
    log(f"track emissive wired {MEL.connect_material_property(tc,'',MP.MP_EMISSIVE_COLOR)}")
MEL.recompile_material(TM)
try:
    st=MEL.get_statistics(TM);log(f"track compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
    if st.num_pixel_shader_instructions<=0:log("TRACK SHADER DID NOT COMPILE - open M_CV_TrackSim and send me the error")
except Exception as ex:log(f"stats {ex}")
log(f"track sim saved {EAL.save_loaded_asset(TM)}")
for nm,prev,cp in (("MI_CV_TrackA",RTT[0],0.0),("MI_CV_TrackB",RTT[1],1.0)):
    pth=f"{M}/{nm}"
    mi=EAL.load_asset(pth) if EAL.does_asset_exist(pth) else AT.create_asset(nm,M,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mi.modify();MEL.set_material_instance_parent(mi,TM)
    MEL.set_material_instance_texture_parameter_value(mi,'Prev',prev);MEL.set_material_instance_scalar_parameter_value(mi,'Copy',cp)
    MEL.update_material_instance(mi)
    try:log(f"{nm} prev {MEL.get_material_instance_texture_parameter_value(mi,'Prev').get_name()} copy {MEL.get_material_instance_scalar_parameter_value(mi,'Copy')}")
    except Exception as ex:log(f"{nm} readback {ex}")
    log(f"{nm} saved {EAL.save_loaded_asset(mi)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for rt in RTT:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
SM2=EAL.load_asset(M+"/M_CV_Sand")
FAR=r"""float2 q=WP.xy;float TW=102400.0;float2 tvv=float2(VX,VY);float tvl=length(tvv);float2 tC=float2(SX,SY)-(tvl>0.001?tvv/tvl:float2(1,0))*25000.0*saturate(tvl/10000.0);
float2 tb2=tC-TW*0.5;float2 tcd=abs(q-tC);float tin=((all(q>=tb2+400.0)&&all(q<tb2+TW-400.0))?saturate(SO)*saturate(TO):0.0)*(1.0-smoothstep(TW*0.5-8000.0,TW*0.5-400.0,max(tcd.x,tcd.y)));
float2 tk=Texture2DSampleLevel(TK,TKSampler,frac(q/TW),0).rg*tin;
float3 c=Cb*lerp(float3(1,1,1),float3(0.93,0.905,0.87),smoothstep(0.0,0.45,tk.r));
return c*lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8);"""
fx={str(e.get_editor_property("description")):e for e in walk(SM2) if isinstance(e,unreal.MaterialExpressionCustom)}
SM2.modify()
if "TrackTint" in fx:fx["TrackTint"].set_editor_property("code",FAR);log("far TrackTint code updated")
else:
    b0=MEL.get_material_property_input_node(SM2,MP.MP_BASE_COLOR);log(f"far basecolor source {b0.get_name() if b0 else None}")
    if b0:
        ft=cust(SM2,FAR,["Cb","WP","TK","SX","SY","VX","VY","SO","TO"],-1200,-2400,"TrackTint")
        MEL.connect_material_expressions(b0,"",ft,"Cb")
        MEL.connect_material_expressions(node(SM2,unreal.MaterialExpressionWorldPosition,-1800,-2400),"",ft,"WP")
        to=node(SM2,unreal.MaterialExpressionTextureObject,-1800,-2300,texture=RTT[0]);ts(to,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(to,"",ft,"TK")
        for ii,(pn_,mn) in enumerate((("SX","ShipX"),("SY","ShipY"),("VX","ShipVX"),("VY","ShipVY"),("SO","ScrapeOn"),("TO","TrackOn"))):MEL.connect_material_expressions(mpin(SM2,mn,-2200,-2400+ii*110),"",ft,pn_)
        log(f"far TrackTint wired {MEL.connect_material_property(ft,'',MP.MP_BASE_COLOR)}")
MEL.recompile_material(SM2)
try:
    st=MEL.get_statistics(SM2);log(f"far compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
    if st.num_pixel_shader_instructions<=0:log("M_CV_Sand DID NOT COMPILE - send me the error")
except Exception as ex:log(f"stats {ex}")
log(f"M_CV_Sand saved {EAL.save_loaded_asset(SM2)}")
TINT0=r"""float2 q=WP.xy;
float Wd=25600.0;float2 b=float2(CX,CY)-Wd*0.5;float inn=(all(q>=b)&&all(q<b+Wd))?saturate(SO):0.0;
#define SD(z) Texture2DSampleLevel(P,PSampler,frac((z)/Wd),0)
float e=25.0;float3 s=SD(q).rgb;
float lap=(SD(q+float2(e,0)).r+SD(q-float2(e,0)).r+SD(q+float2(0,e)).r+SD(q-float2(0,e)).r-4.0*s.r)/(e*e)*inn;
float f=s.g*inn;float dpt=saturate(-s.r/60.0);
float m=smoothstep(0.0,0.45,abs(s.b))*inn;
"""+"""float TW=102400.0;float2 tvv=float2(VX,VY);float tvl=length(tvv);float2 tC=float2(SX,SY)-(tvl>0.001?tvv/tvl:float2(1,0))*25000.0*saturate(tvl/10000.0);\nfloat2 tb2=tC-TW*0.5;float2 tcd=abs(q-tC);float tin=((all(q>=tb2+400.0)&&all(q<tb2+TW-400.0))?saturate(SO)*saturate(TO):0.0)*(1.0-smoothstep(TW*0.5-8000.0,TW*0.5-400.0,max(tcd.x,tcd.y)));\nfloat2 tk=Texture2DSampleLevel(TK,TKSampler,frac(q/TW),0).rg*tin;\nfloat2 rsh=abs(q-float2(SX,SY));float2 rcw=abs(q-float2(CX,CY));\nfloat wsim=inn*(1.0-smoothstep(14000.0,16500.0,max(rsh.x,rsh.y)))*(1.0-smoothstep(Wd*0.5-2500.0,Wd*0.5-300.0,max(rcw.x,rcw.y)));\nm=lerp(smoothstep(0.0,0.45,tk.r),m,wsim);
float flo=(s.b<0.0?1.0:0.0)*smoothstep(0.2,0.7,s.g)*inn;
float3 c=Cb*lerp(float3(1,1,1),float3(0.95,0.93,0.91),f*dpt*0.7);
c*=lerp(float3(1,1,1),float3(0.93,0.905,0.87),m);
c*=lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8*(1.0-wsim));
c*=1.0-clamp(lap*14.0,-0.10,0.10)*(0.3+0.7*m)*inn;
float2 dd=Ng.xy;dd=dd/(length(dd)+0.0001);
float a=dot(q,dd);float w=dot(q,float2(-dd.y,dd.x));
float sw=(0.5+0.5*sin(w/22.0+3.0*sin(w/97.0)))*(0.6+0.4*sin(a/60.0-T*12.0));
float3 oc=c*(1.0+(sw-0.5)*0.24*flo);
"""
TDBG="if(DBG>1.5)return float3(saturate(DTV*20.0),saturate(DTV*20.0),0.0);\nif(DBG>0.5)return float3(saturate(s.g),max(flo,m*0.3),saturate(abs(s.r)/100.0))*inn+Cb*0.15;\n"
NRM5=r"""float2 q=WP.xy;
float Wd=25600.0;float2 b=float2(CX,CY)-Wd*0.5;float inn=(all(q>=b)&&all(q<b+Wd))?saturate(SO):0.0;
#define SD(z) Texture2DSampleLevel(P,PSampler,frac((z)/Wd),0)
float e=25.0;float gx=(SD(q+float2(e,0)).r-SD(q-float2(e,0)).r)/(2.0*e)*inn;float gy=(SD(q+float2(0,e)).r-SD(q-float2(0,e)).r)/(2.0*e)*inn;
float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;
"""+"""float TW=102400.0;float2 tvv=float2(VX,VY);float tvl=length(tvv);float2 tC=float2(SX,SY)-(tvl>0.001?tvv/tvl:float2(1,0))*25000.0*saturate(tvl/10000.0);\nfloat2 tb2=tC-TW*0.5;float2 tcd=abs(q-tC);float tin=((all(q>=tb2+400.0)&&all(q<tb2+TW-400.0))?saturate(SO)*saturate(TO):0.0)*(1.0-smoothstep(TW*0.5-8000.0,TW*0.5-400.0,max(tcd.x,tcd.y)));\nfloat2 tk=Texture2DSampleLevel(TK,TKSampler,frac(q/TW),0).rg*tin;\nfloat2 rsh=abs(q-float2(SX,SY));float2 rcw=abs(q-float2(CX,CY));\nfloat wsim=inn*(1.0-smoothstep(14000.0,16500.0,max(rsh.x,rsh.y)))*(1.0-smoothstep(Wd*0.5-2500.0,Wd*0.5-300.0,max(rcw.x,rcw.y)));\nm=lerp(smoothstep(0.0,0.45,tk.r),m,wsim);float kr=1.0+1.5*m;
float3 nb=normalize(Nb);float3 ng=normalize(Ng);
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,0.85*m));nw=normalize(nw+float3(-gx*kr,-gy*kr,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
float3 n2=normalize(lerp(nb,ng,0.85*m));return normalize(n2+float3(-gx*kr,-gy*kr,0));"""
import json
BK=os.path.join(os.path.dirname(OUT),"slide6_display_backup.json")
cx={str(e.get_editor_property("description")):e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionCustom)}
tn=cx.get("ScrapeTint");nn=cx.get("ScrapeNormal");gn=cx.get("NearGroundNormal")
log(f"tint {tn is not None} normal {nn is not None} groundnormal {gn is not None}")
if tn and nn:
    if not os.path.exists(BK):json.dump({"ScrapeTint":str(tn.get_editor_property("code")),"ScrapeNormal":str(nn.get_editor_property("code"))},open(BK,"w"));log("display backup written")
    NM.modify()
    def addin(e,nm):
        l=list(e.get_editor_property("inputs"));names=[str(c.get_editor_property("input_name")) for c in l]
        if nm not in names:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);l.append(ci);e.set_editor_property("inputs",l)
    tnames=[str(c.get_editor_property("input_name")) for c in tn.get_editor_property("inputs")]
    tcode=TINT0+(TDBG if ("DBG" in tnames and "DTV" in tnames) else "")+"return oc;"
    nsrc=cinputs(NM,nn).get("Nb")
    tko=node(NM,unreal.MaterialExpressionTextureObject,-3200,-2100,texture=RTT[0]);ts(tko,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    ngsrc=gn if gn else nsrc
    log(f"Ng source {'NearGroundNormal' if gn else 'Nb (no ripple wipe)'}")
    for e,code in ((tn,tcode),(nn,NRM5)):
        addin(e,"Ng");[addin(e,_n) for _n in ("TK","SX","SY","VX","VY","TO")];e.set_editor_property("code",code)
        log(f"  TK {MEL.connect_material_expressions(tko,'',e,'TK')}")
        for _p,_m in (("SX","ShipX"),("SY","ShipY"),("VX","ShipVX"),("VY","ShipVY"),("TO","TrackOn")):log(f"  {_p} {MEL.connect_material_expressions(mpin(NM,_m,-3000,-2000),'',e,_p)}")
        log(f"{e.get_editor_property('description')} Ng wired {MEL.connect_material_expressions(ngsrc,'',e,'Ng') if ngsrc else False}")
    MEL.recompile_material(NM)
    try:
        st=MEL.get_statistics(NM);log(f"near compile stats ps {st.num_pixel_shader_instructions} vs {st.num_vertex_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log("NEAR SHADER DID NOT COMPILE - open M_CV_SandNear and send me the error")
    except Exception as ex:log(f"stats {ex}")
    log(f"near display saved {EAL.save_loaded_asset(NM)}")
if STEP=="on":set_mpc("ScrapeOn",1.0)
log(f"SLIDE6 {STEP.upper()} DONE");wd()
