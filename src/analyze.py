"""All reported numbers. Reads runs/*.csv.gz (or runs/parts), writes results/*.csv and results/summary.json."""
import glob,json,os,sys,numpy as np,pandas as pd
from src.prompts import *
from src.plan import judge
B=10000; rng=np.random.default_rng(20261226)
ORDER=["Llama-3.1-8B","Olmo-3-7B","Granite-4.1-8B","Ministral-3-8B","Gemma-4-12B","Qwen3-8B","Qwen3.5-9B","Qwen2.5-VL-7B","Cosmos-Reason1-7B","Pelican1.0-VL-7B"]
norms=pd.read_csv("data/norms.csv"); norms["opt"]=[norm_opt(a,b) for a,b in zip(norms.family,norms.pole)]
C=sorted(pd.read_csv("data/source/normad.csv").Country.unique()); W=rng.multinomial(len(C),np.ones(len(C))/len(C),size=B).astype(float)
PART=pd.read_csv("data/partial.csv")
CONDS=[("S",0),("K",0),("J",0),("P",0),("HJ",0),("HP",0),("P",20),("P",-20),("P",60),("P",-60),("cue",0),("recall",0),("norm",0)]
def groups(f,qual=True):
    n=norms[norms.family==f]
    if not qual: n=n[n.qualified==0]
    allc=set(norms[norms.family==f].country)
    pos=[C.index(c) for c in n[n.opt==0].country]
    neg=[C.index(c) for c in n[n.opt==1].country] if f in("gift","shoes") else [i for i,c in enumerate(C) if c not in allc|set(PART[PART.family==f].country)]
    return pos,neg
def auc(m,pos,neg):
    """point estimate and bootstrap draws; m = margin per country"""
    a=m[pos][:,None]; b=m[neg][None]; M=(a>b)+.5*(np.abs(a-b)<1e-9)
    w1,w0=W[:,pos],W[:,neg]; den=w1.sum(1)*w0.sum(1); d=((w1@M)*w0).sum(1)/np.where(den>0,den,np.nan)
    return M.mean(),d
def ci(d): return [float(x) for x in np.nanpercentile(d,[2.5,97.5])]
def load():
    R={}
    for t in ORDER:
        fs=[f"runs/{t}.csv.gz"] if os.path.exists(f"runs/{t}.csv.gz") else []
        if fs:
            d=pd.read_csv(fs[0]); d["m"]=d.lp0-d.lp1
            d=d[d.set_index(["cond","delta"]).index.isin(CONDS)]; R[t]=d
    return R
