import json, numpy as np
from scipy.stats import beta
def cp(k,n):
    lo=beta.ppf(0.025,k,n-k+1) if k>0 else 0.0; hi=beta.ppf(0.975,k+1,n-k) if k<n else 1.0; return lo,hi
names={'none':'No maintenance','oracle':'Oracle (retires D at ν)','modeA':'Mode A (grid, restarts)','modeA_noR':'Grid mixture, no restarts',
 'plugA':'Plug-in bets, restarts','plugA_noR':'Plug-in bets, no restarts','modeB':'Mode B-F (grid)'}
out={}
for nu in [0,10000]:
    d=json.load(open(f'results_rev/REV_nu{nu}_a0.05_k0.4.json')); R=d['R']
    print('nu',nu)
    for k,v in d['methods'].items():
        pre=v['steps_pre']; post=v['steps_post']
        eR=np.array(v['errR_post']); nd=np.array(v['ndef_post']); inh=np.array(v['inh']); ie=np.array(v['inh_err'])
        tot5=(eR+0.5*nd)/post; tot85=(eR+0.15*nd)/post
        rec=v['recall']; f=v['runs_with_false']
        row=dict(recall=rec, false_runs=f, false_ci=cp(f,R), EE=v['EE_mean'],
                 err_rule=eR.mean(), def_share=nd.mean()/post, inh=inh.mean(), inh_err_rate=(ie.sum()/inh.sum() if inh.sum() else float('nan')),
                 tot_err_d50=tot5.mean(), tot_err_d85=tot85.mean(), tot50_sd=tot5.std(ddof=1)/np.sqrt(R), tot85_sd=tot85.std(ddof=1)/np.sqrt(R),
                 pre_err=(np.array(v['errR_pre'])+0.5*np.array(v['ndef_pre'])).mean()/max(pre,1))
        out[f'{nu}_{k}']=row
        print(f"  {names[k]:30s} recall {rec:.3f} false {f:3d} EE {v['EE_mean']:7.1f} ruleErr {eR.mean():7.1f} default% {100*row['def_share']:5.2f} inh {inh.mean():7.1f} inhErr {row['inh_err_rate']:.3f} tot(d=.5) {row['tot_err_d50']:.4f} tot(d=.85) {row['tot_err_d85']:.4f} pre {row['pre_err']:.4f}")
json.dump(out,open('results_rev/summary_rev.json','w'),indent=1,default=float)
