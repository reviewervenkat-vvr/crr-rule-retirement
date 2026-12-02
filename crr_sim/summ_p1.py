import json, glob, numpy as np
from scipy.stats import beta
def cp(k,n): return (0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)), 1.0 if k==n else float(beta.ppf(.975,k+1,n-k)))
out={}
for f in sorted(glob.glob('results_p1/HET_*.json')):
    d=json.load(open(f)); tag=f.split('HET_')[1][:-5]; n=d['rb_seeds']*d['R']; out[tag]={'runs':n}
    meths=d['per_rb'][0]['methods'].keys()
    for k in meths:
        S=lambda key: sum(p['methods'][k][key] for p in d['per_rb'])
        M=lambda key: float(np.mean([p['methods'][k][key] for p in d['per_rb']]))
        r={'own':S('runs_false_own')/n,'comp':S('runs_false_comp')/n,'cur':S('runs_false_cur')/n,
           'own_ci':cp(S('runs_false_own'),n),'comp_ci':cp(S('runs_false_comp'),n),'cur_ci':cp(S('runs_false_cur'),n),
           'just_per_run':S('just_total')/n,'justcur_per_run':S('just_cur_total')/n,'restarts_per_run':S('restart_events')/n,
           'EE':M('EE_mean'),'serr':M('serr_mean'),'def':M('def_share')}
        out[tag][k]=r
json.dump(out,open('results_p1/summary_p1.json','w'),indent=1)
for t,v in out.items():
    print('==',t,v['runs'])
    for k,r in v.items():
        if k=='runs': continue
        print(f"  {k:12s} own {r['own']:.4f} comp {r['comp']:.4f} cur {r['cur']:.4f} just {r['just_per_run']:.2f} justcur {r['justcur_per_run']:.2f} restarts {r['restarts_per_run']:.2f} EE {r['EE']:.1f} serr {r['serr']:.4f} def {r['def']:.3f}")