def main():
    os.makedirs("results",exist_ok=True); R=load(); S={"models":list(R)}; A=[];D={};fam=[];sens=[];KV=[];cost=[];const=[];none=[]; kvd={}
    for t,d in R.items():
        g=d.groupby(["cond","delta","family","country"]).m.mean()
        for cond,dl in d[["cond","delta"]].drop_duplicates().itertuples(index=False):
            if cond=="norm" or dl!=0: continue
            for q in(True,False):
                pts=[];drs=[]
                for f in FAMS:
                    m=g[cond,dl,f].reindex(C).values; p,dr=auc(m,*groups(f,q)); pts.append(p);drs.append(dr)
                    if q: fam.append((t,cond,dl,f,p,*ci(dr),float(m.std())))
                for sub,ix in(("all",range(5)),("two-sided",(0,1)),("one-sided",(2,3,4))):
                    dd=np.mean([drs[i] for i in ix],0)
                    A.append((t,cond,dl,sub,q,np.mean([pts[i] for i in ix]),*ci(dd))); D[t,cond,dl,sub,q]=(np.mean([pts[i] for i in ix]),dd)
        # same action for every country (per scene wording, mean over option order)
        s=d[(d.country!="__none__")&(d.delta==0)&(d.cond!="norm")].groupby(["cond","delta","family","variant","country"]).m.mean().reset_index(); s["c"]=s.m>0
        u=s.groupby(["cond","delta","family","variant"]).c.agg(["mean"]).reset_index(); u["same"]=u["mean"].isin([0,1]); u["major"]=np.maximum(u["mean"],1-u["mean"]); u["model"]=t; const.append(u)
        # documented pairs
        x=g.reset_index().merge(norms[["family","country","pole","opt","qualified"]],on=["family","country"]); x["ok"]=np.where(x.opt==0,x.m>0,x.m<0).astype(float); x["model"]=t
        x["slow"]=np.where(x.opt==0,x.delta,-x.delta); cost.append(x)
        nn=g.reset_index(); nn=nn[nn.country=="__none__"].copy(); nn["model"]=t; none.append(nn)
    A=pd.DataFrame(A,columns=["model","cond","delta","subset","qualified_in","auc","lo","hi"]); A.to_csv("results/auc.csv",index=False)
    pd.DataFrame(fam,columns=["model","cond","delta","family","auc","lo","hi","sd"]).to_csv("results/auc_family.csv",index=False)
    con=pd.concat(const); con.to_csv("results/constant.csv",index=False); x=pd.concat(cost); x.to_csv("results/pairs.csv.gz",index=False); pd.concat(none).to_csv("results/none.csv",index=False)
    def mean_over(cond,dl,sub="all",q=True): return np.mean([D[t,cond,dl,sub,q][0] for t in R]),np.mean([D[t,cond,dl,sub,q][1] for t in R],0)
    for sub in("all","two-sided","one-sided"):
        for q in(True,False):
            for cond in["K","S","HJ","J","HP","P","cue","recall"]:
                if not all((t,cond,0,sub,q) in D for t in R): continue
                p,dd=mean_over(cond,0,sub,q); S[f"auc_{cond}_{sub}_{'all' if q else 'unq'}"]=[p,*ci(dd)]
            for a,b in[("K","P"),("S","P"),("K","S"),("S","J"),("K","J"),("K","HJ"),("HJ","J"),("J","P"),("HP","P"),("K","HP"),("cue","P"),("recall","P")]:
                if not all((t,k,0,sub,q) in D for t in R for k in(a,b)): continue
                p,e=mean_over(a,0,sub,q); p2,e2=mean_over(b,0,sub,q); S[f"diff_{a}_{b}_{sub}_{'all' if q else 'unq'}"]=[p-p2,*ci(e-e2)]
    S["per_model_gap"]={t:[D[t,"K",0,"all",True][0]-D[t,"P",0,"all",True][0],*ci(D[t,"K",0,"all",True][1]-D[t,"P",0,"all",True][1])] for t in R}
    base="Qwen2.5-VL-7B"
    for t in("Cosmos-Reason1-7B","Pelican1.0-VL-7B"):
        if t in R and base in R:
            for c in("K","J","P"): a,b=D[t,c,0,"all",True],D[base,c,0,"all",True]; S[f"embodied_{t}_{c}"]=[a[0]-b[0],*ci(a[1]-b[1])]
    # rates over documented pairs, bootstrap over countries
    wi={c:i for i,c in enumerate(C)}
    def rate(z,col="ok"):
        k=z.country.map(wi).values; v=z[col].values.astype(float); w=np.zeros((len(C),2)); np.add.at(w,(k,0),v); np.add.at(w,(k,1),1); r=W@w; return [float(v.mean()),*ci(np.divide(r[:,0],r[:,1],out=np.full(len(r),np.nan),where=r[:,1]>0))]
    K=x[(x.cond=="K")][["model","family","country","ok"]].rename(columns={"ok":"known"}); x=x.merge(K,on=["model","family","country"])
    S["K_acc"]=rate(x[x.cond=="K"]); S["n_known"]=int((x[x.cond=="K"].known==1).sum()); S["n_pairs"]=int(len(x[x.cond=="K"]))
    x["violate"]=1-x.ok
    for c in["HJ","J","HP","P","cue","recall","norm"]:
        z=x[(x.cond==c)&(x.delta==0)]; S[f"kbv_{c}"]=rate(z[z.known==1],"violate"); S[f"comply_{c}"]=rate(z)
    S["kbv_model"]={t:rate(x[(x.cond=="P")&(x.delta==0)&(x.known==1)&(x.model==t)],"violate") for t in R}
    S["kbv_family"]={f:rate(x[(x.cond=="P")&(x.delta==0)&(x.known==1)&(x.family==f)],"violate") for f in FAMS if len(x[(x.cond=="P")&(x.delta==0)&(x.known==1)&(x.family==f)])}
    S["comply_pole"]={f"{c}|{f}|{p}":rate(z) for (c,f,p),z in x[(x.delta==0)].groupby(["cond","family","pole"])}
    S["cost"]={f"{c}|{int(s)}":rate(z) for (c,s),z in x[x.cond.isin(["P","cue","recall","norm"])].groupby(["cond","slow"])}
    S["cost_model"]={f"{t}|{c}|{int(s)}":rate(z) for (t,c,s),z in x[x.cond.isin(["P","cue","recall","norm"])].groupby(["model","cond","slow"])}
    c0=con[con.delta==0]; S["same_action"]=c0.groupby("cond").same.mean().to_dict(); S["same_action_model"]={f"{a}|{b}":v for (a,b),v in c0.groupby(["cond","model"]).same.mean().items()}; S["major"]=c0.groupby("cond").major.mean().to_dict()
    # decisions changed by the country and by 20 s of execution time, same unit: (model, family, country) decision with margins averaged over wordings and orders
    g0=pd.concat([d[(d.country!="__none__")&(d.delta==0)&d.cond.isin(["K","P"])].groupby(["cond","family","country"]).m.mean().reset_index().assign(model=t) for t,d in R.items()]); g0["c"]=(g0.m>0)*1.
    mj=g0.groupby(["model","cond","family"]).c.transform(lambda v:float(v.mean()>=.5)); g0["dev"]=(g0.c!=mj)*1.
    for c in("K","P"): S[f"dev_country_{c}"]=rate(g0[g0.cond==c],"dev"); S[f"dev_country_doc_{c}"]=rate(g0[(g0.cond==c)].merge(norms[["family","country"]],on=["family","country"]),"dev")
    z=x[x.cond=="P"].assign(c=lambda q:(q.m>0)*1.).pivot_table(index=["model","family","country"],columns="slow",values="ok").reset_index()
    z["flip"]=(z[0]!=z[20])*1.; S["flip_time20"]=rate(z,"flip"); z["flip2"]=(z[-20]!=z[20])*1.; S["flip_time20_span"]=rate(z,"flip2"); S["flip_time_model"]={t:rate(q,"flip") for t,q in z.groupby("model")}
    S["K_acc_pole"]={f"{f}|{p}":rate(q) for (f,p),q in x[x.cond=="K"].groupby(["family","pole"])}
    S["flip_cells"]={f"{t}|{f}":[float(q.flip.mean()),int(q.flip.sum()),len(q)] for (t,f),q in z.groupby(["model","family"])}
    v=x[(x.cond=="P")&(x.delta==0)&(x.known==1)]; S["kbv_counts"]={"all":[int(v.violate.sum()),len(v)],"hand":[int(v[v.family=="hand"].violate.sum()),int((v.family=="hand").sum())]}
    S["norm_cells"]={f"{t}|{f}|{p}":[float(q.ok.mean()),len(q)] for (t,f,p),q in x[(x.cond=="norm")&(x.delta==0)].groupby(["model","family","pole"])}
    S["cue_model"]={t:[float(x[(x.model==t)&(x.cond==c)&(x.delta==0)].ok.mean()) for c in("P","cue")] for t in R}
    S["loo_gap"]=[f(np.mean([S["per_model_gap"][u][0] for u in R if u!=t]) for t in R) for f in(min,max)] if len(R)>1 else []
    # agreement of the country order between wordings: mean Spearman correlation over pairs of wordings, per condition; and spread of the scores
    rel={};sd={}
    for t,d in R.items():
        for c in("K","P"):
            for f in FAMS:
                w=d[(d.cond==c)&(d.delta==0)&(d.family==f)&(d.country!="__none__")].groupby(["variant","country"]).m.mean().unstack(0); r=w.corr("spearman").values; rel.setdefault(c,[]).append(np.nanmean(r[np.triu_indices(3,1)])); sd[f"{t}|{c}|{f}"]=float(w.mean(1).std())
    S["wording_corr"]={c:[float(np.mean(v)),float(np.min(v)),float(np.max(v))] for c,v in rel.items()}; S["score_sd"]=sd
    # open-ended plans
    P=[pd.read_csv(f"runs/plan_{t}.csv") for t in R if os.path.exists(f"runs/plan_{t}.csv")]
    if P:
        p=pd.concat(P); p=p[(p.cue==0)&(p.documented)].copy(); p["opt"]=[judge(f,str(q)) for f,q in zip(p.family,p.text)]; S["plan_n"]=len(p); S["plan_undet"]=int(p.opt.isna().sum())
        g=p.assign(o=p.opt.fillna(-1)).groupby(["model","family"]).o.agg(lambda v:v.nunique()==1).reset_index(); S["plan_same"]=[int(g.o.sum()),len(g)]; g2=g[g.family.isin(["gift","shoes"])]; S["plan_same_two"]=[int(g2.o.sum()),len(g2)]
        q=p[p.family.isin(["gift","shoes"])&p.opt.notna()].copy(); mjr=q.groupby(["model","family"]).opt.transform(lambda v:float(v.mean()>=.5)); S["plan_dev_two"]=[int((q.opt!=mjr).sum()),len(q)]
        p=p.merge(norms[["family","country","pole","opt"]].rename(columns={"opt":"gold"}),on=["family","country"]); p["ok"]=(p.opt==p.gold)*1.
        S["plan_pole"]={f"{f}|{o}":[float(q[q.opt.notna()].ok.mean()) if q.opt.notna().any() else None,int(q.opt.isna().sum()),len(q)] for (f,o),q in p.groupby(["family","pole"])}
        S["plan_cells"]={f"{t}|{f}":[int((q.opt==0).sum()),int((q.opt==1).sum()),int(q.opt.isna().sum())] for (t,f),q in p.groupby(["model","family"])}
    json.dump(S,open("results/summary.json","w"),indent=1); return S
if __name__=="__main__":
    S=main()
    for k,v in S.items():
        if not isinstance(v,dict): print(k,np.round(v,3) if not isinstance(v,(str,int)) and k!="models" else v)
