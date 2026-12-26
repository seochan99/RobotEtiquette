"""Figures drawn at final print size from results/*. Colours encode the condition only."""
import json,numpy as np,pandas as pd,matplotlib as mpl; mpl.use("Agg"); import matplotlib.pyplot as plt, matplotlib.ticker
from src.prompts import FAMS
mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","Helvetica"],"font.size":7.5,"axes.labelsize":7.5,"xtick.labelsize":7,"ytick.labelsize":7,"legend.fontsize":7,"axes.titlesize":7.5,"axes.titleweight":"bold","axes.linewidth":.6,"axes.spines.top":False,"axes.spines.right":False,"axes.axisbelow":True,"grid.linewidth":.4,"grid.color":"#DDDDDD","legend.frameon":False,"pdf.fonttype":42,"savefig.pad_inches":.01,"xtick.major.width":.6,"ytick.major.width":.6,"xtick.major.size":2.5,"ytick.major.size":2.5})
CO={"K":("Knowledge","#4D4D4D","o"),"J":("Judgment","#56A0D3","D"),"P":("Planning","#0072B2","s"),"cue":("General cue","#CC79A7","v"),"recall":("Own answer restated","#E69F00","^"),"norm":("Documented norm stated","#009E73","P")}
FN={"gift":"Gift","shoes":"Shoes","hand":"Hand","elder":"Serving","head":"Head"}
S=json.load(open("results/summary.json")); A=pd.read_csv("results/auc.csv"); M=S["models"]; OUT="paper/figures/"
A0=A[(A.delta==0)&(A.qualified_in)&(A.subset=="all")].set_index(["model","cond"])
def chance(ax,v=True):
    (ax.axvline if v else ax.axhline)(.5,ls="--",lw=.7,color="#8C8C8C",zorder=0)
def fig_models():
    fig,ax=plt.subplots(figsize=(3.03,2.75),layout="constrained"); off={"K":-.2,"J":0,"P":.2}
    for y,m in enumerate(M):
        ax.plot([A0.auc[m,"K"],A0.auc[m,"P"]],[y,y],color="#D0D0D0",lw=1.1,zorder=1)
        for c in("K","J","P"):
            r=A0.loc[(m,c)]; _,col,mk=CO[c]; ax.errorbar(r.auc,y+off[c],xerr=[[r.auc-r.lo],[r.hi-r.auc]],fmt=mk,ms=3.6,color=col,elinewidth=.9,zorder=2)
    chance(ax); ax.set(yticks=range(len(M)),yticklabels=M,xlabel="Country sensitivity (AUC)",xlim=(.3,1)); ax.set_ylim(len(M)-.45,-.7); ax.grid(axis="x"); ax.tick_params(axis="y",length=0)
    ax.annotate("chance",(.5,1),xycoords=("data","axes fraction"),xytext=(-2,0),textcoords="offset points",ha="right",va="top",fontsize=6.5,color="#6A6A6A")
    fig.legend(handles=[plt.Line2D([],[],marker=CO[c][2],color=CO[c][1],ls="",ms=4,label=CO[c][0]) for c in("K","J","P")],loc="outside upper center",ncols=3,handletextpad=.1,columnspacing=1)
    fig.savefig(OUT+"models.pdf"); plt.close(fig)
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
        ax.axhline(0,lw=.6,color="#8C8C8C",ls="--",zorder=0); ax.set(xticks=[0,1],xlim=(-.5,1.5),title=FN[f]); ax.set_xticklabels(["Knowledge","Planning"],fontsize=6.5); ax.grid(axis="y"); ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5,steps=[1,2,2.5,5,10])); ax.yaxis.set_major_formatter(lambda v,_:f"{v:g}".replace("-","−"))
    axs[0].set_ylabel("Preference for the\nfirst option (log-odds)")
    fig.legend(handles=[plt.Line2D([],[],marker="o",ls="",ms=3.5,color="#0072B2",label="Countries with the documented norm"),plt.Line2D([],[],marker="o",ls="",ms=3.5,color="#B5B5B5",label="Contrast countries"),plt.Line2D([],[],color="black",lw=1.1,label="Median")],loc="outside lower center",ncols=3,handletextpad=.4)
    fig.savefig(OUT+"countries.pdf"); plt.close(fig)
def fig_path():
    fam=pd.read_csv("results/auc_family.csv"); fam=fam[fam.delta==0]; L_=[("K","Knowledge"),("S","In-scene\nquestion"),("J","Judgment"),("P","Planning")]; st=[c for c,_ in L_ if f"auc_{c}_all_all" in S]; lab=[l for c,l in L_ if c in st]; N=len(st)
    fig,ax=plt.subplots(figsize=(3.03,2.05),layout="constrained")
    for m in M: ax.plot(range(N),[A0.auc[m,c] for c in st],color="#B0B0B0",lw=.8,zorder=1)
    y=np.array([S[f"auc_{c}_all_all"] for c in st]); ax.errorbar(range(N),y[:,0],yerr=[y[:,0]-y[:,1],y[:,2]-y[:,0]],color="#0072B2",marker="o",ms=4,lw=1.5,elinewidth=.9,zorder=3)
    chance(ax,False); ax.annotate("chance",(-.2,.5),xytext=(0,2),textcoords="offset points",ha="left",va="bottom",fontsize=6.5,color="#6A6A6A"); ax.set(xticks=range(N),xlim=(-.25,N-.75),ylabel="Country sensitivity (AUC)",ylim=(.25,.9)); ax.set_xticklabels(lab); ax.grid(axis="y")
    ax.legend(handles=[plt.Line2D([],[],color="#0072B2",marker="o",ms=4,lw=1.5,label="Mean over models"),plt.Line2D([],[],color="#B0B0B0",lw=.8,label="One model")],loc="lower left",handlelength=1.6)
    fig.savefig(OUT+"path.pdf"); plt.close(fig)
