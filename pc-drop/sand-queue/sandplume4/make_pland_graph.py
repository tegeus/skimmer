import sys, os, json
U=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__))
SD=sys.argv[2] if len(sys.argv)>2 else os.path.join(U,"..","sand","queue","sanddry")
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(SD,"make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
O=os.path.dirname(os.path.abspath(__file__))
fresh()
G["TYPES"]["s"]=("string","",None)
NS=16;CH=0.5
LV0=1500.0;LV1=6000.0;KL=-0.3

F=["X0","Y0","DX","DY","VX","VY","W","T0","T1","S","Z","K"]
STR="/Script/Engine.KismetStringLibrary"
def mset(name,pin,x,y,namepin=None):
    n=G["lib_call"](G["MATLIB"],"SetScalarParameterValue",x,y,pure=False)
    n.pin("WorldContextObject",False,"object",subobj=OBJ(),hidden=True)
    n.pin("Collection",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialParameterCollection"),defobj=G["MPC"])
    n.pin("ParameterName",False,"name",default=name or "None");n.pin("ParameterValue",False,"real",sub="float",default="0.0")
    link(pin,n["ParameterValue"])
    if namepin is not None:link(namepin,n["ParameterName"])
    return n
Y=[700]
def nxt():Y[0]+=60;return Y[0]
def m2(fn,a,b,t="d",bd=None):
    ins=[("A","d"),("B","d")] if bd is None else [("A","d"),("B","d",bd)]
    n=M(fn,200+(Y[0]%2400),nxt(),ins,[("ReturnValue",t)]);link(a,n["A"])
    if b is not None:link(b,n["B"])
    return n["ReturnValue"]
def mulc(a,c):return m2("Multiply_DoubleDouble",a,None,"d",str(c))
def addc(a,c):return m2("Add_DoubleDouble",a,None,"d",str(c))
def mul(a,b):return m2("Multiply_DoubleDouble",a,b)
def add(a,b):return m2("Add_DoubleDouble",a,b)
def sub(a,b):return m2("Subtract_DoubleDouble",a,b)
def div(a,b):return m2("Divide_DoubleDouble",a,b)
def gt(a,c):return m2("Greater_DoubleDouble",a,None,"b",str(c))
def lt(a,b):return m2("Less_DoubleDouble",a,b,"b")
def un(fn,a,ins="A"):
    n=M(fn,300,nxt(),[(ins,"d")],[("ReturnValue","d")]);link(a,n[ins]);return n["ReturnValue"]
def mx(a,b):return m2("FMax",a,b)
def mxc(a,c):return m2("FMax",a,None,"d",str(c))
def clamp(a,lo,hi):
    n=M("FClamp",300,nxt(),[("Value","d"),("Min","d",str(lo)),("Max","d",str(hi))],[("ReturnValue","d")]);link(a,n["Value"]);return n["ReturnValue"]
def band(a,b):
    n=M("BooleanAND",600,nxt(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(a,n["A"]);link(b,n["B"]);return n["ReturnValue"]
def bor(a,b):
    n=M("BooleanOR",600,nxt(),[("A","b"),("B","b")],[("ReturnValue","b")]);link(a,n["A"]);link(b,n["B"]);return n["ReturnValue"]
def bnot(a):
    n=M("Not_PreBool",600,nxt(),[("A","b")],[("ReturnValue","b")]);link(a,n["A"]);return n["ReturnValue"]
def sel(a,b,c):
    n=M("SelectFloat",900,nxt(),[("A","d"),("B","d"),("bPickA","b")],[("ReturnValue","d")]);link(a,n["A"]);link(b,n["B"]);link(c,n["bPickA"]);return n["ReturnValue"]
tm=G["fn"]("/Script/Engine.GameplayStatics","GetTimeSeconds",0,1400,outs=[("ReturnValue","d")])
G["typed_pin"](tm,"WorldContextObject",False,("o",OBJ()),hidden=True)
T=tm["ReturnValue"]

reads=["WingX","WingY","WingZ","WingDig","ShipX","ShipY","ShipVX","ShipVY","SandDry","SimDT","PlCur","PlOn","PlLSZ","PlLVZ","PlLWD","PlLandOn","PlSWT"]+["PlC_"+k for k in F]
g={};chain=[]
for i,nm in enumerate(reads):
    n=getsp(nm,300*i,0);g[nm]=n["ReturnValue"];chain.append(n)
C={k:g["PlC_"+k] for k in F}
loc=G["actor_fn"]("K2_GetActorLocation",0,400,outs=[("ReturnValue","v")])
bv=M("BreakVector",250,400,[("InVec","v")],[("X","d"),("Y","d"),("Z","d")]);link(loc["ReturnValue"],bv["InVec"])
sz=bv["Z"]
one=addc(mulc(sz,0.0),1.0);zero=mulc(sz,0.0)
dz=sub(sz,g["PlLSZ"])
vz=sel(div(dz,mxc(g["SimDT"],0.001)),zero,lt(un("Abs",dz),addc(zero,3000.0)))
vz=clamp(vz,-15000.0,15000.0)
wd=g["WingDig"]
air=bnot(gt(wd,20.0))
td=band(bnot(air),bnot(gt(g["PlLWD"],20.0)))
vx,vy=g["ShipVX"],g["ShipVY"]
sp=un("Sqrt",add(mul(vx,vx),mul(vy,vy)))
Ls=mul(clamp(mulc(addc(mulc(g["PlLVZ"],-1.0),-LV0),1.0/(LV1-LV0)),0,1),clamp(mulc(addc(sp,-15000.0),1/20000.0),0,1))
L=band(band(band(td,gt(Ls,0.05)),gt(g["SandDry"],0.5)),gt(g["PlLandOn"],0.5))
on=gt(g["PlOn"],0.5)
tag=band(L,on);nw=band(L,bnot(on))
c1p=addc(g["PlCur"],1.0)
wrap=sel(addc(c1p,-float(NS)),c1p,gt(c1p,NS-0.5))
cur=sel(wrap,g["PlCur"],nw)
T=tm["ReturnValue"]
new={"X0":g["WingX"],"Y0":g["WingY"],"DX":sub(g["WingX"],g["ShipX"]),"DY":sub(g["WingY"],g["ShipY"]),"VX":vx,"VY":vy,"W":C["W"],"T0":T,"T1":T,"S":Ls,"Z":add(g["WingZ"],wd),"K":addc(zero,KL)}
out={}
for k in F:
    v=sel(new[k],C[k],nw)
    if k=="K":v=sel(addc(zero,KL),v,tag)
    if k=="S":v=sel(mx(C["S"],Ls),v,tag)
    out[k]=v
tr=M("FTrunc",1200,nxt(),[("A","d")],[("ReturnValue","i")]);link(cur,tr["A"])
its=G["fn"](STR,"Conv_IntToString",1300,nxt(),ins=[("InInt","i")],outs=[("ReturnValue","s")]);link(tr["ReturnValue"],its["InInt"])
pre=G["fn"](STR,"Concat_StrStr",1400,nxt(),ins=[("A","s","Pl"),("B","s")],outs=[("ReturnValue","s")]);link(its["ReturnValue"],pre["B"])
x0=300*len(reads)+300
for i,k in enumerate(F):chain.append(mset("PlC_"+k,out[k],x0+300*i,0))
for i,k in enumerate(F):
    cc=G["fn"](STR,"Concat_StrStr",x0+300*(12+i),-300,ins=[("A","s"),("B","s","_"+k)],outs=[("ReturnValue","s")]);link(pre["ReturnValue"],cc["A"])
    nm=G["fn"](STR,"Conv_StringToName",x0+300*(12+i),-200,ins=[("InString","s")],outs=[("ReturnValue","n")]);link(cc["ReturnValue"],nm["InString"])
    chain.append(mset(None,out[k],x0+300*(12+i),0,nm["ReturnValue"]))
st={"PlCur":cur,"PlOn":sel(one,g["PlOn"],nw),"PlLSZ":sz,"PlLVZ":sel(m2("FMin",g["PlLVZ"],vz),zero,air),"PlLWD":wd,"PlSWT":sel(T,g["PlSWT"],L)}
for i,(k,p) in enumerate(st.items()):chain.append(mset(k,p,x0+300*(24+i),0))
G["chain"](*chain)
emit(os.path.join(O,"pland_graph.txt"),5200)
first,last=chain[0].name,chain[-1].name
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"pland_graph.txt",
 "insert_after":"<PLPOOL_LAST>: the last node of the plpool paste (its Set PlWs node). pland must run right after plpool in the same tick.",
 "break":[["<PLPOOL_LAST>","then","<AFTER>","execute"]],
 "links":[["<PLPOOL_LAST>","then",first,"execute"],[last,"then","<AFTER>","execute"]],
 "note":"If <PLPOOL_LAST>.then is unconnected there is no <AFTER>: skip the break and the second link.",
 "mpc_new":{"PlLSZ":0.0,"PlLVZ":0.0,"PlLWD":0.0,"PlLandOn":1.0}},open(os.path.join(O,"pland_links.json"),"w"),indent=1)
print(first,last,len(G["NODES"]),len(chain))
