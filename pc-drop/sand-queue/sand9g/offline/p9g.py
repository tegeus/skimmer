K0="float dpv=-RD(Ap+nI*lerp(0.32,0.5,kb)*Wb).r;float en=dpv>0.3*dmax?1.0:0.0;float uu=saturate((s+swl)/swl);float kk=lerp(1.0,lerp(clamp(dpv/max(dmax,1.0),0.3,2.5),1.0,uu),en);dmax*=kk;Wb*=sqrt(kk);"
K1="float2 dpc=Ap+nI*lerp(0.32,0.5,kb)*Wb;float2 dps=nI*Wb*0.15;float dpv=max(-min(min(min(RD(dpc).r,RD(dpc+dps).r),min(RD(dpc-dps).r,RD(dpc+2.0*dps).r)),RD(dpc-2.0*dps).r),0.0);float en=1.0;float uu=saturate((s+swl)/swl);float dtg=dpv>0.3*dmax?lerp(min(dpv,2.5*dmax),dmax,uu):min(dmax,dpv+0.06*max(s+swl,0.0));float kk=clamp(dtg/max(dmax,1.0),0.0,2.5);dmax*=kk;Wb*=sqrt(max(kk,0.09));"
R=[("bool okp=dl>1.0&&dl<3000.0&&dl<V*0.2+200.0;","bool okp=dl>1.0&&dl<3000.0&&dl<V*0.2+200.0;bool tele=UP>0.5&&dl>3.0*V*max(DT,0.016)+3000.0;bool stale=(!okp)&&dl>1.0;"),
("if(UZ>0.0&&dry>0.01&&WD>2.0&&length(dxy)<swl+1500.0){","if((!stale)&&UZ>0.0&&dry>0.01&&WD>2.0&&length(dxy)<swl+1500.0){"),
("float dry=saturate(DR)*step(-800.0,GS(q));","float dry=saturate(DR)*smoothstep(-860.0,-740.0,GS(q));"),
("float ex=lerp(2.5,1.15,kb);","float ex=lerp(1.5,1.15,kb);"),
(K0,K1),
("*lerp(uu,1.0,en);",";"),
("return float3(D,F,fl*0.3>0.05?-max(M,0.01):M);","if(tele)return float3(0,0,0);return float3(D,F,fl*0.3>0.05?-max(M,0.01):M);")]
