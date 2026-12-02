import json, numpy as np, glob, os
from scipy.stats import beta
def cp(k,n):
    lo=beta.ppf(0.025,k,n-k+1) if k>0 else 0.0; hi=beta.ppf(0.975,k+1,n-k) if k<n else 1.0; return lo,hi
G={'g0.05_0.10_0.20_0.40':'Current {0.05, 0.10, 0.20, 0.40}','g0.0125_0.025_0.05_0.10_0.20_0.40':'Finer {0.0125, 0.025, 0.05, 0.10, 0.20, 0.40}'}
out={}
for g,gl in G.items():
    for p in ['0.79','0.78','0.77','0.76','0.70']:
        for f in sorted(glob.glob(f'results_grid/{g}/p{p}/*.json')):
            d=json.load(open(f)); R=d['R']; T=d['T']; nu=d['nu']
            for k in ['modeA','modeB']:
                v=d['methods'][k]; det=v['detect']; dl=np.array(v['delays_all'])
                fa=None
                key=f"{g}|{p}|{nu}|{k}"
                out[key]=dict(grid=gl,pi=float(p),nu=nu,T=T,method=k,detect=det/R,ci=cp(det,R),mean_delay=float(np.mean(dl[dl>=0])) if det else None,
                              median_delay=float(np.median(dl[dl>=0])) if det else None,false_any=v['false_any'],fires_mean=d['mean_fires_per_rule'][0])
                print(f"{gl[:7]} pi={p} nu={nu} T={T} {k}: detect {det}/{R} mean delay {out[key]['mean_delay']} median {out[key]['median_delay']} other false {v['false_any']} fires/rule0 {d['mean_fires_per_rule'][0]:.0f}")
for f in sorted(glob.glob('results_grid/null/*.json')):
    d=json.load(open(f))
    for k,v in d['methods'].items():
        print('NULL fine',d['cell'],k,v['runs_with_false'],'/',d['R'], [round(x,4) for x in cp(v['runs_with_false'],d['R'])])
        out[f"null|{d['cell']}|{k}"]=dict(k=v['runs_with_false'],R=d['R'],ci=cp(v['runs_with_false'],d['R']))
json.dump(out,open('results_grid/summary_grid.json','w'),indent=1,default=float)
