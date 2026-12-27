import re
KB="float kb=saturate(QS)*(1.0-step(0.5,QK))*saturate(1.0-(TT-QT1)/KBFV);"
def patch(c,kbr=1.0,kbu=0.8,kbf=1.0):
    if "float kb=" in c:return c,"already"
    a="float on=okq*step(c3,saturate(I*"
    if c.count(a)!=1:return c,"rate line not found"
    c=c.replace(a,KB.replace("KBFV",f"{kbf:.4f}")+"float on=okq*step(c3,saturate((1.0+%.4f*kb)*I*"%kbr)
    c2,n=re.subn(r"float upk=lerp\(([^;]*)\);",lambda m:"float upk=lerp(%s)*(1.0+%.4f*kb);"%(m.group(1),kbu),c)
    if n!=1:return c,"upk line not found"
    return c2,"ok"
