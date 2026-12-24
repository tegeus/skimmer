exec(open('/tmp/s5/run6.py').read().split('if __name__')[0])
for fps in (20,30,45,60):
    r=run(fps,True,times=(0,1,2,3,10,20));cr=reach(r)
    s=[]
    for w in (2,3,10,20):
        D,F,Mm=r['out'][w];s.append(f"t{w}: slid {np.sum(ss(0,0.45,np.abs(Mm))>0.5)*cs*cs/1e4:.0f} m2 flowing {np.sum(Mm<0)*cs*cs/1e4:.0f}")
    print(f"fps {fps}: mass {r['dm']:+.3f} reach mean {cr.mean():.1f} p90 {np.percentile(cr,90):.1f} | "+"; ".join(s))
