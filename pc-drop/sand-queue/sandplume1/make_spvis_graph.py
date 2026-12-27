import sys, os, json
U=sys.argv[1];SD=sys.argv[2]
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(SD,"make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
O=os.path.dirname(os.path.abspath(__file__))
fresh()
def mset(name,pin,x,y):
    n=G["lib_call"](G["MATLIB"],"SetScalarParameterValue",x,y,pure=False)
    n.pin("WorldContextObject",False,"object",subobj=OBJ(),hidden=True)
    n.pin("Collection",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialParameterCollection"),defobj=G["MPC"])
    n.pin("ParameterName",False,"name",default=name);n.pin("ParameterValue",False,"real",sub="float",default="0.0")
    link(pin,n["ParameterValue"]);return n
Y=[600]
def nx():Y[0]+=60;return Y[0]
def gtc(a,c):
    n=M("Greater_DoubleDouble",300,nx(),[("A","d"),("B","d",str(c))],[("ReturnValue","b")]);link(a,n["A"]);return n["ReturnValue"]
tm=G["fn"]("/Script/Engine.GameplayStatics","GetTimeSeconds",0,400,outs=[("ReturnValue","d")])
G["typed_pin"](tm,"WorldContextObject",False,("o",OBJ()),hidden=True);T=tm["ReturnValue"]
g={};chain=[]
for i,nm in enumerate(["PlOn","PlC_K","PlSWT","PlFill","SPOn"]):
    n=getsp(nm,300*i,0);g[nm]=n["ReturnValue"];chain.append(n)
kl=M("Less_DoubleDouble",300,nx(),[("A","d"),("B","d","0.5")],[("ReturnValue","b")]);link(g["PlC_K"],kl["A"])
a0=M("BooleanAND",600,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(gtc(g["PlOn"],0.5),a0["A"]);link(kl["ReturnValue"],a0["B"])
a=M("BooleanAND",600,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(a0["ReturnValue"],a["A"]);link(gtc(g["SPOn"],0.5),a["B"])
s=M("SelectFloat",900,nx(),[("A","d"),("B","d"),("bPickA","b")],[("ReturnValue","d")]);link(T,s["A"]);link(g["PlSWT"],s["B"]);link(a["ReturnValue"],s["bPickA"])
d=M("Subtract_DoubleDouble",900,nx(),[("A","d"),("B","d")],[("ReturnValue","d")]);link(T,d["A"]);link(s["ReturnValue"],d["B"])
lt=M("Less_DoubleDouble",900,nx(),[("A","d"),("B","d","9.5")],[("ReturnValue","b")]);link(d["ReturnValue"],lt["A"])
o0=M("BooleanOR",1100,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(lt["ReturnValue"],o0["A"]);link(gtc(g["PlFill"],0.5),o0["B"])
o=M("BooleanAND",1100,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(o0["ReturnValue"],o["A"]);link(gtc(g["SPOn"],0.5),o["B"])
chain.append(mset("PlSWT",s["ReturnValue"],1500,0))
SMC=G["CLS"]("/Script/Engine.StaticMeshComponent")
vg=G["vget"]("SandPlumeW",("o",SMC),1500,300)
sv=G["fn"]("/Script/Engine.SceneComponent","SetVisibility",1800,0,ins=[("bNewVisibility","b"),("bPropagateToChildren","b","false")],pure=False,target="/Script/Engine.SceneComponent")
link(vg["SandPlumeW"],sv["self"]);link(o["ReturnValue"],sv["bNewVisibility"]);chain.append(sv)
G["chain"](*chain)
emit(os.path.join(O,"spvis_graph.txt"),4800)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"spvis_graph.txt",
 "insert_after":"<WPVIS_LAST>: the last node of the wpvis paste (its SetVisibility on WaterPlume)",
 "break":[["<WPVIS_LAST>","then","<AFTER>","execute"]],
 "links":[["<WPVIS_LAST>","then",chain[0].name,"execute"],[chain[-1].name,"then","<AFTER>","execute"]],
 "note":"If <WPVIS_LAST>.then is unconnected, skip the break and the second link. Needs the SandPlumeW component first (cv_sandplumew1.py STEP apply). 9.5 = longest variant life + 1.5 s.",
 "mpc":["PlSWT","PlFill","SPOn"]},open(os.path.join(O,"spvis_links.json"),"w"),indent=1)
print(chain[0].name,chain[-1].name,len(G["NODES"]))
