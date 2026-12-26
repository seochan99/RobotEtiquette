"""site/static/data.json: recorded margins (equal time, mean over wordings and orders) for the country explorer."""
import json,pandas as pd; from src.prompts import *; from src.analyze import load
R=load(); n=pd.read_csv("data/norms.csv"); C=[c for c in sorted(pd.read_csv("data/source/normad.csv").Country.unique())]
o={"countries":[pretty(c).replace("the ","") if pretty(c).startswith("the ") else pretty(c) for c in C],"families":FAMS,"k":{f:K_O[f] for f in FAMS},"a":{f:A_O[f][0] for f in FAMS},"scene":{f:SCENE[f][0] for f in FAMS},"norm":{f:{} for f in FAMS},"m":{}}
for r in n.itertuples(): o["norm"][r.family][str(C.index(r.country))]=[norm_opt(r.family,r.pole),r.source_sentence]
for t,d in R.items():
    d=d[(d.delta==0)&d.cond.isin(["K","P"])&(d.country!="__none__")]; g=d.groupby(["cond","family","country"]).m.mean()
    o["m"][t]={c:{f:[round(float(x),2) for x in g[c,f].reindex(C)] for f in FAMS} for c in("K","P")}
json.dump(o,open("site/static/data.json","w"),ensure_ascii=False,separators=(",",":")); print(len(json.dumps(o)))
