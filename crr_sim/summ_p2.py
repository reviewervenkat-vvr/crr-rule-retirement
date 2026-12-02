import json, glob, os, numpy as np
from scipy.stats import beta
def cp(k,n): return (0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)), 1.0 if k==n else float(beta.ppf(.975,k+1,n-k)))
out={}
def alt(f,tag):
    d=json.load(open(f)); R=d['R']
    for k,v in d['methods'].items():
        dl=np.array(v['delays_all']); ok=dl[dl>=0]; det=v['detect']
        r=dict(file=f,R=R,T=d['T'],nu=d['nu'],m=d['m'],pi=d['pi_after'],alpha=d['alpha'],grid=d['grid_k'],drop=d['drop_rule'],
               detect=det/R,detect_ci=cp(det,R),median=float(np.median(ok)) if len(ok) else None,mean=float(np.mean(ok)) if len(ok) else None,
               false_any=v['false_any'],fires_drop=d['mean_fires_per_rule'][d['drop_rule']])
        out[f"{tag}|{k}"]=r
        print(f"{tag:42s} {k:6s} det {det:3d}/{R} med {r['median']} mean {r['mean'] and round(r['mean'],1)} otherfalse {v['false_any']} fires {r['fires_drop']:.0f}")
def null(f,tag):
    d=json.load(open(f))
    for k,v in d['methods'].items():
        n=v['runs_with_false']; out[f"{tag}|{k}"]=dict(k=n,R=d['R'],rate=n/d['R'],ci=cp(n,d['R']))
        print(f"{tag:42s} {k:6s} FWER {n}/{d['R']} {[round(x,4) for x in cp(n,d['R'])]}")
def rev(f,tag):
    d=json.load(open(f)); R=d['R']
    for k,v in d['methods'].items():
        eR=np.array(v['errR_post']);
        r=dict(recall=v['recall'],false_runs=v['runs_with_false'],false_ci=cp(v['runs_with_false'],R),EE=v['EE_mean'],
               true_total=v['true_ret_total'],false_total=v['false_ret_total'],cov_false=v['cov_false'],cov_just=v['cov_just'],ruleErr=float(eR.mean()))
        # median delay over all failing rules that were retired
        dl=np.concatenate([np.array(x) for x in v['delay'].values()]); ok=dl[dl>=0]
        r['median_delay']=float(np.median(ok)) if len(ok) else None
        out[f"{tag}|{k}"]=r
        print(f"{tag:42s} {k:9s} recall {r['recall']:.3f} falseruns {r['false_runs']:3d}/{R} falseTot {r['false_total']} EE {r['EE']:7.1f} med {r['median_delay']} ruleErr {r['ruleErr']:.1f}")
def het(f,tag):
    d=json.load(open(f)); n=d['rb_seeds']*d['R']
    for k in d['per_rb'][0]['methods']:
        S=lambda key: sum(p['methods'][k][key] for p in d['per_rb'])
        M=lambda key: float(np.mean([p['methods'][k][key] for p in d['per_rb']]))
        r=dict(runs=n,own=S('runs_false_own')/n,own_ci=cp(S('runs_false_own'),n),comp=S('runs_false_comp')/n,comp_ci=cp(S('runs_false_comp'),n),
               just=S('just_total')/n,EE=M('EE_mean'))
        out[f"{tag}|{k}"]=r
        print(f"{tag:42s} {k:6s} own {r['own']:.4f} comp {r['comp']:.4f} just {r['just']:.2f} EE {r['EE']:.1f}")
for f in sorted(glob.glob('results_p2/**/*.json',recursive=True)):
    tag=f[len('results_p2/'):-5]; b=os.path.basename(f)
    if b.startswith('ALT'): alt(f,tag)
    elif b.startswith('N0'): null(f,tag)
    elif b.startswith('REV'): rev(f,tag)
    elif b.startswith('HET'): het(f,tag)
json.dump(out,open('results_p2/summary_p2.json','w'),indent=1,default=float)
