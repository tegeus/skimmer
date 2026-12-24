R=[("float h0=hn0+D;float T0=0.70*cs;","float h0=hn0+D;float T0=0.675*cs;"),
("float Te=T0*(0.85+0.3*vn)*dg;","float Te=T0*(0.95+0.1*vn)*dg;"),
("*scd*kw;\n float Td=0.4877*cs*(0.9+0.2*vn)*(1.0+0.32*(rl-0.5))*dg;","*scd*kw*(1.0-0.92*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))));\n float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg;")]
def patch(c):
    for a,b in R:
        assert c.count(a)==1,a;c=c.replace(a,b)
    return c
