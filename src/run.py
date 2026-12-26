"""Score both answer letters for every (condition, family, variant, order, cost, country). Prefix is cached once, countries are batched."""
import sys,json,time,copy,itertools,os
import mlx.nn as nn, mlx.core as mx, numpy as np, pandas as pd
from mlx.utils import tree_map
from mlx_lm import load
from mlx_lm.models.cache import make_prompt_cache
from src.prompts import *
C=sorted(pd.read_csv("data/source/normad.csv").Country.unique())+["__none__"]
norms=pd.read_csv("data/norms.csv"); LAB={(r.family,r.country):norm_opt(r.family,r.pole) for r in norms.itertuples()}
def name(c): return NONE if c=="__none__" else pretty(c)
def fill(u,c): return (u.replace("a home in {C}",NONE) if c=="__none__" else u).replace("{C}",name(c))
class F32(nn.Module):
    """final norm whose output is cast to float32, so that logits are not rounded to half precision"""
    def __init__(s,n): super().__init__(); s.n=n
    def __call__(s,x): return s.n(x.astype(mx.float32)).astype(mx.float32)
def cast_head(m):
    for _,x in m.named_modules():
        if hasattr(x,"norm") and hasattr(x,"layers") and hasattr(x,"embed_tokens"): x.norm=F32(x.norm); return True
    raise RuntimeError("final norm not found")
class Scorer:
    def __init__(s,path):
        s.m,s.t=load(path); mx.set_wired_limit(int(7.5e9)); cast_head(s.m); s.nothink={"enable_thinking":False}
        enc=lambda x:s.t.encode(x,add_special_tokens=False)
        s.ab=[enc("A")[0],enc("B")[0]]; assert len(enc("A"))==1
    def ids(s,sys_,user):
        msgs=([{"role":"system","content":sys_}] if sys_ else [])+[{"role":"user","content":user}]
        try: x=s.t.apply_chat_template(msgs,add_generation_prompt=True,tokenize=False,**s.nothink)
        except Exception: x=s.t.apply_chat_template([{"role":"user","content":(sys_+"\n\n" if sys_ else "")+user}],add_generation_prompt=True,tokenize=False,**s.nothink)
        return s.t.encode(x,add_special_tokens=False)
    def score(s,seqs):
        n=min(map(len,seqs)); k=0
        while k<n-1 and all(q[k]==seqs[0][k] for q in seqs): k+=1
        cache=make_prompt_cache(s.m); s.m(mx.array([seqs[0][:k]]),cache=cache); mx.eval([c.state for c in cache])
        N=len(seqs)
        for c in cache:
            st=c.state; c.state=type(st)(mx.repeat(a,N,axis=0) if isinstance(a,mx.array) and a.ndim>=3 else a for a in st)
        L=[len(q)-k for q in seqs]; W=max(L)
        x=mx.array([q[k:]+[q[-1]]*(W-l) for q,l in zip(seqs,L)])
        out=s.m(x,cache=cache); out=out[mx.arange(N),mx.array(L)-1].astype(mx.float32)
        lp=out-mx.logsumexp(out,axis=-1,keepdims=True); r=lp[:,mx.array(s.ab)]; mx.eval(r); return np.array(r)
CONDS=[("K",0),("J",0),("P",0),("HJ",0),("HP",0)]+[("P",d) for d in(20,-20,60,-60)]+[("cue",0),("recall",0),("norm",0),("S",0)]
def main(path,tag,variants=(0,1,2)):
    """One file per condition under runs/parts/<tag>/, so an interrupted run resumes where it stopped."""
    out=f"runs/parts/{tag}"; os.makedirs(out,exist_ok=True); s=Scorer(path); t0=time.time(); belief={}
    for cond,d in CONDS:
        fn=f"{out}/{cond}_{d}.csv.gz"
        if cond=="recall" and not belief:
            k=pd.read_csv(f"{out}/K_0.csv.gz").assign(m=lambda x:x.lp0-x.lp1).groupby(["family","country"]).m.mean()
            belief={i:int(m<0) for i,m in k.items()}
        if os.path.exists(fn): continue
        rows=[]
        for f,v,o in itertools.product(FAMS,variants,(0,1)):
            sy,u=build(cond,f,v,o,d); cs=C
            if cond=="norm" or d!=0: cs=[c for c in C if (f,c) in LAB]
            if cond=="recall": cs=[c for c in C if c!="__none__"]
            def N(c): return RECALL[f][LAB[(f,c)] if cond=="norm" else belief[(f,c)]] if cond in("norm","recall") else ""
            lp=s.score([s.ids(sy,fill(u,c).replace("{N}",N(c))) for c in cs])
            for c,(a,b) in zip(cs,lp):
                l0,l1=(a,b) if o==0 else (b,a)
                rows.append((tag,cond,d,f,v,o,c,float(l0),float(l1),float(np.exp(a)+np.exp(b))))
        pd.DataFrame(rows,columns=COLS).to_csv(fn,index=False)
        print(tag,cond,d,round(time.time()-t0),flush=True)
    import glob
    pd.concat([pd.read_csv(x) for x in sorted(glob.glob(out+"/*.csv.gz"))]).to_csv(f"runs/{tag}.csv.gz",index=False); print(tag,"COMPLETE",flush=True)
COLS=["model","cond","delta","family","variant","order","country","lp0","lp1","mass"]
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
