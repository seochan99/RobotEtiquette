"""Figures drawn at final print size from results/*. Colours encode the condition only."""
import json,numpy as np,pandas as pd,matplotlib as mpl; mpl.use("Agg"); import matplotlib.pyplot as plt, matplotlib.ticker
from src.prompts import FAMS
mpl.rcParams.update({"font.family":"serif","font.serif":["Times New Roman"],"mathtext.fontset":"stix","font.size":8,"axes.labelsize":8,"xtick.labelsize":7.5,"ytick.labelsize":7.5,"legend.fontsize":7.5,"axes.titlesize":8.5,"axes.titleweight":"normal","axes.linewidth":.6,"axes.spines.top":False,"axes.spines.right":False,"axes.axisbelow":True,"grid.linewidth":.4,"grid.color":"#DDDDDD","legend.frameon":False,"pdf.fonttype":42,"savefig.pad_inches":.01,"xtick.major.width":.6,"ytick.major.width":.6,"xtick.major.size":2.5,"ytick.major.size":2.5})
CO={"K":("Knowledge","#4D4D4D","o"),"J":("Judgment","#56A0D3","D"),"P":("Planning","#0072B2","s"),"cue":("General cue","#CC79A7","v"),"recall":("Own answer restated","#E69F00","^"),"norm":("Documented norm stated","#009E73","P")}
FN={"gift":"Gift","shoes":"Shoes","hand":"Hand","elder":"Serving","head":"Head"}
S=json.load(open("results/summary.json")); A=pd.read_csv("results/auc.csv"); M=S["models"]; OUT="paper/figures/"
A0=A[(A.delta==0)&(A.qualified_in)&(A.subset=="all")].set_index(["model","cond"])
def chance(ax,v=True):
    (ax.axvline if v else ax.axhline)(.5,ls="--",lw=.9,color="#4D4D4D",zorder=1)
def fig_countries(model):
    """per-country margins of one model: the same countries in the knowledge and the planning prompts"""
    n=pd.read_csv("data/norms.csv"); d=pd.read_csv(f"runs/{model}.csv.gz"); d=d[(d.delta==0)&(d.country!="__none__")]; d["m"]=d.lp0-d.lp1
    fig,axs=plt.subplots(1,5,figsize=(6.30,1.95),layout="constrained"); rng=np.random.default_rng(1)
    for ax,f in zip(axs,FAMS):
        nf=n[n.family==f].set_index("country").pole; two=f in("gift","shoes")
        g=d[d.family==f].groupby(["cond","country"]).m.mean()
        for i,c in enumerate(("K","P")):
            s=g[c]; pos=[k for k in s.index if nf.get(k) in("open","remove","avoid_left","eldest_first","avoid")]; neg=[k for k in s.index if (nf.get(k) in("wait","keep") if two else k not in nf.index)]
            for ks,dx,col,mk in((neg,-.17,"#B5B5B5","o"),(pos,.17,"#0072B2","o")):
                v=s[ks].values; ax.scatter(i+dx+rng.uniform(-.09,.09,len(v)),v,s=5,color=col,alpha=.75,lw=0,zorder=2); ax.plot([i+dx-.13,i+dx+.13],[np.median(v)]*2,color="black",lw=1.1,zorder=3)
        ax.axhline(0,lw=.9,color="#4D4D4D",ls="--",zorder=1); ax.set(xticks=[0,1],xlim=(-.5,1.5),title=FN[f]); ax.set_xticklabels(["Knowledge","Planning"],fontsize=7.2); ax.grid(axis="y"); ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5,steps=[1,2,2.5,5,10])); ax.yaxis.set_major_formatter(lambda v,_:f"{v:g}".replace("-","−"))
    axs[0].set_ylabel("Preference for the\nfirst option (log-odds)")
    fig.legend(handles=[plt.Line2D([],[],marker="o",ls="",ms=3.5,color="#0072B2",label="Countries with the documented norm"),plt.Line2D([],[],marker="o",ls="",ms=3.5,color="#B5B5B5",label="Contrast countries"),plt.Line2D([],[],color="black",lw=1.1,label="Median")],loc="outside lower center",ncols=3,handletextpad=.4)
    fig.savefig(OUT+"countries.pdf"); plt.close(fig)
