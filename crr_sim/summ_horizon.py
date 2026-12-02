import json, glob, math, numpy as np
from scipy.stats import beta
def cp(k,n):
    lo = 0.0 if k==0 else beta.ppf(0.025,k,n-k+1); hi = 1.0 if k==n else beta.ppf(0.975,k+1,n-k)
    return lo,hi
D='results_horizon'
def L(c,n,v,nu=None):
    f=f"{D}/{c}_m20_n{n}_{v}"+(f"_nu{nu}" if nu is not None else "")+".json"
    try: return json.load(open(f))
    except FileNotFoundError: return None
tau,pi1,alpha,m=0.8,0.70,0.05,20; a1=alpha/m*6/math.pi**2
def BB(n):
    n=n or 20000; A=n/a1; b=1e18
    for k in [0.05,0.10,0.20,0.40]:
        lam=k/(1-tau); Lq=math.log(1+lam*tau); g=pi1*math.log(1-lam*(1-tau))+(1-pi1)*math.log(1+lam*tau)
        if g>0: b=min(b,(math.log(A/0.25)+Lq)/g)
    return b
out={}
for v in ['F','R']:
  for n in [500,1000,2000,5000,0]:
    row={}
    for c in ['N0','N2','N4']:
        d=L(c,n,v)
        if d: k=d['methods']['modeB']['runs_with_false']; R=d['R']; row[c]=dict(k=k,R=R,ci=cp(k,R),exp_runs=d['horizon']['runs_with_expiry'],unmon_end=d['horizon']['unmonitored_at_end'],epmax=d['horizon']['epochs_max'])
    for nu in [0,10000]:
        d=L('ALT',n,v,nu)
        if d:
            mb=d['methods']['modeB']; h=d['horizon']; R=d['R']
            dl=np.array(mb['delays']); ed=np.array(h['exp_drop']); eda=np.array(h['exp_drop_after']); uf=np.array(h['unmon_fires'])
            det=np.array(mb['delays_all'])>=0
            row[f'ALT{nu}']=dict(detect=mb['detect'],R=R,ci=cp(mb['detect'],R),median=float(np.median(dl)) if dl.size else None,
              mean=float(dl.mean()) if dl.size else None,false_any=mb['false_any'],
              exp_drop_runs=int((ed>0).sum()),exp_before_change=int(((ed-eda)>0).sum()),
              exp_after_change_no_detect_before=int(((eda>0)).sum()),
              unmon_fires_mean=float(uf.mean()),undetected_unmon=int(((~det)&(uf>0)).sum()))
    if row: out[f'{v}_{n}']=row
out['bounds']={str(n):BB(n) for n in [500,1000,2000,5000,20000]}
json.dump(out,open(f'{D}/summary_horizon.json','w'),indent=1)
for k,r in out.items():
    if k=='bounds': print(k,{a:round(b,1) for a,b in r.items()}); continue
    print('==',k)
    for c,x in r.items():
        print(' ',c,{a:(tuple(round(q,4) for q in b) if isinstance(b,tuple) else (round(b,1) if isinstance(b,float) else b)) for a,b in x.items()})
