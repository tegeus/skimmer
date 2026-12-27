import numpy as np,json,struct,sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 80000
out=sys.argv[2] if len(sys.argv)>2 else "SM_CV_GrainCost.glb"
r=np.random.default_rng(5)
cu=np.array([[0,0],[1,0],[1,1],[0,1]],np.float32)
U=np.tile(cu,(N,1))
h=r.random((N,3)).astype(np.float32)
D=np.repeat(h[:,:2],4,0)
E=np.repeat(np.stack([h[:,2],(np.arange(N)+0.5)/N],-1).astype(np.float32),4,0)
P=np.zeros((4*N,3),np.float32);gi=np.repeat(np.arange(N),4);P[:,0]=(gi%400)*0.03+U[:,0]*0.01;P[:,1]=(gi//400)*0.03+U[:,1]*0.01
Nn=np.tile(np.array([0,0,1],np.float32),(4*N,1))
I=(np.arange(N,dtype=np.uint32)[:,None]*4+np.array([0,1,2,0,2,3],np.uint32)).ravel()
bufs=[P.tobytes(),Nn.tobytes(),U.tobytes(),D.tobytes(),E.tobytes(),I.tobytes()]
off=0;views=[];blob=b""
for b in bufs:
    views.append({"buffer":0,"byteOffset":len(blob),"byteLength":len(b)});blob+=b+b"\0"*((4-len(b)%4)%4)
acc=[{"bufferView":0,"componentType":5126,"count":4*N,"type":"VEC3","min":P.min(0).tolist(),"max":P.max(0).tolist()},
{"bufferView":1,"componentType":5126,"count":4*N,"type":"VEC3"},
{"bufferView":2,"componentType":5126,"count":4*N,"type":"VEC2"},
{"bufferView":3,"componentType":5126,"count":4*N,"type":"VEC2"},
{"bufferView":4,"componentType":5126,"count":4*N,"type":"VEC2"},
{"bufferView":5,"componentType":5125,"count":len(I),"type":"SCALAR"}]
g={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"SM_CV_GrainCost"}],
"meshes":[{"name":"SM_CV_GrainCost","primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2,"TEXCOORD_1":3,"TEXCOORD_2":4},"indices":5,"material":0}]}],
"materials":[{"name":"M_GrainCost"}],"accessors":acc,"bufferViews":views,"buffers":[{"byteLength":len(blob)}]}
j=json.dumps(g).encode();j+=b" "*((4-len(j)%4)%4)
with open(out,"wb") as f:
    f.write(struct.pack("<III",0x46546C67,2,12+8+len(j)+8+len(blob)));f.write(struct.pack("<II",len(j),0x4E4F534A));f.write(j);f.write(struct.pack("<II",len(blob),0x004E4942));f.write(blob)
print(out,N,"quads",4*N,"verts")
