import json, numpy as np
from scipy.stats import wilcoxon, binomtest
names={'modeA':'Mode A','modeB':'Mode B-F','cs':'Betting CS','binomT':'Binomial, size-matched','phT':'Page–Hinkley, size-matched','adwin':'ADWIN','hddm':'HDDM-A'}
rows=[]
for tag,lab in [('ALT_m20_nu0','ν = 0'),('ALT_m20_nu10000','late')]:
    m=json.load(open(f'results_paired_v5/{tag}.json'))['methods']
    D={k:np.array(v['delays_all']) for k,v in m.items()}
    for a in ['modeA','modeB']:
        for b in ['modeB','cs','binomT','phT','adwin','hddm']:
            if a==b or (a=='modeB' and b=='modeA'): continue
            if a=='modeB' and b=='modeA': continue
            x,y=D[a],D[b]; ra,rb=x>=0,y>=0
            n10=int((ra&~rb).sum()); n01=int((~ra&rb).sum())
            pm=binomtest(n10,n10+n01,0.5).pvalue if n10+n01>0 else 1.0
            both=ra&rb
            if both.sum()>=10:
                d=x[both]-y[both]
                pw=wilcoxon(x[both],y[both]).pvalue if np.any(d!=0) else 1.0
                med=float(np.median(d))
            else: pw=None; med=None
            rows.append(dict(scen=lab,a=a,b=b,n10=n10,n01=n01,pm=pm,nb=int(both.sum()),med=med,pw=pw))
# Holm over all p-values
ps=[(i,'pm',r['pm']) for i,r in enumerate(rows)]+[(i,'pw',r['pw']) for i,r in enumerate(rows) if r['pw'] is not None]
ps.sort(key=lambda t:t[2]); K=len(ps); run=0
for j,(i,key,p) in enumerate(ps):
    adj=min(1.0,max(run,(K-j)*p)); run=adj; rows[i][key+'_h']=adj
def f(p): return '<0.001' if p<0.001 else f'{p:.3f}'
print('K tests',K)
for r in rows:
    print(r['scen'],names[r['a']],'vs',names[r['b']],'| only A',r['n10'],'only B',r['n01'],'McNemar Holm',f(r['pm_h']),'| both',r['nb'],'median diff',r['med'],'Wilcoxon Holm',f(r['pw_h']) if r['pw'] is not None else '—')
json.dump(rows,open('results_paired_v5/paired_tests.json','w'),indent=1,default=float)
