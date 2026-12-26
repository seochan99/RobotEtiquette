"""Compares scores of the run configuration with scores computed with 32-bit precision in every layer."""
import glob,json,pandas as pd,numpy as np
from src.analyze import *
O={}
for fn in sorted(glob.glob("runs/f32_*.csv.gz")):
    a=pd.read_csv(fn); t=a.model[0]; b=pd.read_csv(f"runs/{t}.csv.gz"); b=b[(b.delta==0)&b.cond.isin(["K","P"])&(b.country!="__none__")]; r={}
    for tag,d in(("f32",a),("run",b)):
        d=d.assign(m=d.lp0-d.lp1); g=d.groupby(["cond","family","country"]).m.mean(); r[tag]=g
        for c in("K","P"): O[f"{t}|{tag}|{c}"]=float(np.mean([auc(g[c,f].reindex(C).values,*groups(f))[0] for f in FAMS]))
    for c in("K","P"):
        z=[pd.concat([r["f32"][c,f],r["run"][c,f]],axis=1).corr("spearman").iloc[0,1] for f in FAMS]; O[f"{t}|corr|{c}"]=[float(np.mean(z)),float(np.min(z))]; O[f"{t}|flips|{c}"]=int(((r["f32"][c]>0)!=(r["run"][c]>0)).sum())
json.dump(O,open("results/precision.json","w"),indent=1); print(O)