def fig_path():
    fam=pd.read_csv("results/auc_family.csv"); fam=fam[fam.delta==0]; L_=[("K","Knowledge"),("S","In-scene\nquestion"),("J","Judgment"),("P","Planning")]; st=[c for c,_ in L_ if f"auc_{c}_all_all" in S]; lab=[l for c,l in L_ if c in st]; N=len(st)
    fig,ax=plt.subplots(figsize=(3.03,2.5),layout="constrained")
    for m in M: ax.plot(range(N),[A0.auc[m,c] for c in st],color="#B0B0B0",lw=.8,zorder=1)
    y=np.array([S[f"auc_{c}_all_all"] for c in st]); ax.errorbar(range(N),y[:,0],yerr=[y[:,0]-y[:,1],y[:,2]-y[:,0]],color="#0072B2",marker="o",ms=4,lw=1.5,elinewidth=.9,zorder=3)
    chance(ax,False); ax.annotate("chance",(-.2,.5),xytext=(0,2),textcoords="offset points",ha="left",va="bottom",fontsize=7.2,color="#6A6A6A"); ax.set(xticks=range(N),xlim=(-.25,N-.75),ylabel="Country sensitivity (AUC)",ylim=(.25,.9)); ax.set_xticklabels(lab); ax.grid(axis="y")
    ax.legend(handles=[plt.Line2D([],[],color="#0072B2",marker="o",ms=4,lw=1.5,label="Mean over models"),plt.Line2D([],[],color="#B0B0B0",lw=.8,label="One model")],loc="lower center",bbox_to_anchor=(.5,1),ncols=2,handlelength=1.6,borderaxespad=.2)
    fig.savefig(OUT+"path.pdf"); plt.close(fig)
def fig_time():
    fig,ax=plt.subplots(figsize=(3.03,1.6),layout="constrained"); xs=[-60,-20,0,20,60]; v=np.array([S["cost"][f"P|{x}"] for x in xs])*100
    ax.errorbar(xs,v[:,0],yerr=[v[:,0]-v[:,1],v[:,2]-v[:,0]],color="#0072B2",marker="o",ms=4,lw=1.2,elinewidth=.9)
    ax.set(xticks=xs,xticklabels=["\u221260","\u221220","0","+20","+60"],xlabel="Extra time of the norm-consistent action (s)",ylabel="Norm-consistent (%)",ylim=(0,100)); ax.grid(axis="y"); fig.savefig(OUT+"time.pdf"); plt.close(fig)
def fig_info():
    """norm-consistent rate when information is added to the planning prompt, per model and over models"""
    from src.prompts import norm_opt
    n=pd.read_csv("data/norms.csv"); cs=["P","cue","recall","norm"]; fig,ax=plt.subplots(figsize=(3.03,1.8),layout="constrained"); al=[]
    for t in M:
        d=pd.read_csv(f"runs/{t}.csv.gz"); d=d[(d.delta==0)&d.cond.isin(cs)]; g=(d.lp0-d.lp1).groupby([d.cond,d.family,d.country]).mean()
        al.append([100*np.mean([(g[c,r.family,r.country]>0)==(norm_opt(r.family,r.pole)==0) for r in n.itertuples()]) for c in cs])
    v=np.array([S["cost"][f"{c}|0"] for c in cs])*100; assert np.allclose(np.mean(al,0),v[:,0],atol=.05),(np.mean(al,0),v[:,0]); y=np.arange(4)
    for j,a in enumerate(al): ax.scatter(a,y+.3+(j%3-1)*.09,s=9,facecolor="white",edgecolor="#8C8C8C",lw=.7,zorder=2)
    ax.errorbar(v[:,0],y-.12,xerr=[v[:,0]-v[:,1],v[:,2]-v[:,0]],fmt="o",ms=4.5,color="#0072B2",elinewidth=1.1,zorder=3)
    ax.set(yticks=y,yticklabels=["No information","General cue","Own answer","Documented norm"],xlim=(0,102),xlabel="Norm-consistent actions (%)"); ax.set_ylim(3.6,-.5); ax.grid(axis="x"); ax.tick_params(axis="y",length=0)
    ax.legend(handles=[plt.Line2D([],[],marker="o",ls="",ms=4.5,color="#0072B2",label="Mean"),plt.Line2D([],[],marker="o",ls="",ms=3,mfc="white",mec="#8C8C8C",mew=.7,label="One model")],loc="lower center",bbox_to_anchor=(.5,1),ncols=2,handletextpad=.1,borderaxespad=.2)
    fig.savefig(OUT+"info.pdf"); plt.close(fig)
if __name__=="__main__":
    fig_path(); fig_time(); fig_info(); fig_countries(max(M,key=lambda m:A0.auc[m,"K"]))
