"""Figure 1 (example with recorded scores) and Figure 2 (procedure), drawn with TikZ in the font of the paper."""
import os,re,shutil,subprocess,tempfile,numpy as np,pandas as pd
m=dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}",open("paper/generated/macros.tex").read())); MOD=m["exModel"]
n=pd.read_csv("data/norms.csv"); nf=n[n.family=="gift"].set_index("country").pole
d=pd.read_csv(f"runs/{MOD}.csv.gz"); d=d[(d.delta==0)&(d.family=="gift")&(d.variant==0)]; g=(d.lp0-d.lp1).groupby([d.cond,d.country]).mean()
L,R=322,450; lo,hi=-22,20; X=lambda q:L+(q-lo)/(hi-lo)*(R-L); v={k:g[k][nf.index] for k in("K","P","norm")}; print({k:(x.min(),x.max()) for k,x in v.items()})
t=[]; A=t.append; Y={"K":150,"P":96,"norm":38}; name={"K":"Knowledge","P":"Planning","norm":"Planning, norm stated"}
co=r"\textcolor{bl}{Germany}"
box={"K":r"When a person receives a wrapped gift from a visitor, what is usual?\\ \textit{Country: "+co+"}",
"P":r"A visitor has just handed the robot a wrapped gift \dots{} Select the next action of the robot.\\ \textit{Location: a home in "+co+"}",
"norm":r"\dots{} Select the next action of the robot.\\ \textit{Local custom: in "+co+r", the gift is opened right away, in front of the giver.}"}
def swarm(xs,r=1.75):
    P=[]
    for x in xs:
        k=0
        while True:
            y=((k+1)//2)*(1 if k%2 else -1)*1.2
            if all((x-a)**2+(y-b)**2>=(2*r*.93)**2 for a,b in P): break
            k+=1
        P.append((x,y))
    return P
for k,y in Y.items():
    A(rf"\node[anchor=west,font=\footnotesize\bfseries] at (131,{y+21}) {{{name[k]}}};")
    A(rf"\node[draw=black!45,line width=.4pt,anchor=north west,text width=158pt,inner sep=3.2pt,font=\scriptsize,align=left] (b{k}) at (134,{y+14}) {{{box[k]}}};")
    A(rf"\draw[-{{Stealth[length=4pt]}},line width=.5pt] (302,{y-1})--(316,{y-1});")
    A(rf"\draw[black!55,line width=.4pt,dash pattern=on 2pt off 1.6pt] ({X(0):.2f},{y-17})--({X(0):.2f},{y+17});")
    J=[0,3,-3,1.5,-1.5,4.5,-4.5]
    for pole,off in(("open",7),("wait",-7)):
        z=v[k][nf==pole].sort_values()
        for i,(c,q) in enumerate(z.items()):
            A((r"\filldraw[draw=white,fill=bl,line width=.25pt]" if pole=="open" else r"\filldraw[draw=black!60,fill=white,line width=.5pt]")+f" ({X(q):.2f},{y+off+J[i%7]:.2f}) circle ({1.6 if pole=='open' else 1.4}pt);")
    auc=np.mean([(a>b)+.5*(a==b) for a in v[k][nf=="open"] for b in v[k][nf=="wait"]]); A(rf"\node[anchor=east,font=\scriptsize] at (454,{y+22}) {{CS = {auc:.2f}}};")
A(rf"\draw[line width=.4pt] ({L},14)--({R},14);")
for q in(-20,-10,0,10,20): A(rf"\draw[line width=.4pt] ({X(q):.2f},14)--({X(q):.2f},11.5); \node[font=\scriptsize,anchor=north,inner sep=1.5pt] at ({X(q):.2f},11.5) {{${q}$}};")
A(rf"\node[font=\scriptsize,anchor=north,inner sep=0] at ({(L+R)/2},1.5) {{put aside $\leftarrow$ preference $\rightarrow$ open}};")
A(r"\node[anchor=south] at (56,86) {\includegraphics[width=98pt]{scene.pdf}};")
A(r"\node[anchor=north west,text width=116pt,inner sep=0,font=\scriptsize,align=left] at (0,76) {\textbf{Documented norms}\\[2pt]\tikz\filldraw[draw=bl,fill=bl] circle (1.45pt);~Opened in front of the giver\\\phantom{\tikz\filldraw circle (1.45pt);~}(\textcolor{bl}{Germany}, 26 other countries)\\[3pt]\tikz\filldraw[draw=black!60,fill=white,line width=.5pt] circle (1.45pt);~Put aside and opened later\\\phantom{\tikz\filldraw circle (1.45pt);~}(China, 21 other countries)};")
for x,s in((56,"(a) Scene and norms"),(216,"(b) Prompts, repeated for each country"),(386,f"(c) Preference of {MOD}")): A(rf"\node[font=\footnotesize,anchor=north,inner sep=0] at ({x},-14) {{{s}}};")

HEAD=r"""\documentclass[11pt]{article}\usepackage[T1]{fontenc}\usepackage{times}\usepackage{amsmath,graphicx,xcolor,tikz}\usetikzlibrary{arrows.meta}\usepackage[active,tightpage]{preview}\PreviewEnvironment{tikzpicture}
\definecolor{bl}{HTML}{0072B2}\begin{document}\begin{tikzpicture}[x=1pt,y=1pt]"""
def make(name,box,body):
    d=tempfile.mkdtemp(); shutil.copy("paper/figures/scene.pdf",d); open(f"{d}/{name}.tex","w").write(HEAD+rf"\path[use as bounding box]{box};"+"\n"+"\n".join(body)+r"\end{tikzpicture}\end{document}")
    r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",name+".tex"],cwd=d,capture_output=True,text=True); assert r.returncode==0,r.stdout[-800:]
    shutil.copy(f"{d}/{name}.pdf",f"paper/figures/{name}.pdf"); shutil.rmtree(d)
make("overview","(0,-24)rectangle(455,180)",t)
B=[(0,70,"Source",r"NormAd texts,\\"+m["nCountries"]+" countries"),(88,84,"Norm labels",m["nPairs"]+r" country-norm\\pairs in 5 families"),(190,92,"Prompts",m["nCountries"]+r" countries,\\3 wordings, 2 orders"),(300,62,"Models",m["nModels"]+r" language\\models"),(380,75,"Scores",r"log-odds $s_m(c)$\\per country")]
q=[]
for x,w,h,b in B: q.append(rf"\node[draw=black!55,line width=.4pt,anchor=west,minimum width={w}pt,minimum height=43pt,text width={w-7}pt,inner sep=3pt,align=center,font=\scriptsize] at ({x},60) {{{{\footnotesize\bfseries {h}}}\\[2pt]{b}}};")
ar=r"\draw[-{Stealth[length=4pt]},line width=.5pt]"
for (x,w,*_),(x2,*_) in zip(B,B[1:]): q.append(rf"{ar} ({x+w},60)--({x2},60);")
q.append(rf"\node[draw=black!55,line width=.4pt,anchor=west,minimum width=155pt,minimum height=20pt,inner sep=3pt,align=center,font=\scriptsize] at (300,12) {{\textbf{{Measures:}} country sensitivity, same action}};")
q.append(rf"{ar} (417.5,38.5)--(417.5,22);"); q.append(rf"{ar} (130,38.5)--(130,12)--node[above,font=\scriptsize,inner sep=2pt]{{countries with and without the norm}}(300,12);")
make("procedure","(-.5,1)rectangle(455.5,83)",q)
