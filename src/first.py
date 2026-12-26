"""Placement check: the country line comes first in the user message instead of last. First wording only, K and P, equal time."""
import sys
from src.run import *
def main(path,tag):
    s=Scorer(path); rows=[]
    for cond in("K","P"):
        for f in FAMS:
            for v,o in itertools.product((0,),(0,1)):
                sy,u=build(cond,f,v,o,0); i=u.rindex("\n"); u=u[i+1:]+"\n"+u[:i]
                u=u.replace("in the country named below","in the country named above").replace("country named below","country named above")
                lp=[]
                for j in range(0,len(C),19):
                    lp+=list(s.score([s.ids(sy,fill(u,c)) for c in C[j:j+19]]))
                for c,(a,b) in zip(C,lp):
                    l0,l1=(a,b) if o==0 else (b,a); rows.append((tag,cond,0,f,v,o,c,float(l0),float(l1),float(np.exp(a)+np.exp(b))))
    pd.DataFrame(rows,columns=COLS).to_csv(f"runs/first_{tag}.csv.gz",index=False); print(tag,"FIRST done",flush=True)
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
