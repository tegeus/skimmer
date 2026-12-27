import sys,ast
sys.path.insert(0,'/tmp/p22e');sys.path.insert(1,'/tmp/p23')
import plume_hlsl22e as G
s=open('/tmp/p23/tmpl22.py').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:70],s.count(a));s=s.replace(a,b)
rep('"diag_sandplume22.txt");HERE=os.path.join(PD,"throw22")','"diag_sandplume22e.txt");HERE=os.path.join(PD,"throw22e")')
rep('"[CobraVanguard] SANDPLUME22 "','"[CobraVanguard] SANDPLUME22E "')
i0=s.index('def boost(on):');i1=s.index('if STEP=="boost"')
s=s[:i0]+'''def boost(on):
    nd=gnodes();g=nd.get("GrainFlight")
    if g is None:log("boost check: throw21 node GrainFlight missing");return
    has="float kb=" in str(g.get_editor_property("code"))
    if on:log("wing boost present (built into throw21b)" if has else "wing boost MISSING: run cv_sandgrains21b.py STEP mat (after plpool)")
    else:log("wing boost lives in throw21b: to remove it run cv_sandgrains21b.py with BOOST=False, STEP mat" if has else "no wing boost in throw21")
'''+s[i1:]
rep('WPO=__WPO__\nINFO=__INFO__','WPO='+repr(G.UE_WPO)+'\nINFO='+repr(G.UE_INFO)+'\nFLIGHT='+repr(G.UE_FLIGHT))
rep('OPA=__OPA__','OPA='+repr(G.OPA));rep('KV=__KV__','KV='+repr(dict(G.KV)));rep('PK=__PK__','PK='+repr(dict(G.PK)));rep('F=__F__','F='+repr(G.F))
i0=s.index('c_w=cust(dm,fill(WPO),INS');i1=s.index('c_o=cust(dm,fill(OPA)')
s=s[:i0]+'''MERGE=globals().get("MERGE",True)
def wire(n_):
    w=[MEL.connect_material_expressions(SRC[k],"",n_,k) for k in INS]
    log(f"{n_.get_editor_property('description')}: {sum(w)}/{len(w)} inputs linked")
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300)
ok_=False
if MERGE:
    try:
        c_w=cust(dm,fill(FLIGHT),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3)
        o=unreal.CustomOutput();o.set_editor_property("output_name","INFO");o.set_editor_property("output_type",CT.CMOT_FLOAT4)
        c_w.set_editor_property("additional_outputs",[o]);wire(c_w)
        ok_=MEL.connect_material_expressions(c_w,'INFO',vi,'VS') or MEL.connect_material_expressions(c_w,'INFO',vi,'')
        log(f"merged node, INFO output linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    c_w=cust(dm,fill(WPO),INS,-900,600,"PlumeFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(INFO),INS,-900,300,"PlumeInfo",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i)
    ok_=MEL.connect_material_expressions(c_i,'',vi,'VS') or MEL.connect_material_expressions(c_i,'',vi,'')
    log(f"two nodes, interp in {ok_}")
'''+s[i1:]
rep('miss=[n for n in NEED if n not in names];',open('/tmp/p23/plst.txt').read()+'miss=[n for n in NEED if n not in names];')
rep('"SM_CV_SandPlume.glb"','"SM_CV_SandPlumeT.glb"')
rep('R+"/Models/SandPlume"','R+"/Models/SandPlumeT"',2)
rep('log("SANDPLUME22 DONE")','log("SANDPLUME22E DONE")')
assert '__' not in s.replace('__name__','').replace('__file__','') or True
ast.parse(s);open('/tmp/p22e/cv_sandplume22e.py','w').write(s);print("ok",len(s))
import re;print([m for m in re.findall(r'__[A-Z]+__',s)])
s=open('/tmp/p22e/cv_sandplume22e.py').read()
a='EM=("float3 sc=SC"+("/max(View.PreExposure,1e-6)" if PREX else "")+";\\nfloat sky=saturate(((SC.b-SC.r)/max(dot(SC,float3(0.3,0.59,0.11)),1e-6)-0.05)*3.0);\\nfloat3 g=sc*Q.z*LGV;\\nfloat3 sk=float3(0.70,0.57,0.42)*0.62*KSV*Q.z;\\nreturn lerp(g,sk,sky);\\n").replace("LGV",f"{LG:.4f}").replace("KSV",f"{KS:.4f}")'
assert s.count(a)==1
b='KSK=float(globals().get("KSK",1.0));KLO=float(globals().get("KLO",0.45));KHI=float(globals().get("KHI",1.15))\nlog(f"tan colour KSK {KSK} KLO {KLO} KHI {KHI}")\nEM=("float3 sc=SC"+("/max(View.PreExposure,1e-6)" if PREX else "")+";\\nfloat3 w=float3(0.3,0.59,0.11);\\nfloat3 sk=float3(0.70,0.57,0.42)*0.62*KSV*Q.z;\\nfloat k=clamp(dot(sc*Q.z*LGV,w)/max(dot(sk,w),1e-6),KLOV,KHIV);\\nreturn sk*k;\\n").replace("LGV",f"{LG:.4f}").replace("KSV",f"{KS*KSK:.4f}").replace("KLOV",f"{KLO:.4f}").replace("KHIV",f"{KHI:.4f}")'
s=s.replace(a,b);ast.parse(s);open('/tmp/p22e/cv_sandplume22e.py','w').write(s);print('EM ok')
