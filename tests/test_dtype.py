import sys; from src.run import *
s=Scorer(sys.argv[1]); sy,u=build("P","hand",0,1,0); q=[s.ids(sy,fill(u,c)) for c in C]
r=s.score(q); d=r[:,0]-r[:,1]; print("distinct margins",len(np.unique(d)),"of",len(d),"sd",d.std().round(3)); r2=s.score(q[::-1])[::-1]; print("rerun max diff",np.abs((r2[:,0]-r2[:,1])-d).max())
one=np.array([s.score([x,x]) [0] for x in q[:8]]); print("vs unbatched",np.abs((one[:,0]-one[:,1])-d[:8]).round(4))
