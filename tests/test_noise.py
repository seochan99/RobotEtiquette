"""Does half precision in the trunk change country ordering? float32 trunk vs the run configuration, same prompts."""
import sys; from src.run import *; from scipy.stats import spearmanr
s=Scorer(sys.argv[1]); P=[]
for cond,f in(("K","gift"),("P","gift"),("P","elder"),("P","shoes")):
    sy,u=build(cond,f,0,0,0); P.append((cond,f,[s.ids(sy,fill(u,c)) for c in C[:38]]))
a=[s.score(q) for *_,q in P]; s.m.set_dtype(mx.float32); t=time.time(); b=[s.score(q) for *_,q in P]; t=time.time()-t
for (c,f,_),x,y in zip(P,a,b):
    x=x[:,0]-x[:,1]; y=y[:,0]-y[:,1]; print(c,f,"sd",y.std().round(3),"rms diff after mean",(x-y-(x-y).mean()).std().round(3),"spearman",round(spearmanr(x,y)[0],3))
print("f32 s/batch",round(t/4,1))
