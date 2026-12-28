import sys,re,slangpy as spy
sys.path.insert(0,'/tmp/sp1');import sandplume_hlsl as H
DEV=spy.Device(type=spy.DeviceType.cpu)
TY={'U':'float2','Q':'float4','CV':'float3','E':'float2','CP':'float3','W0':'float3','OP':'float3','G':'Texture2D','GSampler':'SamplerState'}
bad=0
for var in ["base","tall","sp2","sp3","sp3b","sp4","sp4lite","sp5","sp5lite","lite","dense"]:
  KV=dict(H.KV,**H.VARS[var])
  for useg in (False,True):
    H.USE_G=useg;ins=H.INS_G if useg else H.INS
    nodes=[("WPO",H.fill(H.WPO,KV,H.np.array([-0.723,0.506,0.469]) if hasattr(H,'np') else (-0.723,0.506,0.469)),ins,'float3'),
           ("WPO_NOINFO",H.fill(H.WPO_NOINFO,KV,(-0.723,0.506,0.469)),ins,'float3'),
           ("INFOONLY",H.fill(H.INFOONLY,KV,(-0.723,0.506,0.469)),ins,'float4'),
           ("OPA",H.fill(H.OPA,KV,(-0.723,0.506,0.469)),["U","Q"],'float'),
           ("EMI",H.fill(H.EMI,KV,(-0.723,0.506,0.469),2.0,0.3),["CV","Q","U"],'float3')]
    for nm,code,ins_,rt in nodes:
      left=sorted(set(re.findall(r"\b[A-Z][A-Z0-9]*V\b",code))-set(re.findall(r"#define\s+(\w+)",code))|{t for t in ("SANDCOL","SUNV","KSV","K1V","GSMACRO") if t in code})
      args=[]
      for k in ins_:
        if k=='G':args+=["Texture2D G","SamplerState GSampler"]
        else:args.append(f"{TY.get(k,'float')} {k}")
      extra="float4 INFO=0;" if nm=="WPO" else ""
      src=f"#define fwidth(x) abs(x)\n#define Texture2DSampleLevel(t,s,uv,l) t.SampleLevel(s,uv,l)\n{rt} node_fn({','.join(args)}){{\n{extra}{code}\n}}\n"
      if nm=="WPO":src=src.replace(f"{rt} node_fn(",f"{rt} node_fn(inout float4 INFO,").replace("float4 INFO=0;","")
      src+='RWStructuredBuffer<float4> O;\n[shader("compute")][numthreads(1,1,1)] void csmain(uint3 id:SV_DispatchThreadID){O[0]=float4(1,1,1,1);}\n'
      fn=f"/tmp/sp1/chk_{var}_{nm}_{int(useg)}.slang";open(fn,'w').write(src)
      try:
        m=DEV.load_module(fn);ok=True;err=""
      except Exception as e:ok=False;err=str(e)[:300]
      if left or not ok:bad+=1
      print(var,nm,"G" if useg else "-", "leftover:",left,"compile:","ok" if ok else "FAIL "+err)
print("BAD",bad)
