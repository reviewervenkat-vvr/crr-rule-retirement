import json, numpy as np
from scipy.stats import wilcoxon, norm
names={'modeA':'Mode A','modeB':'Mode B-F','cs':'Betting CS','binomT':'Binomial, size-matched','phT':'Page–Hinkley, size-matched','adwin':'ADWIN','hddm':'HDDM-A'}
def newcombe_paired(a,b):
    # Newcombe (1998) method 10 CI for difference of paired proportions p_a - p_b
    n=len(a); A=int((a&b).sum()); B=int((a&~b).sum()); C=int((~a&b).sum()); D=n-A-B-C
    z=norm.ppf(.975)
    def wilson(x,n):
        p=x/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return c-h,c+h
    p1=(A+B)/n; p2=(A+C)/n; l1,u1=wilson(A+B,n); l2,u2=wilson(A+C,n)
    den=(A+B)*(C+D)*(A+C)*(B+D)
    phi=0 if den==0 else (A*D-B*C)/np.sqrt(den)
    phi=max(phi,0) if (A*D-B*C)>0 else phi
    d=p1-p2
    lo=d-np.sqrt(max((p1-l1)**2-2*phi*(p1-l1)*(u2-p2)+(u2-p2)**2,0))
    hi=d+np.sqrt(max((u1-p1)**2-2*phi*(u1-p1)*(p2-l2)+(p2-l2)**2,0))
    return d,lo,hi
rows=[]
for tag,lab in [('ALT_m20_nu0','ν = 0'),('ALT_m20_nu10000','late')]:
    m=json.load(open(f'results_paired_v5/{tag}.json'))['methods']; D={k:np.array(v['delays_all']) for k,v in m.items()}
    for a in ['modeA','modeB']:
        for b in ['modeB','cs','binomT','phT','adwin','hddm']:
            if a==b: continue
            x,y=D[a],D[b]; ra,rb=x>=0,y>=0
            d,lo,hi=newcombe_paired(ra,rb)
            both=ra&rb; rbs=None
            if both.sum()>=10:
                diff=(x[both]-y[both]).astype(float); diff=diff[diff!=0]
                if len(diff):
                    r=np.argsort(np.argsort(np.abs(diff)))+1.0
                    # average ranks for ties
                    from scipy.stats import rankdata
                    r=rankdata(np.abs(diff))
                    rbs=(r[diff>0].sum()-r[diff<0].sum())/r.sum()
            rows.append(dict(scen=lab,a=names[a],b=names[b],dprop=d,lo=lo,hi=hi,rbs=rbs,n_both=int(both.sum())))
for r in rows: print(f"{r['scen']} {r['a']} vs {r['b']}: Δretired {r['dprop']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  rank-biserial {('%.2f'%r['rbs']) if r['rbs'] is not None else '—'}")
json.dump(rows,open('results_paired_v5/effect_sizes.json','w'),indent=1,default=float)
