import slangpy as spy,numpy as np,hashlib,os
DEV=spy.Device(type=spy.DeviceType.cpu)
VEC={'UV':2,'WP':3,'Cb':3,'Nb':3,'Ng':3,'W':3}
CACHE={}
def build(code,ins,tex):
    args=[];call=[]
    for k in ins:
        if k in tex:args+=[f"int {k}",f"int {k}Sampler"];call+=[f"{tex[k]}","0"]
        elif k in VEC:
            n=VEC[k];args.append(f"float{n} {k}");call.append(f"PIXV(\"{k}\")")
        else:args.append(f"float {k}");call.append(f"PRMV(\"{k}\")")
    return args,call
TEMPLATE=r'''
StructuredBuffer<float4> TEXD; StructuredBuffer<int4> TINFO; StructuredBuffer<float> PRM; StructuredBuffer<float4> PIX; RWStructuredBuffer<float4> OUTB;
uniform int NPIX; uniform int UVW; uniform int UVH;
float4 tfetch(int t,int2 i){int4 inf=TINFO[t];int x=((i.x%inf.y)+inf.y)%inf.y;int y=((i.y%inf.z)+inf.z)%inf.z;return TEXD[inf.x+y*inf.y+x];}
float4 tsample(int t,float2 uv){int4 inf=TINFO[t];float2 p=uv*float2(inf.y,inf.z)-0.5;float2 fl=floor(p);int2 i0=int2(fl);float2 f=p-fl;
 return lerp(lerp(tfetch(t,i0),tfetch(t,i0+int2(1,0)),f.x),lerp(tfetch(t,i0+int2(0,1)),tfetch(t,i0+int2(1,1)),f.x),f.y);}
#define Texture2DSampleLevel(t,s,uv,l) tsample(t,uv)
float3 node_fn(ARGS){
CODE
}
[shader("compute")][numthreads(64,1,1)]
void csmain(uint3 id:SV_DispatchThreadID){
 int i=int(id.x); if(i>=NPIX)return;
 float2 UVv=float2((i%UVW)+0.5,(i/UVW)+0.5)/float2(UVW,UVH);
 OUTB[i]=float4(CLAMPOPEN node_fn(CALL) CLAMPCLOSE,0);
}
'''
def run(code,ins,tex,prm,pix=None,uvdims=None,npix=None,clamp_emissive=False):
    tex_names=[k for k in ins if k in tex]
    tid={k:i for i,k in enumerate(tex_names)}
    pnames=[k for k in ins if k not in tex and k not in VEC]
    args=[];call=[]
    pixnames=[k for k in ins if k in VEC and k!='UV']
    for k in ins:
        if k in tex:args+=[f"int {k}",f"int {k}Sampler"];call+=[str(tid[k]),"0"]
        elif k=='UV':args.append("float2 UV");call.append("UVv")
        elif k in VEC:n=VEC[k];args.append(f"float{n} {k}");call.append(f"PIX[i*{len(pixnames)}+{pixnames.index(k)}].{'xyzw'[:n]}")
        else:args.append(f"float {k}");call.append(f"PRM[{pnames.index(k)}]")
    src=TEMPLATE.replace('ARGS',",".join(args)).replace('CODE',code.replace('Parameters.TangentToWorld','float3x3(1,0,0,0,1,0,0,0,1)')).replace('CALL',",".join(call)).replace('CLAMPOPEN','max(' if clamp_emissive else '').replace('CLAMPCLOSE',',0.0)' if clamp_emissive else '')
    h=hashlib.md5(src.encode()).hexdigest()[:12]
    if h not in CACHE:
        fn=f"/tmp/hl/k_{h}.slang";open(fn,'w').write(src)
        CACHE[h]=DEV.create_compute_kernel(DEV.load_program(fn,["csmain"]))
    k=CACHE[h]
    if uvdims:W,H=uvdims;N=W*H
    else:N=npix;W,H=N,1
    td=[];info=[];off=0
    for nmn in tex_names:
        a=np.asarray(tex[nmn],np.float32)
        if a.ndim==2:a=np.dstack([a,np.zeros_like(a),np.zeros_like(a),np.zeros_like(a)])
        if a.shape[2]<4:a=np.concatenate([a,np.zeros(a.shape[:2]+(4-a.shape[2],),np.float32)],2)
        info.append([off,a.shape[1],a.shape[0],0]);td.append(a.reshape(-1,4));off+=a.shape[0]*a.shape[1]
    if not td:td=[np.zeros((1,4),np.float32)];info=[[0,1,1,0]]
    TD=np.concatenate(td).astype(np.float32);TI=np.array(info,np.int32)
    P=np.array([prm[k] for k in pnames] or [0],np.float32)
    if pixnames:
        PX=np.zeros((N,len(pixnames),4),np.float32)
        for j,kk in enumerate(pixnames):a=np.asarray(pix[kk],np.float32).reshape(N,-1);PX[:,j,:a.shape[1]]=a
        PX=PX.reshape(-1,4)
    else:PX=np.zeros((1,4),np.float32)
    mk=lambda arr,sz:DEV.create_buffer(element_count=len(arr),struct_size=sz,usage=spy.BufferUsage.shader_resource|spy.BufferUsage.unordered_access,data=arr)
    out=DEV.create_buffer(element_count=N,struct_size=16,usage=spy.BufferUsage.unordered_access|spy.BufferUsage.shader_resource)
    k.dispatch(thread_count=[N,1,1],vars={"TEXD":mk(TD,16),"TINFO":mk(TI,16),"PRM":mk(P,4),"PIX":mk(PX,16),"OUTB":out,"NPIX":N,"UVW":W,"UVH":H})
    return out.to_numpy().view(np.float32).reshape(H,W,4) if uvdims else out.to_numpy().view(np.float32).reshape(N,4)
