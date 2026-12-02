import json, numpy as np, glob
from scipy.stats import beta
def cp(k,n):
    lo=0 if k==0 else beta.ppf(0.025,k,n-k+1); hi=1 if k==n else beta.ppf(0.975,k+1,n-k); return lo,hi
def boot(x,B=2000,seed=0):
    x=np.asarray(x,float); rng=np.random.default_rng(seed)
    if len(x)==0: return (np.nan,np.nan)
    m=[x[rng.integers(0,len(x),len(x))].mean() for _ in range(B)]; return np.percentile(m,[2.5,97.5])
out={}
for f in sorted(glob.glob('results_v4/RQ4_*.json')):
    d=json.load(open(f)); R=d['R']; tag=f.split('/')[-1][:-5]; out[tag]={}
    print('==',tag,'R',R)
    for k,v in d['methods'].items():
        ee=np.array(v['EE']); lo,hi=boot(ee)
        row={'EE':round(ee.mean(),1),'EE_ci':[round(lo,1),round(hi,1)],
             'false_runs':v['runs_with_false'],'false_ci':[round(x,3) for x in cp(v['runs_with_false'],R)],
             'false_tot':v['false_ret_total'],'true_tot':v['true_ret_total'],'recall':round(v['recall'],3),
             'cov_false_pct':round(100*v['cov_false'],2),'cov_just_pct':round(100*v['cov_just'],2)}
        prec = v['true_ret_total']/max(1,v['true_ret_total']+v['false_ret_total'])
        row['ret_precision']=round(prec,3)
        rm={}
        for j in d['D']:
            dl=np.array(v['delay'][str(j)]); fa=np.array(v['fires_after'][str(j)])
            det=dl>=0; rmst=np.where(det,dl,fa).mean()
            rm[j]={'det':round(det.mean(),3),'mean_det':round(dl[det].mean(),0) if det.any() else None,'rmst':round(rmst,0),'fires':round(fa.mean(),0)}
        row['rules']=rm
        out[tag][k]=row
        print(k,row)
json.dump(out,open('results_v4/summary_rq4.json','w'),indent=1)