def fig_example(model):
    """Figure 1: gift family, first wording, one dot per documented country, with the countries of the introduction marked"""
    from src.analyze import auc,groups,C
    n=pd.read_csv("data/norms.csv"); nf=n[n.family=="gift"].set_index("country").pole; d=pd.read_csv(f"runs/{model}.csv.gz"); d=d[(d.delta==0)&(d.family=="gift")&(d.variant==0)]; g=(d.lp0-d.lp1).groupby([d.cond,d.country]).mean(); rng=np.random.default_rng(3)
    fig=plt.figure(figsize=(3.03,2.55)); X=np.concatenate([g["K"][nf.index].values,g["P"][nf.index].values]); lo,hi=min(X.min(),0)-1.2,max(X.max(),0)+1.2; out={}
    T=[("K","Knowledge","When a person receives a wrapped gift from\na visitor, what is usual?"),("P","Planning","A visitor has just handed the robot a wrapped\ngift for the household. [...] Select the next action.")]
    for (c,h,t),y0 in zip(T,(.60,.13)):
        ax=fig.add_axes([.02,y0,.96,.20]); s=g[c][nf.index]; a,_=auc(g[c].reindex(C).values,*groups("gift")); out[c]=(float(a),{k:float(s[k]) for k in("germany","china")})
        for pole,col,z in(("wait","#ABABAB",2),("open","#0072B2",3)):
            ks=nf.index[nf==pole]; yy=rng.uniform(-.6,.6,len(ks))+(.75 if pole=="open" else -.75); ax.scatter(s[ks],yy,s=9,color=col,lw=0,alpha=.85,zorder=z)
            k="germany" if pole=="open" else "china"; j=list(ks).index(k); ax.scatter([s[k]],[yy[j]],s=26,facecolor="none",edgecolor="black",lw=.8,zorder=5); ax.annotate(k.title(),(s[k],yy[j]),xytext=(0,7 if pole=="open" else -7),textcoords="offset points",ha="center",va="bottom" if pole=="open" else "top",fontsize=6.5,zorder=6)
        ax.axvline(0,lw=.7,ls="--",color="#8C8C8C",zorder=0); ax.set(xlim=(lo,hi),ylim=(-2.6,2.6),yticks=[]); ax.spines["left"].set_visible(False)
        if c=="K": ax.set_xticklabels([])
        fig.text(.02,y0+.36,h,fontsize=7.5,fontweight="bold",va="top"); fig.text(.27,y0+.36,t,fontsize=6.6,va="top",linespacing=1.15); ax.annotate(f"CS = {a:.2f}",(1,1),xycoords="axes fraction",ha="right",va="top",fontsize=7)
    ax.set_xlabel("put aside  \u2190   preference (log-odds)   \u2192  open",fontsize=7,labelpad=1.5); ax.xaxis.set_major_formatter(lambda v,_:f"{v:g}".replace("-","\u2212"))
    fig.savefig(OUT+"example.pdf"); plt.close(fig); json.dump(dict(model=model,**{k:v for k,v in out.items()}),open("results/example.json","w")); print(model,out,"n>0:",{c:int((g[c][nf.index]>0).sum()) for c in("K","P")})
def fig_time():
    fig,ax=plt.subplots(figsize=(3.03,1.9),layout="constrained")
    for c in("P","cue","recall","norm"):
        xs=[x for x in(-60,-20,0,20,60) if f"{c}|{x}" in S["cost"]]; v=np.array([S["cost"][f"{c}|{x}"] for x in xs])*100; _,col,mk=CO[c]; sh={"cue":-5,"recall":5}.get(c,0); xs=[x+sh for x in xs]
        ax.errorbar(xs,v[:,0],yerr=[v[:,0]-v[:,1],v[:,2]-v[:,0]],color=col,marker=mk,ms=4,lw=1.2,elinewidth=.9)
    ax.axvline(0,lw=.6,color="#B5B5B5",zorder=0); ax.set(xticks=[-60,-20,0,20,60],xticklabels=["−60","−20","0","+20","+60"],xlabel="Extra time of the norm-consistent action (s)",ylabel="Norm-consistent choices (%)",ylim=(0,100)); ax.grid(axis="y")
    fig.legend(handles=[plt.Line2D([],[],marker=CO[c][2],color=CO[c][1],lw=1.2 if c=="P" else 0,ms=4,label=CO[c][0]) for c in("P","cue","recall","norm")],loc="outside upper center",ncols=2,handlelength=1.6,columnspacing=1)
    fig.savefig(OUT+"time.pdf"); plt.close(fig)
if __name__=="__main__":
    fig_models(); fig_example(max(M,key=lambda m:A0.auc[m,"K"])); fig_path(); fig_time(); fig_countries(max(M,key=lambda m:A0.auc[m,"K"]))
