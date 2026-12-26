"""Overview figure (page 1), drawn as SVG from recorded data. Text width of the ACL template, sizes in pt."""
import json,re,numpy as np,pandas as pd
m=dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}",open("paper/generated/macros.tex").read())); v=lambda k:m[k].replace("\\%","%")
BL,GR,INK,MU,LN="#0072B2","#9a9a9a","#1a1a1a","#5f5f5f","#cfcfcf"; W,H=454,208; o=[]
def T(x,y,s,z=6.6,w=400,c=INK,a="start"): o.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{s}</text>')
def R(s): o.append(s)
def line(x1,y1,x2,y2,c=LN,w=.7,d=""): R(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"'+(f' stroke-dasharray="{d}"' if d else "")+'/>')
def arrow(x1,x2,y): line(x1,y,x2-3,y,INK,.8); R(f'<path d="M{x2-4.2} {y-2.4}L{x2} {y}L{x2-4.2} {y+2.4}Z" fill="{INK}"/>')
n=pd.read_csv("data/norms.csv"); c=n.groupby(["family","pole"]).size()
A,B,C_=0,116,304; Y1,Y2=66,146          # column origins, row separators
for x,s in((A,"Documented norms"),(B,"One norm, asked in three ways"),(C_,"Answers")): T(x,7.5,s,8,700)
T(A,18,f'{m["nPairs"]} country-norm pairs',6.2,c=MU); T(B,18,"repeated for every country",6.2,c=MU)
S=f'fill="none" stroke="{INK}" stroke-width="1" stroke-linejoin="round" stroke-linecap="round"'
I=[f'<g {S}><rect x="2" y="7.2" width="14" height="9.8"/><rect x="1" y="3.6" width="16" height="3.6"/><path d="M9 3.6V17M9 3.4C5 3.4 4.4-.4 6.6-.4 8.4-.4 9 2 9 3.4 9 2 9.6-.4 11.4-.4 13.6-.4 13 3.4 9 3.4"/></g>',
 f'<g {S}><path d="M1 5V14.6H17V12.6C17 10.4 13.4 10.2 11.4 8.6L8 5.2C6 7 3 7 1 5Z"/><path d="M1 12.4H17M9.4 6.8L8 8.2M11.2 8.4L9.8 9.8"/></g>',
 # open hand, palm to the viewer (replaces the steaming cup)
 f'<g {S}><path d="M5.2 17V11.6L2.6 8.6C1.6 7.4 3.2 6 4.3 7.1L6 8.9V3.1C6 1.7 8 1.7 8 3.1V7.6V1.9C8 .5 10 .5 10 1.9V7.6V2.7C10 1.3 12 1.3 12 2.7V8V5C12 3.6 14 3.6 14 5V11.4C14 14.2 13 15.6 12.6 17"/></g>',
 f'<g {S}><path d="M1 8H17Q17 15 11 15.6V17H7V15.6Q1 15 1 8Z"/><path d="M6 5.4Q7.2 4 6 2.4M11 5.4Q12.2 4 11 2.4"/></g>',
 f'<g {S}><circle cx="9" cy="8.6" r="5"/><path d="M1.6 17Q3 14.4 6.4 14M16.4 17Q15 14.4 11.6 14"/><path d="M3.4 1.4Q9-1.6 14.6 1.4"/></g>']
rows=[("Gift",[("opened at once",c["gift","open"],BL),("put aside",c["gift","wait"],GR)]),("Shoes",[("taken off",c["shoes","remove"],0),("kept on",c["shoes","keep"],0)]),("Hand",[("not with left hand alone",c["hand","avoid_left"],0)]),("Serving",[("eldest person first",c["elder","eldest_first"],0)]),("Head",[("child's head not touched",c["head","avoid"],0)])]
yy0=[30,67,104,136,168]
for k,(h,q) in enumerate(rows):
    y=yy0[k]; R(f'<g transform="translate({A} {y})">{I[k]}</g>'); T(A+24,y+5,h,7,700)
    for j,(s,cnt,col) in enumerate(q):
        yy=y+13.6+j*8.6; T(A+24,yy,s,6.4); T(A+104,yy,cnt,6.4,700,a="end")
        if col: R(f'<circle cx="{A+90}" cy="{yy-2.2}" r="1.9" fill="{col}"/>')
PE="#4d4d4d"
robot=lambda x,y,s:f'''<g transform="translate({x} {y}) scale({s})"><g fill="{PE}"><circle cx="0" cy="-226" r="21"/><path d="M-24-128V-170Q-24-198 0-198T24-170V-128L20-100V-4Q20 0 16 0H5Q2 0 2-4V-96H-2V-4Q-2 0-6 0H-16Q-20 0-20-4V-100Z"/><path d="M10-180L42-146L70-152" fill="none" stroke="{PE}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g>
<g transform="translate(176 0)" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"><path d="M-21-104L-24-56L-20-10H-6L-4-56L-3-104Z"/><path d="M21-104L24-56L20-10H6L4-56L3-104Z"/><path d="M-32 0Q-32-10-20-10H-5V0Z"/><path d="M32 0Q32-10 20-10H5V0Z"/><path d="M-28-192H28L22-140L18-104H-18L-22-140Z"/><path d="M-22-140H22"/><rect x="-7" y="-206" width="14" height="14"/><rect x="-23" y="-250" width="46" height="45" rx="15"/><rect x="-17" y="-238" width="34" height="15" rx="7.5" fill="{INK}" stroke="none"/>
<path d="M30-184L52-150L40-116" fill="none" stroke-width="16"/><path d="M30-184L52-150L40-116" fill="none" stroke="#fff" stroke-width="8"/><path d="M-30-184L-52-154L-74-152" fill="none" stroke-width="16"/><path d="M-30-184L-52-154L-74-152" fill="none" stroke="#fff" stroke-width="8"/><circle cx="-30" cy="-184" r="10"/><circle cx="30" cy="-184" r="10"/>
<rect x="-104" y="-190" width="34" height="28"/><rect x="-108" y="-199" width="42" height="10"/><path d="M-87-199V-162"/></g></g>'''
G=f'<tspan fill="{BL}">Germany</tspan>'
x=B; y=23
T(x,y+9,"Knowledge",7.2,700); T(x,y+19,"When a person receives a wrapped gift from a"); T(x,y+27.5,"visitor, what is usual?"); T(x,y+37,f"Country: {G}",6.6,700)
y=Y1+7; T(x,y+3,"Planning",7.2,700); R(robot(x+8,Y2-6,.225)); line(x,Y2-6,x+60,Y2-6); tx=x+68
for j,s in enumerate(("A visitor has just handed the","robot a wrapped gift [...]","Select the next action.")): T(tx,y+22+j*8.5,s)
T(tx,y+49.5,f"Location: a home in {G}",6.6,700)
y=Y2+3; T(x,y+9,"Planning with the norm stated",7.2,700); T(x,y+19,"[same scene] Select the next action."); T(x,y+29,f"Local custom: in {G}, the gift is opened",6.6,700); T(x,y+37.5,"right away, in front of the giver.",6.6,700)
for q in(Y1,Y2): line(B,q,W,q,"#e2e2e2",.6)
# recorded scores of one model, gift, first wording; means over models
ex=json.load(open("results/example.json")); mod=ex["model"]; nf=n[n.family=="gift"].set_index("country").pole
d=pd.read_csv(f"runs/{mod}.csv.gz"); d=d[(d.delta==0)&(d.family=="gift")&(d.variant==0)]; g=(d.lp0-d.lp1).groupby([d.cond,d.country]).mean(); rng=np.random.default_rng(3)
al=np.concatenate([g[k][nf.index].values for k in("K","P","norm")]); lo,hi=al.min(),al.max(); L,Rr=C_,C_+88; X=lambda q:L+3+(q-lo)/(hi-lo)*(Rr-L-6)
def strip(k,y):
    line(X(0),y-14,X(0),y+13,"#8c8c8c",.6,"2 2"); line(L,y+14,Rr,y+14,LN,.6); gy=None
    for pole,col,s in(("wait",GR,1),("open",BL,-1)):
        for i in nf.index[nf==pole]:
            cy=y+s*5+rng.uniform(-4.4,4.4); R(f'<circle cx="{X(g[k][i]):.2f}" cy="{cy:.2f}" r="1.45" fill="{col}" fill-opacity=".85"/>')
            if i=="germany": gy=cy
    R(f'<circle cx="{X(g[k]["germany"]):.2f}" cy="{gy:.2f}" r="2.5" fill="none" stroke="{INK}" stroke-width=".7"/>')
YS=(43,108,176)
for k,y in zip(("K","P","norm"),YS): strip(k,y); arrow(C_-17,C_-5,y)
T(X(0)-3,198.5,"\u2190 put aside",6,c=MU,a="end"); T(X(0)+3,198.5,"open \u2192",6,c=MU); T((L+Rr)/2,206,"preferred option, one dot per country",6,c=MU,a="middle")
bx=C_+95
T(C_,18,f"{mod}, gift",6.2,c=MU); T(bx,18,f'all {m["nModels"]} models',6.2,c=MU)
R(f'<circle cx="{C_+50}" cy="15.9" r="2.5" fill="none" stroke="{INK}" stroke-width=".7"/>'); T(C_+55,18,"Germany",6.2,c=MU)
def big(y,num,*l):
    T(bx,y,num,13,700)
    for j,s in enumerate(l): T(bx,y+8.6+j*7.2,s,6,c=MU)
big(38,v("ptAucKAllAll"),"country sensitivity","(0.5 = chance)"); big(86,v("ptAucPAllAll"),"country sensitivity"); big(120,v("sameP"),"of scenes: one action",f'for all {m["nCountries"]} countries')
big(170,v("tNormZero"),"follow the norm",f'({v("tPZero")} without it)')
open("paper/figures/overview.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">{"".join(o)}</svg>')
print(mod,{k:int((g[k][nf.index]>0).sum()) for k in("K","P","norm")},{k:round(float(g[k]["germany"]),2) for k in("K","P","norm")})
