R=[("bool stale=(!okp)&&dl>1.0;","bool stale=(!okp)&&dl>1.0;float tsp=okp?dl/max(DT,0.008):0.0;float WDe=max(WD,clamp(NAT(A)-WZ,0.0,300.0)*step(200.0,tsp));"),
("&&WD>2.0&&length(dxy)<swl+1500.0){","&&WDe>2.0&&length(dxy)<swl+1500.0){"),
("float pc=saturate(WD/120.0)","float pc=saturate(WDe/120.0)"),
("float mv=lerp(0.35,1.0,saturate(V/2000.0));","float mv=lerp(0.35,1.0,saturate(max(V,tsp)/2000.0));")]
