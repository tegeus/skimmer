GSM="""static const float TVM[25]={0,1,2,1,3,2,3,0,2,1,1,0,3,1,2,3,2,1,0,1,1,3,2,3,0};
#define TVC(a) (floor((a)/204800.0+0.5))
#define TVK(a) ((int)(TVC(a)-5.0*floor(TVC(a)/5.0)))
#define GS(q) Texture2DSampleLevel(G,GSampler,float2((frac((q).x/204800.0+0.5)+0.000244140625+TVM[TVK((q).y)*5+TVK((q).x)])*0.25,frac((q).y/204800.0+0.5)-0.000244140625),0).r
"""
COMMON="""
float s1=D.x;float s2=D.y;float s3=E.y;
float2 vel=float2(VX,VY);float V=length(vel);float2 f=V>10.0?vel/V:float2(1,0);float2 r=float2(-f.y,f.x);
float sd=dot(float2(WX,WY)-P.xy,r)>0.0?1.0:-1.0;
float dg=max(WD,0.0);float sn=sqrt(saturate(1.0-UZ*UZ));float tb=max(sn/max(UZ,0.05),0.15);
float spI=saturate((V-2500.0)/37500.0);float I=pow(spI,1.3)*saturate(dg/120.0*sqrt(0.84/tb))*saturate(DRY);
float sI=sqrt(I);
float du=s1>=0.9?1.0:0.0;float hv=(du<0.5&&frac(s2*13.1+s1*2.9)<0.06)?1.0:0.0;float co=(du<0.5&&hv<0.5&&s1<0.4)?1.0:0.0;
float on=step(frac(s2*7.77+s1*3.3),(co>0.5||du>0.5)?saturate(I*2.0+0.12*step(0.02,I)):saturate(I*1.0));
float L=lerp(lerp(1.3,1.9,frac(s2*5.7+s3*3.1)),1.1,du);
float a=frac(T/L+s3)*L;
float h4=frac(sin(s1*71.3+s3*19.7)*43758.5);float h5=frac(sin(s2*37.1+s3*91.3)*24634.6);
float Dl=hv>0.5?1500.0:lerp(700.0,1100.0,h5)*lerp(1.0,1.15,max(co,du));
float vz0=(1500.0+16500.0*pow(I,0.8))*(0.6+0.8*s2)*lerp(1.0,1.1,max(co,du));
float vt=sqrt(980.0*Dl);float kq=sqrt(980.0/Dl);float th=atan(vz0/vt);float tp=th/kq;
float zmx=Dl*log(1.0/max(cos(th),1e-4));
float z=a<tp?Dl*log(max(cos(th-kq*a),1e-4)/max(cos(th),1e-4)):zmx-Dl*log(cosh(kq*(a-tp)));
float vzt=a<tp?vt*tan(th-kq*a):-vt*tanh(kq*(a-tp));
float2 hd=normalize(f*(0.3+0.5*h5)+r*sd*(0.12+0.5*h4));
float vh=vz0*(0.8+0.6*h4);float hx=Dl*log(1.0+vh*a/Dl);float vht=vh/(1.0+vh*a/Dl);
float Lc=clamp(dg/tb,350.0,900.0);
float2 tw=P.xy-float2(WX,WY);float2 inw=length(tw)>1.0?normalize(tw):-r*sd;
float2 B=float2(WX,WY)+inw*Lc*frac(s3*13.7+s1*5.3);
float landed=saturate(-z/60.0);
"""
WPO=COMMON+"""
float kc=lerp(0.35,0.7,co)*(1.0-du*0.5);float cf=12000.0*log(1.0+kc*V*a/12000.0);float2 hor=-vel*a+hd*hx+f*cf;
float3 C=float3(B+hor,WZ+max(WD,0.0)+max(z,10.0));
float wet=GS(B-vel*a)<-800.0?0.0:1.0;
float3 vw=float3(hd*vht+f*(kc*V/(1.0+kc*V*a/12000.0))-vel,vzt);
float young=saturate(1.0-a/0.3);
float dc=length(C-CP);
float3 svx=P-CP;float slx=length(svx);float3 snx=svx/max(slx,1.0);float ttx=dot(C-CP,snx);float ppx=length((C-CP)-snx*ttx);float shc=(ttx>0.0&&ttx<slx+900.0)?saturate((ppx-450.0)/600.0):1.0;
float sz=shc*lerp(lerp(lerp(25.0,60.0,saturate(a/0.5))*(0.6+0.8*frac(s1*7.3+s2*3.1))*lerp(1.0,1.6,hv),lerp(220.0,600.0,saturate(a/0.6))*(0.7+0.6*h5),co),lerp(300.0,800.0,saturate(a/0.6)),du)*(0.2+0.8*pow(I,0.9))*on*(1.0-landed)*wet*lerp(0.5,1.0,saturate((dc-1500.0)/3500.0));
float3 d=(C-CP)/max(dc,1.0);
float3 sp=P-CP;float ss=max(dot(sp,sp),1.0);float tr=dot(C-CP,sp)/ss;float tl=saturate(tr);float pd=length(C-CP-sp*tl);
sz*=lerp(1.0,smoothstep(200.0+800.0*tl,500.0+1300.0*tl,pd),smoothstep(0.05,0.25,tl)*(1.0-step(1.0+900.0*rsqrt(ss),tr)));
float3 ax=vw-d*dot(vw,d);ax=length(ax)>1.0?normalize(ax):normalize(cross(d,float3(0,0,1))+float3(0.0001,0,0));
float3 ay=normalize(cross(ax,d));
float2 q=U-0.5;
float3 X=C+(q.x*ax*lerp(2.5+3.0*young*sI,1.0,max(max(du,hv),co*0.7))+q.y*ay)*sz;
if(du>0.5){float2 so=-LSUN.xy/max(LSUN.z,0.25);float2 gxy=C.xy+so*max(C.z-(WZ+max(WD,0.0)),0.0);X=float3(gxy+q*sz*1.4,GS(gxy)+160.0);}
return X-W0;
"""
CARD=COMMON+"""
float lf=saturate(a/0.04)*(1.0-saturate((a/L-0.55)/0.45))*(1.0-landed)*on*step(0.0005,I);
return du>0.5?-0.32*lf*(1.0-0.5*saturate(z/3000.0)):((co>0.5||hv>0.5)?lf:0.5*lf);
"""
ERO="""
return A>=0.0?smoothstep(0.03,0.55,X)*(0.3+0.65*A):-A*X;
"""
TUV="""
float s1=D.x;float s2=D.y;float k=s1>=0.9?3.0:(s1<0.4?2.0:floor(frac(s1*17.3+s2*5.1)*2.0));
float2 uv=U;if(frac(s2*9.1)>0.5)uv.x=1.0-uv.x;
return (uv+float2(fmod(k,2.0),floor(k*0.5)))*0.5;
"""
COL="""
float s1=D.x;float s2=D.y;float3 c=lerp(float3(0.48,0.37,0.24),float3(0.58,0.45,0.30),frac(s1*3.7))*(0.78+0.34*s2)*(s1<0.4?0.86:1.0)*0.95*CTONE;return s1>=0.9?float3(-1,-1,-1):c;
"""
SUNE="""
float fs=pow(saturate(-dot(CV,LS)),3.0);
return ALB*(K0+K1*fs);
"""
WPO_IN=["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","T","CP","W0","UZ","G"]
CARD_IN=["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY","T","UZ"]
