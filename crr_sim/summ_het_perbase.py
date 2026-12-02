"""Per-rule-base false-retirement counts for HET0/HET1 (Table 10 methods), with a cluster bootstrap over rule bases."""
import json, numpy as np
from scipy.stats import beta
def cp(k,n): return (0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)), 1.0 if k==n else float(beta.ppf(.975,k+1,n-k)))
M=[('modeA','Mode A'),('modeA_noR','Mode A, no restart'),('modeB','Mode B-F'),('cs','Betting CS'),('binomT','Binomial, size-matched'),('phT','Page–Hinkley, size-matched'),('adwin','ADWIN, default'),('hddm','HDDM-A, default')]
rng=np.random.default_rng(20261124); B=20000
out={}
for cell in ['HET0','HET1']:
    d=json.load(open(f'results_p1/HET_{cell}.json')); R=d['R']; nb=d['rb_seeds']
    out[cell]={}
    for k,name in M:
        c=np.array([p['methods'][k]['runs_false_comp'] for p in d['per_rb']])
        rates=c/R
        boot=rates[rng.integers(0,nb,size=(B,nb))].mean(1)
        lo,hi=np.percentile(boot,[2.5,97.5])
        out[cell][k]=dict(name=name,counts=c.tolist(),pooled=float(rates.mean()),cp=cp(int(c.sum()),nb*R),
            bases_with_any=int((c>0).sum()),max_base_rate=float(rates.max()),boot=[float(lo),float(hi)])
        print(f"{cell} {name:28s} counts {c.tolist()} pooled {rates.mean():.4f} CP [{out[cell][k]['cp'][0]:.4f},{out[cell][k]['cp'][1]:.4f}] boot [{lo:.4f},{hi:.4f}] bases>0 {(c>0).sum()} max {rates.max():.2f}")
json.dump(out,open('results_p1/het_perbase.json','w'),indent=1)
