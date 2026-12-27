import os, unreal
STEP=globals().get("STEP","apply")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();CT=unreal.CustomMaterialOutputType
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sandgrains21h.txt");L=[]
def log(m):unreal.log("[CobraVanguard] SANDGRAINS "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
HERE=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","throw21h")
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
def comps():
    out=[];root=None
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is None:continue
        if isinstance(o,unreal.SceneComponent) and root is None and not isinstance(o,unreal.SceneCaptureComponent2D):root=h
        out.append((h,o))
    return out,root
def setvis(prefix,on):
    cs,_=comps();n=0
    for h,o in cs:
        if o.get_name().startswith(prefix):o.modify();ts(o,"visible",on);ts(o,"hidden_in_game",not on);n+=1
    log(f"{prefix} visible={on} ({n})")
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")
if STEP in ("hide","show"):setvis("SandGrains",STEP=="show");save_bp();wd();raise SystemExit
if STEP=="back":setvis("SandGrains",False);setvis("SandSheet",True);save_bp();log("back to throw20 (SandSheet)");wd();raise SystemExit
if STEP=="fwd":setvis("SandGrains",True);setvis("SandSheet",False);save_bp();wd();raise SystemExit
mpc=EAL.load_asset(R+"/Materials/MPC_CV")
names=[str(p.get_editor_property("parameter_name")) for p in mpc.get_editor_property("scalar_parameters")]
MP=[("VX","ShipVX"),("VY","ShipVY"),("WZ","WingZ"),("WD","WingDig"),("DRY","SandDry"),("TT","ThrT"),("CS","ThrCS"),("LD","ThrLD"),("PS","ThrPS"),("PE","ThrPE"),("HX","ThrHX"),("HY","ThrHY"),("HZ","ThrHZ"),("HD","ThrHD"),("HVX","ThrHVX"),("HVY","ThrHVY"),("PX","ThrPX"),("PY","ThrPY"),("PZ","ThrPZ"),("PD","ThrPD"),("PVX","ThrPVX"),("PVY","ThrPVY")]
miss=[n for _,n in MP if n not in names];log(f"mpc missing {miss}")
if miss:log("stopping: 14d values missing");wd();raise SystemExit
COMMON=""
WPO='float gi=floor(E.y*80000.0);float okq=1.0;\n[branch]if(gi>NGV-0.5)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat ci=floor(gi/GPCV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);\nfloat c10=frac(sin(ci*12.9898+782.33)*43758.5453);float pB=step(PAV,c10);float Lc=pB>0.5?LCBV:LCAV;float ac=frac(TT/Lc+c1)*Lc;float tq=TT-ac;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat dd=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;\nfloat zg=(gc>0.5&&WD>0.0)?WZ+WD:Hs.z+0.5*max(dd,0.0);\nfloat V=length(hv);float2 f=V>10.0?hv/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sdn=dot(Hs.xy-P.xy,r)>0.0?1.0:-1.0;float2 ow=r*sdn;\nfloat spI=saturate((V-2500.0)/37500.0);float tqf=saturate((abs(QW)-TW0V)/TWRV);float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*tqf);\nfloat c3=frac(sin(ci*12.9898+234.699)*43758.5453);\n[branch]if(c3>saturate(I*RKV)*lerp(RKSV,1.0,tqf)||I<0.0005)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat on=1.0;float nS=floor(2.0+2.0*saturate((I-0.2)/0.6)+0.5);\nfloat c2=frac(sin(ci*12.9898+156.466)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat clen=clamp(dd*4.0,150.0,600.0);\nfloat2 lp=Hs.xy+hv*(tq-le)-ow*clen*c2+f*(c9-0.5)*80.0;\nfloat3 L0=float3(lp,zg+10.0);\nfloat kf=saturate((V-KF0V)/KF1V);float fwa=lerp(FWLV,FWHV,kf)*lerp(FWSV,1.0,tqf);float upk=lerp(UPLV,UPHV,kf);\nfloat3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*lerp(UPSV,1.0,tqf)*V*(0.35+0.75*pow(c6,0.7)))*VKV;\nfloat Dc=lerp(DCLV,DCHV,c7)*lerp(DCSV,1.0,tqf);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat tau=TAUV;float ts=-tau*log(1.0-u1*(1.0-exp(-Lc/tau)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/0.9);float jr=(15.0+40.0*pow(mm,0.3333))*1.7;\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat hz=step(u3,0.1);\nfloat Dg=hz>0.5?lerp(30.0,120.0,h4):exp(lerp(6.2146,9.1050,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*340.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float xg=wg*max(tg,0.0);float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat vis=on*step(0.0,tg)*step(zg-50.0,pg.z);\nfloat fin=saturate(tg/0.03)*saturate((Lc-ac)/0.2);float kB=pB*saturate((ac-(LCAV-0.2))/0.2);\nfloat3 SN=SUNV;\nfloat H90=clamp(0.16*V,600.0,6000.0);float zf=saturate((pg.z-zg)/H90);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat sf=dot(SN,fw);float so=dot(SN,ow3);float su=SN.z;\nfloat dvf=0.35*(c4-0.5);float dvo=(0.10+0.30*c5)*(0.5+c2)-0.25;float dvu=upk*0.75*(pow(c6,0.7)-0.588);\nfloat ps=(sf*dvf+so*dvo+su*dvu)/max(sqrt(sf*sf*0.0102+so*so*0.01333+su*su*0.00704*(upk*upk/0.1764)),0.01);\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(50.0+0.8*length(off));\nfloat hp=frac(ci*0.6180339);\nfloat Ts=clamp((TS0V+ZFKV*zf+0.40*clamp(ps,-1.5,1.5)+0.18*tanh(sdv*1.5))*(0.82+0.3*hp),0.15,1.1);\nfloat Fc=(0.38+0.80*Ts)*(hz>0.5?1.05:1.12)/0.913;\nfloat3 rv=vg-float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dc=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dc;\nfloat Rw=max(hz>0.5?50.0:10.0,dc*PXAV)*(1.0+(WBRV-1.0)*kB);\nfloat3 sp=seg-dv*dot(seg,dv);float Lp=length(sp)*(0.55+0.9*frac(h5*7.31));float3 ax=Lp>0.01?sp/Lp:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));ax=normalize(ax+ay*(frac(h6*5.3)-0.5)*SJV);ay=normalize(cross(ax,dv));\nfloat al=(hz>0.5?0.10:ALGV)*(1.0+0.8*saturate(1.0-tg/0.25))*min(1.0,Rw/max(Lp,Rw)*1.6+0.3)*fin*(1.0+(WBAV-1.0)*kB);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl=saturate(tr);float pd=length(pg-CP-spp*tl);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl,350.0+450.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));al*=lerp(1.0,saturate((pg.z-zg-GF0V)/GF1V),saturate((tg-0.25)/0.15));al*=saturate((AGXV-ac)/0.2);\n\nif(vis*al<0.002)return float3(P.x,P.y,P.z-100000.0)-W0;\nfloat2 q=float2(U.x,(U.y-0.5)*1.5000+0.5);float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;\nreturn X-W0;\n'
INFO='float gi=floor(E.y*80000.0);float okq=1.0;\n[branch]if(gi>NGV-0.5)return float4(0,0,0,0);\nfloat ci=floor(gi/GPCV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);\nfloat c10=frac(sin(ci*12.9898+782.33)*43758.5453);float pB=step(PAV,c10);float Lc=pB>0.5?LCBV:LCAV;float ac=frac(TT/Lc+c1)*Lc;float tq=TT-ac;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat dd=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;\nfloat zg=(gc>0.5&&WD>0.0)?WZ+WD:Hs.z+0.5*max(dd,0.0);\nfloat V=length(hv);float2 f=V>10.0?hv/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sdn=dot(Hs.xy-P.xy,r)>0.0?1.0:-1.0;float2 ow=r*sdn;\nfloat spI=saturate((V-2500.0)/37500.0);float tqf=saturate((abs(QW)-TW0V)/TWRV);float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*tqf);\nfloat c3=frac(sin(ci*12.9898+234.699)*43758.5453);\n[branch]if(c3>saturate(I*RKV)*lerp(RKSV,1.0,tqf)||I<0.0005)return float4(0,0,0,0);\nfloat on=1.0;float nS=floor(2.0+2.0*saturate((I-0.2)/0.6)+0.5);\nfloat c2=frac(sin(ci*12.9898+156.466)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat clen=clamp(dd*4.0,150.0,600.0);\nfloat2 lp=Hs.xy+hv*(tq-le)-ow*clen*c2+f*(c9-0.5)*80.0;\nfloat3 L0=float3(lp,zg+10.0);\nfloat kf=saturate((V-KF0V)/KF1V);float fwa=lerp(FWLV,FWHV,kf)*lerp(FWSV,1.0,tqf);float upk=lerp(UPLV,UPHV,kf);\nfloat3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*lerp(UPSV,1.0,tqf)*V*(0.35+0.75*pow(c6,0.7)))*VKV;\nfloat Dc=lerp(DCLV,DCHV,c7)*lerp(DCSV,1.0,tqf);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat tau=TAUV;float ts=-tau*log(1.0-u1*(1.0-exp(-Lc/tau)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/0.9);float jr=(15.0+40.0*pow(mm,0.3333))*1.7;\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat hz=step(u3,0.1);\nfloat Dg=hz>0.5?lerp(30.0,120.0,h4):exp(lerp(6.2146,9.1050,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*340.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float xg=wg*max(tg,0.0);float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat vis=on*step(0.0,tg)*step(zg-50.0,pg.z);\nfloat fin=saturate(tg/0.03)*saturate((Lc-ac)/0.2);float kB=pB*saturate((ac-(LCAV-0.2))/0.2);\nfloat3 SN=SUNV;\nfloat H90=clamp(0.16*V,600.0,6000.0);float zf=saturate((pg.z-zg)/H90);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat sf=dot(SN,fw);float so=dot(SN,ow3);float su=SN.z;\nfloat dvf=0.35*(c4-0.5);float dvo=(0.10+0.30*c5)*(0.5+c2)-0.25;float dvu=upk*0.75*(pow(c6,0.7)-0.588);\nfloat ps=(sf*dvf+so*dvo+su*dvu)/max(sqrt(sf*sf*0.0102+so*so*0.01333+su*su*0.00704*(upk*upk/0.1764)),0.01);\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(50.0+0.8*length(off));\nfloat hp=frac(ci*0.6180339);\nfloat Ts=clamp((TS0V+ZFKV*zf+0.40*clamp(ps,-1.5,1.5)+0.18*tanh(sdv*1.5))*(0.82+0.3*hp),0.15,1.1);\nfloat Fc=(0.38+0.80*Ts)*(hz>0.5?1.05:1.12)/0.913;\nfloat3 rv=vg-float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dc=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dc;\nfloat Rw=max(hz>0.5?50.0:10.0,dc*PXAV)*(1.0+(WBRV-1.0)*kB);\nfloat3 sp=seg-dv*dot(seg,dv);float Lp=length(sp)*(0.55+0.9*frac(h5*7.31));float3 ax=Lp>0.01?sp/Lp:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));ax=normalize(ax+ay*(frac(h6*5.3)-0.5)*SJV);ay=normalize(cross(ax,dv));\nfloat al=(hz>0.5?0.10:ALGV)*(1.0+0.8*saturate(1.0-tg/0.25))*min(1.0,Rw/max(Lp,Rw)*1.6+0.3)*fin*(1.0+(WBAV-1.0)*kB);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl=saturate(tr);float pd=length(pg-CP-spp*tl);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl,350.0+450.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));al*=lerp(1.0,saturate((pg.z-zg-GF0V)/GF1V),saturate((tg-0.25)/0.15));al*=saturate((AGXV-ac)/0.2);\nreturn float4(vis*min(al,1.0),Lp/Rw,Fc,min(nS+floor(kB+0.5),4.0)+0.9*h5);\n'
FLIGHT='float gi=floor(E.y*80000.0);float okq=1.0;\n[branch]if(gi>NGV-0.5){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat ci=floor(gi/GPCV);\nfloat c1=frac(sin(ci*12.9898+78.233)*43758.5453);\nfloat c10=frac(sin(ci*12.9898+782.33)*43758.5453);float pB=step(PAV,c10);float Lc=pB>0.5?LCBV:LCAV;float ac=frac(TT/Lc+c1)*Lc;float tq=TT-ac;\nfloat gc=(tq>=CS-0.08&&tq<=LD+0.06)?1.0:0.0;float gp=(gc<0.5&&tq>=PS-0.001&&tq<=PE+0.06)?1.0:0.0;\nfloat3 Hs=gc>0.5?float3(HX,HY,HZ):float3(PX,PY,PZ);float hdp=gc>0.5?HD:PD;float2 hv=gc>0.5?float2(HVX,HVY):float2(PVX,PVY);float le=gc>0.5?LD:PE;\nfloat dd=(gc+gp>0.5&&length(Hs.xy-P.xy)<60000.0)?hdp:0.0;\nfloat zg=(gc>0.5&&WD>0.0)?WZ+WD:Hs.z+0.5*max(dd,0.0);\nfloat V=length(hv);float2 f=V>10.0?hv/V:float2(1,0);float2 r=float2(-f.y,f.x);\nfloat sdn=dot(Hs.xy-P.xy,r)>0.0?1.0:-1.0;float2 ow=r*sdn;\nfloat spI=saturate((V-2500.0)/37500.0);float tqf=saturate((abs(QW)-TW0V)/TWRV);float I=spI*saturate((dd-5.0)/40.0)*saturate(DRY)*(TK0V+(1.0-TK0V)*tqf);\nfloat c3=frac(sin(ci*12.9898+234.699)*43758.5453);\n[branch]if(c3>saturate(I*RKV)*lerp(RKSV,1.0,tqf)||I<0.0005){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat on=1.0;float nS=floor(2.0+2.0*saturate((I-0.2)/0.6)+0.5);\nfloat c2=frac(sin(ci*12.9898+156.466)*43758.5453);\nfloat c4=frac(sin(ci*12.9898+312.932)*43758.5453);float c5=frac(sin(ci*12.9898+391.165)*43758.5453);float c6=frac(sin(ci*12.9898+469.398)*43758.5453);\nfloat c7=frac(sin(ci*12.9898+547.631)*43758.5453);float c8=frac(sin(ci*12.9898+625.864)*43758.5453);float c9=frac(sin(ci*12.9898+704.097)*43758.5453);\nfloat clen=clamp(dd*4.0,150.0,600.0);\nfloat2 lp=Hs.xy+hv*(tq-le)-ow*clen*c2+f*(c9-0.5)*80.0;\nfloat3 L0=float3(lp,zg+10.0);\nfloat kf=saturate((V-KF0V)/KF1V);float fwa=lerp(FWLV,FWHV,kf)*lerp(FWSV,1.0,tqf);float upk=lerp(UPLV,UPHV,kf);\nfloat3 v0=float3(f*V*(fwa+0.35*c4)+ow*V*(0.10+0.30*c5)*(0.5+c2),upk*lerp(UPSV,1.0,tqf)*V*(0.35+0.75*pow(c6,0.7)))*VKV;\nfloat Dc=lerp(DCLV,DCHV,c7)*lerp(DCSV,1.0,tqf);float m0=0.4+0.6*c8;\nfloat u1=D.x;float u2=D.y;float u3=E.x;\nfloat h1=frac(sin(gi*0.7311+u1*91.7)*24634.63);float h2=frac(sin(gi*1.3713+u2*37.3)*43758.55);float h3=frac(sin(gi*2.1171+u3*53.9)*31415.93);\nfloat h4=frac(sin(gi*0.5139+u1*17.1+u2*7.3)*15731.7);float h5=frac(sin(gi*0.9187+u3*29.3)*27183.1);float h6=frac(sin(gi*1.7351+u2*61.7)*35711.3);\nfloat tau=TAUV;float ts=-tau*log(1.0-u1*(1.0-exp(-Lc/tau)));float tg=ac-ts;\nfloat s0=max(length(v0),1.0);float3 dn=v0/s0;\nfloat wc=sqrt(981.0/Dc);float xc=wc*ts;float lcc=xc+log(0.5+0.5*exp(-2.0*xc));\nfloat3 pc=L0+dn*Dc*log(1.0+s0*ts/Dc)-float3(0,0,Dc*lcc);\nfloat3 vc=dn*s0/(1.0+s0*ts/Dc)-float3(0,0,sqrt(981.0*Dc)*tanh(xc));\nfloat xn=wc*ac;float lcn=xn+log(0.5+0.5*exp(-2.0*xn));float3 pcn=L0+dn*Dc*log(1.0+s0*ac/Dc)-float3(0,0,Dc*lcn);\nfloat mm=m0*exp(-ts/0.9);float jr=(15.0+40.0*pow(mm,0.3333))*1.7;\nfloat3 jt=(float3(h1,h2,h3)*2.0-1.0)*jr;\nfloat hz=step(u3,0.1);\nfloat Dg=hz>0.5?lerp(30.0,120.0,h4):exp(lerp(6.2146,9.1050,h4));\nfloat3 g0=vc*(0.85+0.15*u2)+(float3(h4,h5,h6)*2.0-1.0)*340.0;\nfloat sg=max(length(g0),1.0);float3 dg=g0/sg;float wg=sqrt(981.0/Dg);float xg=wg*max(tg,0.0);float lcg=xg+log(0.5+0.5*exp(-2.0*xg));\nfloat3 pg=pc+jt+dg*Dg*log(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,Dg*lcg);\nfloat3 vg=dg*sg/(1.0+sg*max(tg,0.0)/Dg)-float3(0,0,sqrt(981.0*Dg)*tanh(xg));\nfloat vis=on*step(0.0,tg)*step(zg-50.0,pg.z);\nfloat fin=saturate(tg/0.03)*saturate((Lc-ac)/0.2);float kB=pB*saturate((ac-(LCAV-0.2))/0.2);\nfloat3 SN=SUNV;\nfloat H90=clamp(0.16*V,600.0,6000.0);float zf=saturate((pg.z-zg)/H90);\nfloat3 fw=float3(f,0);float3 ow3=float3(ow,0);\nfloat sf=dot(SN,fw);float so=dot(SN,ow3);float su=SN.z;\nfloat dvf=0.35*(c4-0.5);float dvo=(0.10+0.30*c5)*(0.5+c2)-0.25;float dvu=upk*0.75*(pow(c6,0.7)-0.588);\nfloat ps=(sf*dvf+so*dvo+su*dvu)/max(sqrt(sf*sf*0.0102+so*so*0.01333+su*su*0.00704*(upk*upk/0.1764)),0.01);\nfloat3 off=pg-pcn;float sdv=dot(off,SN)/(50.0+0.8*length(off));\nfloat hp=frac(ci*0.6180339);\nfloat Ts=clamp((TS0V+ZFKV*zf+0.40*clamp(ps,-1.5,1.5)+0.18*tanh(sdv*1.5))*(0.82+0.3*hp),0.15,1.1);\nfloat Fc=(0.38+0.80*Ts)*(hz>0.5?1.05:1.12)/0.913;\nfloat3 rv=vg-float3(VX,VY,0);float3 seg=-rv*SHV;\nfloat dc=max(length(pg-CP),1.0);float3 dv=(pg-CP)/dc;\nfloat Rw=max(hz>0.5?50.0:10.0,dc*PXAV)*(1.0+(WBRV-1.0)*kB);\nfloat3 sp=seg-dv*dot(seg,dv);float Lp=length(sp)*(0.55+0.9*frac(h5*7.31));float3 ax=Lp>0.01?sp/Lp:normalize(cross(dv,float3(0,0,1))+float3(0.0001,0,0));float3 ay=normalize(cross(ax,dv));ax=normalize(ax+ay*(frac(h6*5.3)-0.5)*SJV);ay=normalize(cross(ax,dv));\nfloat al=(hz>0.5?0.10:ALGV)*(1.0+0.8*saturate(1.0-tg/0.25))*min(1.0,Rw/max(Lp,Rw)*1.6+0.3)*fin*(1.0+(WBAV-1.0)*kB);\nfloat3 spp=P-CP;float ss=max(dot(spp,spp),1.0);float tr=dot(pg-CP,spp)/ss;float tl=saturate(tr);float pd=length(pg-CP-spp*tl);\nal*=lerp(1.0,smoothstep(150.0+250.0*tl,350.0+450.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));\nal*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));al*=lerp(1.0,saturate((pg.z-zg-GF0V)/GF1V),saturate((tg-0.25)/0.15));al*=saturate((AGXV-ac)/0.2);\nINFO=float4(vis*min(al,1.0),Lp/Rw,Fc,min(nS+floor(kB+0.5),4.0)+0.9*h5);\nif(vis*al<0.002){INFO=float4(0,0,0,0);return float3(P.x,P.y,P.z-100000.0)-W0;}\nfloat2 q=float2(U.x,(U.y-0.5)*1.5000+0.5);float3 X=pg+ax*(-1.5*Rw+q.x*(Lp+(3.0+SBL)*Rw))+ay*(q.y-0.5)*(3.0+2.0*SBW)*Rw;\nreturn X-W0;\n'
OPA='float2 Uq=float2(U.x,(U.y-0.5)*1.5000+0.5);\nfloat KL=Q.y+3.0+SBL;float t=Uq.x*KL-1.5;float y=(Uq.y-0.5)*(3.0+2.0*SBW);float tr=1.0;\nfloat nS=floor(Q.w);float sdw=frac(Q.w);\nfor(int i=0;i<SBN;i++){float fi=float(i);float o=(frac(sin(sdw*91.7+fi*17.13)*43758.55)*2.0-1.0)*SBW;float sh=frac(sin(sdw*37.3+fi*29.71)*24634.6)*SBL;\nfloat tt=t-sh;float dx=max(max(-tt,tt-Q.y*(0.55+0.45*frac(sin(sdw*53.1+fi*11.3)*31415.9))),0.0);float dy=y-o;tr*=1.0-(fi<nS?Q.x:0.0)*exp(-2.2*(dx*dx+dy*dy));}\nreturn 1.0-tr;\n'
KV={'NGV': 36000.0, 'ZFKV': 0.35, 'KF0V': 15000.0, 'KF1V': 15000.0, 'FWLV': 0.65, 'FWHV': 0.65, 'UPLV': 0.75, 'UPHV': 0.7, 'GPCV': 96.0, 'TS0V': 0.28, 'LCAV': 0.5, 'LCBV': 1.6, 'PAV': 0.65, 'WBRV': 1.0, 'WBAV': 1.5, 'RKV': 3.5, 'VKV': 1.0, 'TAUV': 0.2, 'SHV': 0.0065, 'PXAV': 0.0009, 'NCK0V': 0.55, 'NCKWV': 0.15, 'TK0V': 0.35, 'TW0V': 0.1, 'TWRV': 1.05, 'DCLV': 4000.0, 'DCHV': 14000.0, 'ALGV': 0.8, 'RKSV': 0.71, 'FWSV': 0.69, 'UPSV': 0.67, 'DCSV': 0.62, 'SJV': 0.6, 'AGXV': 9.0, 'GF0V': 30.0, 'GF1V': 120.0}
PK={'SBN': 4, 'SBW': 0.35, 'SBL': 7.0}
for k in list(KV):
    g=k[:-1] if k.endswith("V") else k
    KV[k]=float(globals().get(g,KV[k]))
for k in list(PK):PK[k]=globals().get(k,PK[k])
LG=float(globals().get("LG",1.0));PREX=globals().get("PREX",True);MERGE=globals().get("MERGE",True);TPASS=globals().get("TPASS","before")
KBR=float(globals().get("KBR",1.0));KBU=float(globals().get("KBU",0.8));KBF=float(globals().get("KBF",1.0))
BOOST=all(n in names for n in ("PlC_S","PlC_K","PlC_T1")) and globals().get("BOOST",True)
log(f"boost {'on' if BOOST else 'off (plpool values not in MPC)'} KBR {KBR} KBU {KBU} KBF {KBF} merge {MERGE} tpass {TPASS}")
def addboost(c):
    if not BOOST:return c
    kb="float kb=saturate(QS)*(1.0-step(0.5,QK))*saturate(1.0-(TT-QT1)/%.4f);"%KBF
    a="float c3=";assert c.count(a)==1;c=c.replace(a,kb+"\n"+a)
    b="if(c3>saturate(I*RKV)";assert c.count(b)==1;c=c.replace(b,"if(c3>saturate((1.0+%.4f*kb)*I*RKV)"%KBR)
    c2,n=re.subn(r"float upk=lerp\(([^;]*)\);",lambda m:"float upk=lerp(%s)*(1.0+%.4f*kb);"%(m.group(1),KBU),c);assert n==1
    return c2
import re
import math
LI,LS=10.0,unreal.Vector(0.0,-0.88,0.47)
try:
    dls=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    if dls:
        dl=max(dls,key=lambda x:x.light_component.intensity);LI=float(dl.light_component.intensity);fv=dl.get_actor_forward_vector();LS=unreal.Vector(-fv.x,-fv.y,-fv.z)
        log(f"sun {dl.get_name()} {LI} dir {LS}")
    else:log("sun not found, default")
except Exception as ex:log(f"sun read {ex}")
def fill(c):
    for k,v in PK.items():c=c.replace(k,str(int(v)) if k=="SBN" else f"{float(v):.4f}")
    for k,v in KV.items():c=c.replace(k,f"{float(v):.6f}")
    return c.replace("SUNV",f"float3({LS.x:.4f},{LS.y:.4f},{LS.z:.4f})")
log(f"look {KV} {PK} LG {LG}")
MP_=R+"/Materials/M_CV_SandGrains"
dm=EAL.load_asset(MP_) if EAL.does_asset_exist(MP_) else AT.create_asset("M_CV_SandGrains",R+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(dm)
ts(dm,"blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT);ts(dm,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
ts(dm,"two_sided",True);ts(dm,"used_with_static_lighting",False)
w0=node(dm,unreal.MaterialExpressionWorldPosition,-1800,0);ts(w0,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
SRC={"U":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,100,coordinate_index=0),
"D":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,200,coordinate_index=1),
"E":node(dm,unreal.MaterialExpressionTextureCoordinate,-1800,250,coordinate_index=2),
"W0":w0,"P":node(dm,unreal.MaterialExpressionObjectPositionWS,-1800,400),
"CP":node(dm,unreal.MaterialExpressionCameraPositionWS,-1800,650)}
if "PlWs" not in names:log("stopping: PlWs (plpool) missing");wd();raise SystemExit
MP=MP+[("QW","PlWs")]
MPB=MP+([("QS","PlC_S"),("QK","PlC_K"),("QT1","PlC_T1")] if BOOST else [])
for i,(k,nm) in enumerate(MPB):
    c=node(dm,unreal.MaterialExpressionCollectionParameter,-2200,800+i*110);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",nm);SRC[k]=c
INS=['U', 'D', 'E', 'P', 'CP', 'W0', 'VX', 'VY', 'WZ', 'WD', 'DRY', 'TT', 'CS', 'LD', 'PS', 'PE', 'HX', 'HY', 'HZ', 'HD', 'HVX', 'HVY', 'PX', 'PY', 'PZ', 'PD', 'PVX', 'PVY']
INS=INS+["QW"]+(["QS","QK","QT1"] if BOOST else [])
def wire(n_):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300)
ok_=False
if MERGE:
    try:
        c_w=cust(dm,fill(addboost(FLIGHT)),INS,-900,600,"GrainFlight",CT.CMOT_FLOAT3)
        o=unreal.CustomOutput();o.set_editor_property("output_name","INFO");o.set_editor_property("output_type",CT.CMOT_FLOAT4)
        c_w.set_editor_property("additional_outputs",[o]);wire(c_w)
        ok_=MEL.connect_material_expressions(c_w,'INFO',vi,'VS') or MEL.connect_material_expressions(c_w,'INFO',vi,'')
        log(f"merged node, INFO output linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    c_w=cust(dm,fill(addboost(WPO)),INS,-900,600,"GrainFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(addboost(INFO)),INS,-900,300,"GrainInfo",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i)
    ok_=MEL.connect_material_expressions(c_i,'',vi,'VS') or MEL.connect_material_expressions(c_i,'',vi,'')
    log(f"two nodes, interp in {ok_}")
if TPASS=="amb":log(f"translucency after motion blur {ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_AFTER_MOTION_BLUR)}")
else:ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
c_o=cust(dm,fill(OPA),["U","Q"],-400,300,"GrainAlpha",CT.CMOT_FLOAT1)
log(f"opa wires {MEL.connect_material_expressions(SRC['U'],'',c_o,'U')} {MEL.connect_material_expressions(vi,'',c_o,'Q')}")
el=max(LS.z,0.05);KS=LI*(0.25+el)/math.pi
KSKY=float(globals().get("KSKY",0.85));GH0=float(globals().get("GH0",0.15))
log(f"colour: ground behind = its own colour, sky behind = sand hue x sky brightness x KSKY {KSKY}")
EM=("float3 sc=SC"+("/max(View.PreExposure,1e-6)" if PREX else "")+";\nfloat L=max(dot(sc,float3(0.3,0.59,0.11)),1e-6);\nfloat gnd=saturate(((sc.r-sc.b)/L-GH0V)*4.0);\nfloat3 g=sc*Q.z*LGV;\nfloat3 sk=float3(1.39,0.90,0.49)*L*Q.z*KSKYV;\nreturn lerp(sk,g,gnd);\n").replace("LGV",f"{LG:.4f}").replace("KSKYV",f"{KSKY:.4f}").replace("GH0V",f"{GH0:.4f}")
scn=node(dm,unreal.MaterialExpressionSceneColor,-700,-200)
c_e=cust(dm,EM,["SC","Q"],-400,-150,"GrainSceneLit",CT.CMOT_FLOAT3)
log(f"emis wires {MEL.connect_material_expressions(scn,'',c_e,'SC')} {MEL.connect_material_expressions(vi,'',c_e,'Q')}")
df=node(dm,unreal.MaterialExpressionDepthFade,-150,300,fade_distance_default=100.0);MEL.connect_material_expressions(c_o,"",df,"Opacity")
log(f"wire {MEL.connect_material_property(c_e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)} {MEL.connect_material_property(df,'',unreal.MaterialProperty.MP_OPACITY)} {MEL.connect_material_property(c_w,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)}")
MEL.recompile_material(dm);dm.modify();log(f"material saved {EAL.save_loaded_asset(dm,False)}")
try:
    st=MEL.get_statistics(dm);log(f"stats vs {st.num_vertex_shader_instructions} ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats n/a {ex}")
if STEP=="mat":log("material only");wd();raise SystemExit
GLB=os.path.join(HERE,"SM_CV_SandGrainsT.glb")
OLDSM=[EAL.load_asset(p) for p in EAL.list_assets(R+"/Models/SandGrainsT",True,False)]
OLDSM=[a for a in OLDSM if isinstance(a,unreal.StaticMesh)]
if OLDSM and not globals().get("REIMPORT",False):log("mesh exists, not re-imported")
else:
    pass
    t=unreal.AssetImportTask();t.set_editor_property("filename",GLB);t.set_editor_property("destination_path",R+"/Models/SandGrainsT")
    t.set_editor_property("automated",True);t.set_editor_property("replace_existing",True);t.set_editor_property("save",True)
    AT.import_asset_tasks([t]);log(f"imported {list(t.get_editor_property('imported_object_paths'))}")
SM=None
for p in EAL.list_assets(R+"/Models/SandGrainsT",True,False):
    a=EAL.load_asset(p)
    if isinstance(a,unreal.StaticMesh):SM=a
log(f"mesh {SM.get_path_name() if SM else None}")
if SM is None:wd();raise SystemExit
smes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    bs=smes.get_lod_build_settings(SM,0);bs.set_editor_property("use_full_precision_u_vs",True);bs.set_editor_property("recompute_normals",False);bs.set_editor_property("recompute_tangents",False);smes.set_lod_build_settings(SM,0,bs);log("full precision uvs on")
except Exception as ex:log(f"build settings failed {ex}")
try:
    ns=SM.get_editor_property("nanite_settings");ns.set_editor_property("enabled",False);SM.set_editor_property("nanite_settings",ns)
except Exception as ex:log(f"nanite off failed {ex}")
SM.set_material(0,dm)
ts(SM,"positive_bounds_extension",unreal.Vector(60000,60000,12000));ts(SM,"negative_bounds_extension",unreal.Vector(60000,60000,2000))
SM.modify();log(f"mesh saved {EAL.save_loaded_asset(SM,False)} uv channels {smes.get_num_uv_channels(SM,0)} verts {SM.get_num_vertices(0)}")
cs,root=comps();dc=None
for h,o in cs:
    if o.get_name().startswith("SandGrains"):dc=o
if dc is None:
    h,f=SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,new_class=unreal.StaticMeshComponent,blueprint_context=bp))
    SS.rename_subobject(h,unreal.Text("SandGrains"));dc=SDL.get_object(SDL.get_data(h));log("component added")
dc.modify()
ts(dc,"static_mesh",SM);ts(dc,"cast_shadow",False);ts(dc,"bounds_scale",1.0)
ts(dc,"relative_location",unreal.Vector(0,0,0));ts(dc,"relative_rotation",unreal.Rotator(0,0,0));ts(dc,"relative_scale3d",unreal.Vector(1,1,1))
try:dc.set_collision_profile_name("NoCollision")
except Exception:ts(dc,"collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
ts(dc,"generate_overlap_events",False);ts(dc,"affect_distance_field_lighting",False);ts(dc,"visible",True);ts(dc,"hidden_in_game",False)
setvis("SandSheet",False)
save_bp();log("SANDGRAINS 21h DONE");wd()
