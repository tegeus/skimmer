import re
TW=1.5
QS="float2(U.x,(U.y-0.5)*%.4f+0.5)"%TW
QB="float2(U.x*1.5,(U.y-0.5)*1.7321+0.5)"
def wpo21(c):
    assert c.count("float2 q=U;")==1;return c.replace("float2 q=U;","float2 q="+QS+";")
def wpo22(c):
    assert c.count("float2 q=U;")==1;return c.replace("float2 q=U;","float2 q=kc>0.5?"+QB+":"+QS+";")
def _sub(c):
    for a in ("U.x","U.y","U-0.5","U*36.0","U*11.0"):c=c.replace(a,"Uq"+a[1:])
    return c
def opa21(c):return "float2 Uq="+QS+";"+_sub(c)
def opa22(c):
    a="float md=floor(Q.w);float sdw=frac(Q.w);";assert c.count(a)==1
    i=c.index(a)+len(a);return c[:i]+"float2 Uq=(md>15.0&&md<=25.0)?"+QB+":"+QS+";"+_sub(c[i:])
