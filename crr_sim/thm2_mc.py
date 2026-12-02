import numpy as np
rng=np.random.default_rng(7); tau=0.8; a=0.05
lam=np.array([0.05,0.10,0.20,0.40])/(1-tau); w=np.full(4,0.25)
def run(sched,R=20000):
    T=len(sched); W=np.ones((R,4)); alive=np.ones(R,bool); bad=0; ret=0; G=np.zeros(R)
    for t in range(T):
        pi=sched[t]; Z=rng.random(R)<pi
        W[alive]*= (1+lam[None,:]*(tau-Z[alive,None]))
        G+= pi-tau
        hit=alive & ((W@w)>=1/a)
        ret+=hit.sum(); bad+=(hit & (G>=-1e-12)).sum(); alive&=~hit
    return ret/R, bad/R
for name,s in [("boundary 0.80",[0.8]*4000),
               ("dip 0.65x100 then 0.95",[0.65]*100+[0.95]*3900),
               ("dip 0.60x300 then 0.90",[0.6]*300+[0.9]*3700),
               ("alternate 0.70/0.90 blocks of 50",([0.7]*50+[0.9]*50)*40),
               ("dip 0.50x60 then 0.82",[0.5]*60+[0.82]*3940)]:
    r,b=run(np.array(s)); print(f"{name:35s} retired {r:.4f}  false-on-average {b:.4f}")
