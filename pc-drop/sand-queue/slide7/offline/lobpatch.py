OLD_L1='float2 lp=q/450.0;float2 li=floor(lp);float2 lq=frac(lp);lq=lq*lq*(3.0-2.0*lq);'
OLD_L3='float lob=saturate((lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y)-0.5)*1.6+0.5);'
NEW_L1='float2 lr=float2(q.x*0.8+q.y*0.6,q.y*0.8-q.x*0.6);float2 lp=lr/380.0;float2 li=floor(lp);float2 lq=frac(lp);lq=lq*lq*(3.0-2.0*lq);'
NEW_L3='''float n1=lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y);
float2 lp2=float2(lr.x*0.6-lr.y*0.8,lr.x*0.8+lr.y*0.6)/160.0+7.1;li=floor(lp2);lq=frac(lp2);lq=lq*lq*(3.0-2.0*lq);
float n2=lerp(lerp(LH(float2(0,0)),LH(float2(1,0)),lq.x),lerp(LH(float2(0,1)),LH(float2(1,1)),lq.x),lq.y);
float lob=saturate((0.65*n1+0.35*n2-0.5)*1.8+0.6);'''
def patch(c):
    assert OLD_L1 in c and OLD_L3 in c
    return c.replace(OLD_L1,NEW_L1).replace(OLD_L3,NEW_L3)
