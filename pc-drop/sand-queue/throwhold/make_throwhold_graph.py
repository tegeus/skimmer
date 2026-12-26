import sys, os, json
U=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__));D0=O
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(D0,"..","sanddry","make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
O=os.path.dirname(os.path.abspath(__file__))
fresh()
def mset(name,pin,x,y):
    n=G["lib_call"](G["MATLIB"],"SetScalarParameterValue",x,y,pure=False)
    n.pin("WorldContextObject",False,"object",subobj=OBJ(),hidden=True)
    n.pin("Collection",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialParameterCollection"),defobj=G["MPC"])
    n.pin("ParameterName",False,"name",default=name);n.pin("ParameterValue",False,"real",sub="float",default="0.0")
    link(pin,n["ParameterValue"]);return n
def sel(a,b,c,x,y):
    n=M("SelectFloat",x,y,[("A","d"),("B","d"),("bPickA","b")],[("ReturnValue","d")]);link(a,n["A"]);link(b,n["B"]);link(c,n["bPickA"]);return n["ReturnValue"]
tm=G["fn"]("/Script/Engine.GameplayStatics","GetTimeSeconds",0,1400,outs=[("ReturnValue","d")])
G["typed_pin"](tm,"WorldContextObject",False,("o",OBJ()),hidden=True)
T=tm["ReturnValue"]
names=["WingDig","WingX","WingY","WingZ","ShipVX","ShipVY","ThrLD","ThrCS","ThrPS","ThrPE"]+["ThrH"+k for k in ("X","Y","Z","D","VX","VY")]+["ThrP"+k for k in ("X","Y","Z","D","VX","VY")]
g={};chain=[]
for i,nm in enumerate(names):
    n=getsp(nm,300*i,0);g[nm]=n["ReturnValue"];chain.append(n)
d=M("Greater_DoubleDouble",200,700,[("A","d"),("B","d","5.0")],[("ReturnValue","b")]);link(g["WingDig"],d["A"]);d=d["ReturnValue"]
gs=M("Subtract_DoubleDouble",200,900,[("A","d"),("B","d")],[("ReturnValue","d")]);link(T,gs["A"]);link(g["ThrLD"],gs["B"])
go=M("Greater_DoubleDouble",400,900,[("A","d"),("B","d","0.05")],[("ReturnValue","b")]);link(gs["ReturnValue"],go["A"])
st=M("BooleanAND",600,800,[("A","b"),("B","b")],[("ReturnValue","b")]);link(d,st["A"]);link(go["ReturnValue"],st["B"]);st=st["ReturnValue"]
hz=M("Add_DoubleDouble",200,1100,[("A","d"),("B","d")],[("ReturnValue","d")]);link(g["WingZ"],hz["A"]);link(g["WingDig"],hz["B"])
live={"X":g["WingX"],"Y":g["WingY"],"Z":hz["ReturnValue"],"D":g["WingDig"],"VX":g["ShipVX"],"VY":g["ShipVY"]}
outs=[("ThrT",T),("ThrCS",sel(T,g["ThrCS"],st,900,1200)),("ThrLD",sel(T,g["ThrLD"],d,900,1300)),
      ("ThrPS",sel(g["ThrCS"],g["ThrPS"],st,900,1400)),("ThrPE",sel(g["ThrLD"],g["ThrPE"],st,900,1500))]
for j,k in enumerate(("X","Y","Z","D","VX","VY")):
    outs.append(("ThrP"+k,sel(g["ThrH"+k],g["ThrP"+k],st,900,1600+100*j)))
    outs.append(("ThrH"+k,sel(live[k],g["ThrH"+k],d,1100,1600+100*j)))
for i,(nm,p) in enumerate(outs):chain.append(mset(nm,p,300*(len(names)+i),0))
G["chain"](*chain)
emit(os.path.join(O,"throwhold_graph.txt"),2600)
first,last=chain[0].name,chain[-1].name
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"throwhold_graph.txt",
 "insert_after":"the Set SimDT node (slide4b), at the end of the scrape tick chain, so WingDig/WingX/Y/Z/ShipVX/VY are already set this tick",
 "break":[["<SET_SIMDT>","then","<NEXT>","execute"]],
 "links":[["<SET_SIMDT>","then",first,"execute"],[last,"then","<NEXT>","execute"]],
 "mpc_new":[o[0] for o in outs]},open(os.path.join(O,"throwhold_links.json"),"w"),indent=1)
print(first,last,len(G["NODES"]),len(chain))
