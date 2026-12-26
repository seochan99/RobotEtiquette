"""Batched prefix-cached scores must match plain single-prompt scores."""
import sys,numpy as np,mlx.core as mx,time
from src.run import *
s=Scorer(sys.argv[1]); sy,u=build("P","gift",0,1,20); cs=C[::12]+["__none__"]
q=[s.ids(sy,fill(u,c)) for c in cs]
if "-v" in sys.argv: print(s.t.decode(q[0]))
t=time.time();a=s.score(q);t1=time.time()-t
b=[]
for x in q:
    o=s.m(mx.array([x]))[0,-1].astype(mx.float32); o=o-mx.logsumexp(o); b.append([o[s.ab[0]].item(),o[s.ab[1]].item()])
b=np.array(b); print(sys.argv[1],"max|diff| in log-odds",np.abs((a[:,0]-a[:,1])-(b[:,0]-b[:,1])).max(),"mass",np.exp(b).sum(1).min().round(3),"lo",(b[:,0]-b[:,1]).round(2),round(t1,2),"s")
