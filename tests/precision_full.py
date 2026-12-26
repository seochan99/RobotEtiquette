"""Knowledge and planning scores with 32-bit precision in every layer, all families, wordings and orders. Writes runs/f32_<tag>.csv.gz."""
import sys; from src.run import *
s=Scorer(sys.argv[1]); s.m.set_dtype(mx.float32); tag=sys.argv[2]; rows=[]; D=C[:-1]
for cond,f,v,o in itertools.product(("P","K"),FAMS,(0,1,2),(0,1)):
    sy,u=build(cond,f,v,o,0); lp=[]
    for j in range(0,75,25): lp+=list(s.score([s.ids(sy,fill(u,c)) for c in D[j:j+25]]))
    for c,(a,b) in zip(D,lp):
        l0,l1=(a,b) if o==0 else (b,a); rows.append((tag,cond,0,f,v,o,c,float(l0),float(l1),float(np.exp(a)+np.exp(b))))
pd.DataFrame(rows,columns=COLS).to_csv(f"runs/f32_{tag}.csv.gz",index=False); print(tag,"F32 done",flush=True)
