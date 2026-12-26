import sys, os, json
U=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__));D0=os.path.dirname(os.path.abspath(__file__))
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
Y=[700]
def m2(fn,a,b,t="d",bd=None):
    Y[0]+=60;ins=[("A","d"),("B","d")] if bd is None else [("A","d"),("B","d",bd)]
    n=M(fn,200+(Y[0]%2000),Y[0],ins,[("ReturnValue",t)]);link(a,n["A"])
    if b is not None:link(b,n["B"])
    return n["ReturnValue"]
def mx(a,b):
    Y[0]+=60;n=M("FMax",300,Y[0],[("A","d"),("B","d")],[("ReturnValue","d")]);link(a,n["A"]);link(b,n["B"]);return n["ReturnValue"]
def mn(a,b):
    Y[0]+=60;n=M("FMin",300,Y[0],[("A","d"),("B","d")],[("ReturnValue","d")]);link(a,n["A"]);link(b,n["B"]);return n["ReturnValue"]
def addc(a,c):
    Y[0]+=60;n=M("Add_DoubleDouble",300,Y[0],[("A","d"),("B","d",str(c))],[("ReturnValue","d")]);link(a,n["A"]);return n["ReturnValue"]
def clamp01(a):
    Y[0]+=60;n=M("FClamp",300,Y[0],[("Value","d"),("Min","d","0.0"),("Max","d","1.0")],[("ReturnValue","d")]);link(a,n["Value"]);return n["ReturnValue"]
def mul(a,b):return m2("Multiply_DoubleDouble",a,b)
def sub(a,b):return m2("Subtract_DoubleDouble",a,b)
d=m2("Greater_DoubleDouble",g["WingDig"],None,"b","5.0")
go=m2("Greater_DoubleDouble",sub(T,g["ThrLD"]),None,"b","0.05")
Y[0]+=60;n=M("BooleanAND",600,Y[0],[("A","b"),("B","b")],[("ReturnValue","b")]);link(d,n["A"]);link(go,n["B"]);st=n["ReturnValue"]
Tm=addc(T,-0.3)
def sc(D,S,E):
    w=clamp01(m2("Multiply_DoubleDouble",addc(D,-5.0),None,"d","0.025"))
    a=mn(addc(E,0.06),T);b=mx(S,Tm);Y[0]+=60;z=M("FMax",300,Y[0],[("A","d"),("B","d","0.0")],[("ReturnValue","d")]);link(sub(a,b),z["A"])
    return mul(w,z["ReturnValue"])
sH=sc(g["ThrHD"],g["ThrCS"],g["ThrLD"]);sP=sc(g["ThrPD"],g["ThrPS"],g["ThrPE"])
ge=m2("GreaterEqual_DoubleDouble",sH,sP,"b")
Y[0]+=60;n=M("BooleanAND",600,Y[0],[("A","b"),("B","b")],[("ReturnValue","b")]);link(st,n["A"]);link(ge,n["B"]);cp=n["ReturnValue"]
hz=m2("Add_DoubleDouble",g["WingZ"],g["WingDig"])
live={"X":g["WingX"],"Y":g["WingY"],"Z":hz,"VX":g["ShipVX"],"VY":g["ShipVY"]}
hd=sel(sel(g["WingDig"],mx(g["WingDig"],g["ThrHD"]),st,900,Y[0]+60),g["ThrHD"],d,1100,Y[0]+60)
outs=[("ThrT",T),("ThrPS",sel(g["ThrCS"],g["ThrPS"],cp,900,1400)),("ThrPE",sel(g["ThrLD"],g["ThrPE"],cp,900,1500)),
      ("ThrCS",sel(T,g["ThrCS"],st,900,1200)),("ThrLD",sel(T,g["ThrLD"],d,900,1300))]
for j,k in enumerate(("X","Y","Z","D","VX","VY")):
    outs.append(("ThrP"+k,sel(g["ThrH"+k],g["ThrP"+k],cp,900,1600+100*j)))
for j,k in enumerate(("X","Y","Z","VX","VY")):
    outs.append(("ThrH"+k,sel(live[k],g["ThrH"+k],d,1100,1600+100*j)))
outs.append(("ThrHD",hd))
for i,(nm,p) in enumerate(outs):chain.append(mset(nm,p,300*(len(names)+i),0))
G["chain"](*chain)
emit(os.path.join(O,"throwhold2_graph.txt"),2800)
first,last=chain[0].name,chain[-1].name
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"throwhold2_graph.txt",
 "step1_remove_14c":"delete every node 14c pasted (the 61 nodes from throwhold_graph.txt), then heal: <BEFORE_14C>.then -> <AFTER_14C>.execute, where BEFORE_14C is the Set SimDT node that fed the 14c chain and AFTER_14C is the node the last 14c Set (ThrHVY) fed",
 "step2_insert_after":"<SET_SHIPVY>: the last SetScalarParameterValue in the tick that writes ShipVY (worker positions 209-227), after WingX/Y/Z, WingDig and ShipVX/VY are all set",
 "break":[["<SET_SHIPVY>","then","<AFTER_SHIPVY>","execute"]],
 "links":[["<BEFORE_14C>","then","<AFTER_14C>","execute"],["<SET_SHIPVY>","then",first,"execute"],[last,"then","<AFTER_SHIPVY>","execute"]],
 "mpc":[o[0] for o in outs]},open(os.path.join(O,"throwhold2_links.json"),"w"),indent=1)
print(first,last,len(G["NODES"]),len(chain))
