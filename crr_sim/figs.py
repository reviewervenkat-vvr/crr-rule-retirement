import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import beta
plt.rcParams.update({"font.size":9,"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#888","axes.labelcolor":"#333","xtick.color":"#555","ytick.color":"#555"})
M=[("modeA","CRR Mode A","#2a78d6","o"),("modeB","CRR Mode B","#eb6834","s"),
   ("ph","Page–Hinkley (per rule)","#1baf7a","^"),("binomB","Binomial, Bonferroni over rules","#eda100","D"),
   ("binom","Binomial, uncorrected","#e87ba4","v")]
cells=["N0","N1","N2","N3","N4"]; names={"N0":"N0\nat floor","N1":"N1\nabove floor","N2":"N2\ndependent","N3":"N3\nbenign shift","N4":"N4\nfeedback"}
def cp(k,n):
    lo=0 if k==0 else beta.ppf(.025,k,n-k+1); hi=1 if k==n else beta.ppf(.975,k+1,n-k); return lo,hi
fig,axs=plt.subplots(1,2,figsize=(7.2,3.2),sharey=True)
floor=4e-4
for ax,m in zip(axs,[5,20]):
    for i,(k,lab,col,mk) in enumerate(M):
        xs=np.arange(len(cells))+(i-2)*0.14
        for x,c in zip(xs,cells):
            d=json.load(open(f"results/{c}_m{m}.json")); R=d["R"]; v=d["methods"][k]["runs_with_false"]
            p=v/R; lo,hi=cp(v,R)
            ax.plot([x,x],[max(lo,floor),max(hi,floor)],color=col,lw=1.2)
            ax.plot(x,max(p,floor),marker=mk,ms=5,color=col,mec="white",mew=0.8,ls="none",label=lab if c=="N0" else None)
    ax.axhline(0.05,color="#333",lw=1,ls="--"); ax.text(4.45,0.058,"α = 0.05",ha="right",fontsize=8,color="#333")
    ax.set_yscale("log"); ax.set_ylim(3e-4,1.5); ax.set_xticks(range(5)); ax.set_xticklabels([names[c] for c in cells],fontsize=7.5)
    ax.set_title(f"m = {m} rules",fontsize=9,color="#222"); ax.grid(axis="y",color="#e6e6e6",lw=0.6); ax.set_axisbelow(True)
axs[0].set_ylabel("FWER (log scale; 0 plotted at axis floor)")
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc="lower center",ncol=3,frameon=False,fontsize=7.5,bbox_to_anchor=(0.5,-0.02))
fig.tight_layout(rect=(0,0.1,1,1)); fig.savefig("fig4_fwer.pdf"); fig.savefig("fig4_fwer.png",dpi=200)

fig,axs=plt.subplots(1,2,figsize=(8.4,3.3),sharey=True)
bound={"modeA":302,"modeB":666}
for ax,nu in zip(axs,[0,10000]):
    d=json.load(open(f"results/ALT_m20_nu{nu}.json")); R=d["R"]
    data=[];labs=[];cols=[]
    for k,lab,col,mk in M:
        v=d["methods"][k]; data.append(np.array(v["delays"]) if v["delays"] else np.array([np.nan]))
        short={"modeA":"Mode A","modeB":"Mode B","ph":"Page–Hinkley","binomB":"Binomial\n(Bonferroni)","binom":"Binomial\n(uncorrected)"}[k]
        labs.append(f"{short}\n({v['detect']}/{R})"); cols.append(col)
    bp=ax.boxplot([x[~np.isnan(x)] if np.any(~np.isnan(x)) else [0] for x in data],widths=0.5,patch_artist=True,showfliers=False)
    for b,c in zip(bp["boxes"],cols): b.set_facecolor(c); b.set_alpha(0.85); b.set_edgecolor("white")
    for med in bp["medians"]: med.set_color("#222")
    for k,y,ls in [("modeA",302,":"),("modeB",666,"--")]:
        ax.axhline(y,color="#555",lw=0.9,ls=ls)
    ax.text(0.55,302,"Mode A bound (8)",fontsize=7,va="bottom",ha="left",color="#444")
    ax.text(0.55,666,"Mode B bound (9)",fontsize=7,va="bottom",ha="left",color="#444")
    ax.set_xticks(range(1,6)); ax.set_xticklabels(labs,fontsize=6.8)
    ax.set_title("change at start (ν = 0)" if nu==0 else "change after ~2,300 healthy firings",fontsize=9,color="#222")
    ax.grid(axis="y",color="#e6e6e6",lw=0.6); ax.set_axisbelow(True)
axs[0].set_ylabel("firings from change to retirement")
fig.tight_layout(); fig.savefig("fig5_delay.pdf"); fig.savefig("fig5_delay.png",dpi=200)
print("ok")
