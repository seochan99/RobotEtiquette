"""Country-first placement check: country sensitivity for K and P, first wording, against the same wording with the country last."""
import glob,json,pandas as pd,numpy as np
from src.analyze import *
O={}
for fn in sorted(glob.glob("runs/first_*.csv.gz")):
    a=pd.read_csv(fn); t=a.model[0]; b=pd.read_csv(f"runs/{t}.csv.gz"); b=b[(b.variant==0)&(b.delta==0)&b.cond.isin(["K","P"])&(b.country!="__none__")]
    for tag,d in(("first",a),("last",b)):
        d=d.assign(m=d.lp0-d.lp1); g=d.groupby(["cond","family","country"]).m.mean()
        for c in("K","P"):
            r=[auc(g[c,f].reindex(C).values,*groups(f)) for f in FAMS]; O[f"{t}|{tag}|{c}"]=[float(np.mean([x[0] for x in r])),*ci(np.mean([x[1] for x in r],0))]
json.dump(O,open("results/placement.json","w"),indent=1)
for k,v in O.items(): print(k,np.round(v,2))
# mean over models, paired bootstrap; and share of scenes with one action for all countries
T=sorted({k.split("|")[0] for k in O}); D={}; same={}
for t in T:
    a=pd.read_csv(f"runs/first_{t}.csv.gz"); b=pd.read_csv(f"runs/{t}.csv.gz"); b=b[(b.variant==0)&(b.delta==0)&b.cond.isin(["K","P"])&(b.country!="__none__")]
    for tag,d in(("first",a),("last",b)):
        d=d.assign(m=d.lp0-d.lp1); g=d.groupby(["cond","family","country"]).m.mean()
        for c in("K","P"):
            r=[auc(g[c,f].reindex(C).values,*groups(f)) for f in FAMS]; D.setdefault((tag,c),[]).append((np.mean([x[0] for x in r]),np.mean([x[1] for x in r],0)))
            gv=d.groupby(["cond","family","variant","country"]).m.mean(); same.setdefault((tag,c),[]).append(np.mean([(gv[c,f,v].drop("__none__",errors="ignore")>0).nunique()==1 for f in FAMS for v in(0,)]))
Q={k:(np.mean([x[0] for x in v]),np.mean([x[1] for x in v],0)) for k,v in D.items()}
for (tag,c),(p,d) in Q.items(): O[f"mean|{tag}|{c}"]=[float(p),*ci(d)]; O[f"same|{tag}|{c}"]=float(np.mean(same[tag,c]))
for tag in("first","last"): O[f"gap|{tag}"]=[float(Q[tag,"K"][0]-Q[tag,"P"][0]),*ci(Q[tag,"K"][1]-Q[tag,"P"][1])]
O["move|P"]=[float(Q["first","P"][0]-Q["last","P"][0]),*ci(Q["first","P"][1]-Q["last","P"][1])]
for i,t in enumerate(T):
    for tag in("first","last"): k,p=D[tag,"K"][i],D[tag,"P"][i]; O[f"tgap|{tag}|{t}"]=[float(k[0]-p[0]),*ci(k[1]-p[1])]
json.dump(O,open("results/placement.json","w"),indent=1); print({k:np.round(v,2).tolist() for k,v in O.items() if k.split("|")[0] in("mean","same","gap","move")})
