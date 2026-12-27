import sys, os, json
U=sys.argv[1];SD=sys.argv[2];OUTD=sys.argv[3]
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(SD,"make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
fresh()
def mset(name,pin,x,y):
    n=G["lib_call"](G["MATLIB"],"SetScalarParameterValue",x,y,pure=False)
    n.pin("WorldContextObject",False,"object",subobj=OBJ(),hidden=True)
    n.pin("Collection",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialParameterCollection"),defobj=G["MPC"])
    n.pin("ParameterName",False,"name",default=name);n.pin("ParameterValue",False,"real",sub="float",default="0.0")
    link(pin,n["ParameterValue"]);return n
Y=[600]
def nx():Y[0]+=60;return Y[0]
def cmp(f,a,c):
    n=M(f,300,nx(),[("A","d"),("B","d",str(c))],[("ReturnValue","b")]);link(a,n["A"]);return n["ReturnValue"]
tm=G["fn"]("/Script/Engine.GameplayStatics","GetTimeSeconds",0,400,outs=[("ReturnValue","d")])
G["typed_pin"](tm,"WorldContextObject",False,("o",OBJ()),hidden=True);T=tm["ReturnValue"]
g={};chain=[]
for i,nm in enumerate(["WingDig","ThrLD","PlOn","PlC_K","PlST"]):
    n=getsp(nm,300*i,0);g[nm]=n["ReturnValue"];chain.append(n)
d1=M("Subtract_DoubleDouble",600,nx(),[("A","d"),("B","d")],[("ReturnValue","d")]);link(T,d1["A"]);link(g["ThrLD"],d1["B"])
og=M("BooleanOR",800,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(cmp("Greater_DoubleDouble",g["WingDig"],0.5),og["A"]);link(cmp("Less_DoubleDouble",d1["ReturnValue"],2.2),og["B"])
a=M("BooleanAND",600,nx(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(cmp("Greater_DoubleDouble",g["PlOn"],0.5),a["A"]);link(cmp("Less_DoubleDouble",g["PlC_K"],0.5),a["B"])
s=M("SelectFloat",900,nx(),[("A","d"),("B","d"),("bPickA","b")],[("ReturnValue","d")]);link(T,s["A"]);link(g["PlST"],s["B"]);link(a["ReturnValue"],s["bPickA"])
d2=M("Subtract_DoubleDouble",900,nx(),[("A","d"),("B","d")],[("ReturnValue","d")]);link(T,d2["A"]);link(s["ReturnValue"],d2["B"])
chain.append(mset("PlST",s["ReturnValue"],1500,0))
SMC=G["CLS"]("/Script/Engine.StaticMeshComponent")
for k,(comp,vis) in enumerate((("SandGrains",og["ReturnValue"]),("SandPlume",cmp("Less_DoubleDouble",d2["ReturnValue"],11.5)))):
    vg=G["vget"](comp,("o",SMC),1500+600*k,300)
    sv=G["fn"]("/Script/Engine.SceneComponent","SetVisibility",1800+600*k,0,ins=[("bNewVisibility","b"),("bPropagateToChildren","b","false")],pure=False,target="/Script/Engine.SceneComponent")
    link(vg[comp],sv["self"]);link(vis,sv["bNewVisibility"]);chain.append(sv)
G["chain"](*chain)
emit(os.path.join(OUTD,"sandvis_graph.txt"),3800)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"sandvis_graph.txt",
 "insert_after":"<LAST>: the last node of the plpool paste (its Set PlWs), or the last node of the wpvis paste if wpvis is installed",
 "break":[["<LAST>","then","<AFTER>","execute"]],
 "links":[["<LAST>","then",chain[0].name,"execute"],[chain[-1].name,"then","<AFTER>","execute"]],
 "note":"If <LAST>.then is unconnected, skip the break and the second link. Needs the SandGrains and SandPlume components and MPC PlST (cv_sandplume22b.py STEP apply adds PlST).",
 "mpc":["PlST"]},open(os.path.join(OUTD,"sandvis_links.json"),"w"),indent=1)
print(chain[0].name,chain[-1].name,len(G["NODES"]))
