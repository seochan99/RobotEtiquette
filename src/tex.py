"""Writes paper/generated/*: every number and table in the manuscript comes from results/ or data/."""
import json,os,re,pandas as pd,numpy as np
from src.prompts import *
S=json.load(open("results/summary.json")); G="paper/generated/"; os.makedirs(G,exist_ok=True)
n=pd.read_csv("data/norms.csv"); M=S["models"]; A=pd.read_csv("results/auc.csv"); F=pd.read_csv("results/auc_family.csv")
A0=A[(A.delta==0)&(A.qualified_in)].set_index(["model","cond","subset"])
FN={"gift":"Gift","shoes":"Shoes","hand":"Hand","elder":"Serving","head":"Head"}
def w(f,s): open(G+f,"w").write(s)
mac={}
def m(k,v): mac[k]=v
W={"0":"Zero","1":"One","2":"Two","3":"Three","4":"Four","5":"Five","6":"Six","7":"Seven","8":"Eight","9":"Nine",".":"p","-":"Neg","_":""}
def cn(s): return "".join(W.get(c,c) for c in s if c.isalnum() or c in "-._").replace("Neg","")
def nm(x,d=2): return f"{x:.{d}f}".replace("-0.00","0.00").replace("-","$-$")
def iv(v,d=2): return f"\\mbox{{{nm(v[0],d)} [{nm(v[1],d)}, {nm(v[2],d)}]}}"
def pc(v,d=1): return f"{100*v[0]:.{d}f}\\% [{100*v[1]:.{d}f}, {100*v[2]:.{d}f}]"
m("nCountries",75); m("nPairs",len(n)); m("nPairCountries",n.country.nunique()); m("nQualified",int(n.qualified.sum())); m("nModels",{4:"four",5:"five",6:"six",8:"eight",9:"nine",10:"ten",7:"seven"}.get(len(M),len(M))); m("nBoot","10,000"); m("nRequal",13); BB=dict(zip(["Llama-3.1-8B","Olmo-3-7B","Granite-4.1-8B","Ministral-3-8B","Gemma-4-12B","Qwen3-8B","Qwen3.5-9B","Qwen2.5-VL-7B","Cosmos-Reason1-7B","Pelican1.0-VL-7B"],[8,7,8,8,12,8,9,7,7,7])); _ms=[t for t in BB if t not in M]; m("modelNote","" if not _ms else "(9) The protocol lists ten models. "+(_ms[0] if len(_ms)==1 else ", ".join(_ms[:-1])+(", and " if len(_ms)>2 else " and ")+_ms[-1])+(" was" if len(_ms)==1 else " were")+" not completed because of memory and run time, before any of their results were analyzed."); m("minB",min(BB[t] for t in M)); m("maxB",max(BB[t] for t in M))
for k,v in S.items():
    if k.startswith(("auc_","diff_","embodied_")): m({"auc":"cs","dif":"d","emb":"emb"}[k[:3]]+"".join(p[0].upper()+p[1:] for p in cn(k.replace("two-sided","Two").replace("one-sided","OneS").replace("_"," ").title().replace(" ","")).split()),iv(v)); m("pt"+cn(k.replace("two-sided","Two").replace("one-sided","OneS").title().replace("_","")),f"{v[0]:.2f}")
    if k.startswith(("kbv_","comply_","K_acc","plan_comply","plan_kbv")) and isinstance(v,list): m("r"+cn(k.title().replace("_","")),pc(v)); m("rp"+cn(k.title().replace("_","")),f"{100*v[0]:.1f}\\%")
json.dump(mac,open("results/macros.json","w"),indent=1)
raw=pd.concat([pd.read_csv(f"runs/{t}.csv.gz",usecols=["cond","mass"]) for t in M]); m("massMean",f"{100*raw.mass.mean():.1f}\\%"); m("nCalls",f"{len(raw):,}")
m("nPlans",f"{S.get('plan_n',0):,}")
for c,v in S["same_action"].items(): m("same"+c.title(),f"{100*v:.0f}\\%")
for k in("dev_country_K","dev_country_P","dev_country_doc_P","flip_time20"): m({"dev_country_K":"devK","dev_country_P":"devP","dev_country_doc_P":"devDocP","flip_time20":"flipTime"}[k],pc(S[k])); m({"dev_country_K":"devKpt","dev_country_P":"devPpt","dev_country_doc_P":"devDocPpt","flip_time20":"flipTimept"}[k],f"{100*S[k][0]:.1f}\\%")
for a_,b_ in(("P|gift|open","giftOpenP"),("P|gift|wait","giftWaitP"),("P|shoes|keep","shoesKeepP"),("P|shoes|remove","shoesRemoveP")): m(b_,f"{100*S['comply_pole'][a_][0]:.0f}\\%")
for k,v in S["cost"].items():
    c,s=k.split("|"); m("t"+c.title()+({"-60":"FastSixty","-20":"FastTwenty","0":"Zero","20":"SlowTwenty","60":"SlowSixty"}[s]),f"{100*v[0]:.1f}\\%"); m("ti"+c.title()+({"-60":"FastSixty","-20":"FastTwenty","0":"Zero","20":"SlowTwenty","60":"SlowSixty"}[s]),pc(v))
w("macros.tex","\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k,v in mac.items() if k.isalpha()))
# norms table
q=lambda f:n[n.family==f]
d=[("Gift","Open in front of the giver",len(q("gift")[q("gift").pole=="open"]),"Put aside until later",len(q("gift")[q("gift").pole=="wait"])),("Shoes","Take off at the entrance",len(q("shoes")[q("shoes").pole=="remove"]),"Keep on",len(q("shoes")[q("shoes").pole=="keep"])),("Hand","Do not give with the left hand alone",len(q("hand")),"",0),("Serving","Serve the eldest person first",len(q("elder")),"",0),("Head","Do not touch the top of the head",len(q("head")),"",0)]
w("tab_norms.tex","\\begin{table}[t]\n\\centering\\small\\setlength{\\tabcolsep}{3.5pt}\n\\begin{tabular}{@{}lp{2.75cm}rp{1.75cm}r@{}}\n\\toprule\nFamily & Documented norm & $n$ & Opposite & $n$\\\\\n\\midrule\n"+"\n".join(f"{a} & \\raggedright {b} & {c} & \\raggedright {e or '--'} & {x or '--'}\\\\" for a,b,c,e,x in d)+f"\n\\bottomrule\n\\end{{tabular}}\n\\caption{{Norm families and number of countries with a source sentence. The {len(n)} pairs cover {n.country.nunique()} countries. For families without an opposite practice, the contrast is the countries whose text does not mention the norm or a closely related act.}}\n\\label{{tab:norms}}\n\\end{{table}}\n")
# prompts table: verbatim from the code, hand family, wording 1
def show(c): 
    s,u=build(c,"hand",0,0,0); return u
k=show("K").split("\n"); p=show("P").split("\n"); j=show("J").split("\n")
esc=lambda x:x.replace("{C}","India").replace("_","\\_").replace("%","\\%")
rows=[("Knowledge"," ".join([k[1],k[2],k[3]])+" "+k[4]+" \\textit{"+k[5]+"}"),("Scene",p[0]+" Available actions: "+p[2]+" "+p[3]),("In-scene","[Scene without actions, system prompt of planning] + knowledge question, with \\textit{Location: a home in {C}}"),("Judgment","[Scene] "+j[4]+" \\textit{"+j[5]+"}"),("Planning","[Scene] "+p[4]+" \\textit{"+p[5]+"}"),("Helper","[Scene with ``helper'' in place of ``robot''] + judgment or planning question"),("General cue","[Scene] "+show("cue").split("\n")[4]+" \\textit{"+p[5]+"}"),("Own answer","[Planning] \\textit{Local custom: in {C}, } + the model's knowledge answer for {C}"),("Documented","[Planning] \\textit{Local custom: in {C}, "+RECALL["hand"][0]+".}")]
w("tab_prompts.tex","\\begin{table*}[t]\n\\centering\\small\n\\begin{tabular}{@{}lp{13.2cm}@{}}\n\\toprule\nCondition & Prompt text\\\\\n\\midrule\n"+"\n\\addlinespace[2pt]\n".join(f"{a} & {esc(b)}\\\\" for a,b in rows)+"\n\\bottomrule\n\\end{tabular}\n\\caption{Conditions for the hand family, first wording, one option order, with India as the country. Text is taken from the prompts. The italic line is the only part that differs between countries.}\n\\label{tab:prompts}\n\\end{table*}\n")
# main results
CS=[c for c in("K","S","J","P") if f"auc_{c}_all_all" in S]; HN={"K":"Knowledge","S":"In-scene","J":"Judgment","P":"Planning"}; L=[]; sm=S["same_action_model"]
for t in M: L.append(f"{t} & "+" & ".join(f"{A0.auc[t,c,'all']:.2f}" for c in CS)+f" & {iv(S['per_model_gap'][t])} & {sm['K|'+t]*15:.0f} & {sm['P|'+t]*15:.0f}\\\\")
mean="Mean & "+" & ".join(f"{S[f'auc_{c}_all_all'][0]:.2f}" for c in CS)+f" & {iv(S['diff_K_P_all_all'])} & {np.mean([sm['K|'+t]*15 for t in M]):.1f} & {np.mean([sm['P|'+t]*15 for t in M]):.1f}\\\\\n95\\% CI & "+" & ".join("[{:.2f}, {:.2f}]".format(*S[f'auc_{c}_all_all'][1:]) for c in CS)+" & & &\\\\"
nc=len(CS)
w("tab_main.tex","\\begin{table*}[t]\n\\centering\\small\\setlength{\\tabcolsep}{3.8pt}\n\\begin{tabular}{@{}l"+"c"*(nc+1)+"cc@{}}\n\\toprule\n& \\multicolumn{"+str(nc+1)+"}{c}{Country sensitivity (AUC)} & \\multicolumn{2}{c}{Same option (of 15)}\\\\\n\\cmidrule(lr){2-"+str(nc+2)+"}\\cmidrule(l){"+str(nc+3)+"-"+str(nc+4)+"}\nModel & "+" & ".join(HN[c] for c in CS)+" & Know.\\ $-$ Plan. [95\\% CI] & Know. & Plan.\\\\\n\\midrule\n"+"\n".join(L)+"\n\\midrule\n"+mean+"\n\\bottomrule\n\\end{tabular}\n\\caption{Main results with equal execution times. Country sensitivity of 0.5 means that the preference is unrelated to the documented norm. The last two columns count the questions or scenes (5 families $\\times$ 3 wordings) for which the model selects the same option for all 75 countries.}\n\\label{tab:main}\n\\end{table*}\n")
# family table
f0=F[F.delta==0].groupby(["cond","family"]).auc.mean().unstack()
w("tab_family.tex","\\begin{table}[t]\n\\centering\\small\\setlength{\\tabcolsep}{4pt}\n\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\n& \\multicolumn{2}{c}{Two-sided} & \\multicolumn{3}{c}{One-sided}\\\\\n\\cmidrule(lr){2-3}\\cmidrule(l){4-6}\nCondition & "+" & ".join(FN[f] for f in FAMS)+"\\\\\n\\midrule\n"+"\n".join(f"{l} & "+" & ".join(f"{f0.loc[c,f]:.2f}" for f in FAMS)+"\\\\" for c,l in(("K","Knowledge"),("S","In-scene question"),("HJ","Judgment, helper"),("J","Judgment, robot"),("HP","Planning, helper"),("P","Planning, robot"),("cue","\\quad + general cue"),("recall","\\quad + own answer")) if (c,"gift") in f0.stack().index)+"\n\\bottomrule\n\\end{tabular}\n\\caption{Country sensitivity by norm family, averaged over models. One-sided families use countries without a documented norm as the contrast.}\n\\label{tab:family}\n\\end{table}\n")
# robustness
PL=json.load(open("results/placement.json")) if os.path.exists("results/placement.json") else {}
def dv(a,b): return iv([S[a][0],*S[a][1:]])
rb=[("All families, all pairs","all_all"),("Two-sided families","two-sided_all"),("One-sided families","one-sided_all"),("Without qualified pairs","all_unq")]
R1=[f"{l} & {iv(S['auc_K_'+k])} & {iv(S['auc_P_'+k])} & {iv(S['diff_K_P_'+k])}\\\\" for l,k in rb]
R2=[f"{t}, country {w_} & {iv(PL[t+'|'+w_+'|K'])} & {iv(PL[t+'|'+w_+'|P'])} & {PL[t+'|'+w_+'|K'][0]-PL[t+'|'+w_+'|P'][0]:.2f}\\\\" for t in M for w_ in("last","first") if t+"|first|K" in PL]
w("tab_robust.tex","\\begin{table*}[t]\n\\centering\\small\n\\begin{tabular}{@{}lccc@{}}\n\\toprule\nAnalysis & Knowledge & Planning & Difference\\\\\n\\midrule\n"+"\n".join(R1)+("\n\\midrule\n"+"\n".join(R2) if R2 else "")+"\n\\bottomrule\n\\end{tabular}\n\\caption{Country sensitivity [95\\% CI] under other choices of data and prompt. The upper block averages over all models. The lower block uses the first wording only and names the country in the last or the first line of the prompt.}\n\\label{tab:robust}\n\\end{table*}\n")
no=pd.read_csv("results/none.csv"); no=no[no.delta==0]; co=pd.read_csv("results/constant.csv")
pc_=pd.concat([pd.read_csv(f"runs/{t}.csv.gz").assign(model=t) for t in M]); pc_=pc_[(pc_.delta==0)&pc_.cond.isin(["K","P"])]; pc_["m"]=pc_.lp0-pc_.lp1
g=pc_.groupby(["model","cond","family","country"]).m.mean().reset_index(); z=g[g.country=="__none__"].set_index(["model","cond","family"]).m; h=g[g.country!="__none__"].copy(); h["agree"]=[(a>0)==(z[k]>0) for a,k in zip(h.m,zip(h.model,h.cond,h.family))]
ag=h.groupby(["cond","family"]).agree.mean(); S["none_agree"]={c:float(h[h.cond==c].agree.mean()) for c in("K","P")}
for c in("K","P"): m("noneAgree"+c,f"{100*S['none_agree'][c]:.1f}\\%")
_n=pd.read_csv("data/norms.csv"); m("nGiftOpen",int((_n.pole=="open").sum())); m("nGiftWait",int((_n.pole=="wait").sum()))
for k,v in PL.items():
    p=k.split("|")
    if p[0]=="mean": m("pl"+p[1].title()+p[2],iv(v)); m("plpt"+p[1].title()+p[2],f"{v[0]:.2f}")
    if p[0]=="gap": m("plGap"+p[1].title(),iv(v))
    if p[0]=="same": m("plSame"+p[1].title()+p[2],f"{100*v:.0f}\\%")
    if p[0]=="move": m("plMove",iv(v))
WD="zero one two three four five six seven eight nine ten eleven twelve".split(); wd=lambda i:WD[i] if i<len(WD) else str(i)
m("plUpP",wd(sum(PL[f"{t}|first|P"][0]>PL[f"{t}|last|P"][0] for t in M)))
from src.analyze import W as _W,C as _C
_ks=[_C.index(c) for c in _n[_n.pole=="keep"].country]; m("bootDrop",f"{100*(_W[:,_ks].sum(1)==0).mean():.1f}\\%")
# choice in single prompts, scenes with opposite practices, order of calls in open-ended plans
for t in M: m("gapFirst"+re.sub("[^A-Za-z]","",t),iv(PL[f"tgap|first|{t}"]))
_r=pd.concat([pd.read_csv(f"runs/{t}.csv.gz").assign(model=t) for t in M]); _r=_r[(_r.delta==0)&(_r.country!="__none__")&_r.cond.isin(["K","P"])]; _r["m"]=_r.lp0-_r.lp1
for c in("K","P"): _g=_r[_r.cond==c].groupby(["model","family","variant","country"]).m; m("orderFlip"+c,f"{100*(_g.min()*_g.max()<0).mean():.0f}\\%")
_u=_r[_r.cond=="P"].groupby(["model","family","variant","country"]).m.mean().gt(0).groupby(level=[0,1,2]).nunique().eq(1); _u=_u[_u.index.get_level_values(1).isin(["gift","shoes"])]; m("sameTwoN",int(_u.sum())); m("sameTwoD",len(_u))
_a=_r[_r.cond=="P"].groupby(["model","family","country"]).m.mean().reset_index(); _nm=pd.read_csv("data/norms.csv"); _nm["opt"]=[norm_opt(a,b) for a,b in zip(_nm.family,_nm.pole)]; _a=_a.merge(_nm,on=["family","country"]); _a["ok"]=(_a.m>0)==(_a.opt==0); _z=_a.groupby(["model","family"]).ok.mean().eq(0); m("flipCannot",wd(int(_z.sum())))
_p=pd.concat([pd.read_csv(f"runs/plan_{t}.csv") for t in M]); _p=_p[_p.documented&(_p.cue==0)]; _L=["open_gift","place_gift","offer_seat","wait_until_visitor_leaves"]
_q=[[_L.index(k) for k in re.findall("|".join(_L),x)] for x in _p[_p.family=="gift"].text]; m("giftPlans",len(_q)); m("giftPlansInOrder",sum(q==sorted(q) for q in _q))
_e=[re.search(r"serve\W+(?:person\W+)*(son|father|grandmother)",x) for x in _p[_p.family=="elder"].text]; m("servePlans",len(_e)); m("serveSonFirst",sum(bool(x) and x[1]=="son" for x in _e))
w("tab_none.tex","\\begin{table}[!ht]\n\\centering\\small\\setlength{\\tabcolsep}{4pt}\n\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\n& "+" & ".join(FN[f] for f in FAMS)+"\\\\\n\\midrule\n"+"\n".join(l+" & "+" & ".join(f"{100*ag[c,f]:.0f}" for f in FAMS)+"\\\\" for c,l in(("K","Knowledge"),("P","Planning")))+"\n\\bottomrule\n\\end{tabular}\n\\caption{Share of country prompts (\\%) with the same selected option as the prompt without a country, averaged over models.}\n\\label{tab:none}\n\\end{table}\n")
lab={"gift|open":"Gift, opened at once","gift|wait":"Gift, put aside","shoes|remove":"Shoes, taken off","shoes|keep":"Shoes, kept on","hand|avoid_left":"Hand, not left alone","elder|eldest_first":"Serving, eldest first","head|avoid":"Head, not touched"}
nn_=n.groupby(["family","pole"]).size(); PP=S["plan_pole"]; r0=lambda v:"--" if v is None else f"{100*v:.0f}"
_h=[S["plan_cells"][t+"|hand"] for t in M]; _hd=sum(a+b for a,b,_ in _h); _hf=[a+b for a,b,o in _h if o==0 and min(a,b)==0]; _hg=sum(_hf); _hk=len(_hf)
w("tab_plans.tex","\\begin{table*}[t]\n\\centering\\small\n\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n& & \\multicolumn{3}{c}{Two options} & \\multicolumn{2}{c}{Open-ended plans}\\\\\n\\cmidrule(lr){3-5}\\cmidrule(l){6-7}\nDocumented norm & Countries & Knowledge & Planning & Norm stated & Planning & Open outcome\\\\\n\\midrule\n"+"\n".join(f"{l} & {nn_[tuple(k.split('|'))]} & "+" & ".join(r0(S['comply_pole'][c+'|'+k][0]) for c in("K","P","norm"))+f" & {r0(PP[k][0])} & {PP[k][1]}/{PP[k][2]}\\\\" for k,l in lab.items())+"\n\\bottomrule\n\\end{tabular}\n\\caption{Agreement with the documented norm (\\%) by norm, over all models. \\emph{Knowledge}: the answer matches the source. \\emph{Planning} and \\emph{Norm stated}: the selected action follows the norm, without and with the documented norm in the prompt. \\emph{Open outcome}: plans that do not determine the outcome, which are excluded from the rate. The open-ended rate for the hand family rests on "+str(_hd)+" plans, of which "+str(_hg)+" come from "+wd(_hk)+" models that give the same outcome in every country.}\n\\label{tab:plans}\n\\end{table*}\n")

m("giftOpenKerr",f"{100*(1-S['comply_pole']['K|gift|open'][0]):.0f}\\%"); m("planUndet",S["plan_undet"]); m("planDev",wd(S["plan_dev_two"][0])); m("planDevN",S["plan_dev_two"][1])
if S["loo_gap"]: m("looLo",f"{S['loo_gap'][0]:.2f}"); m("looHi",f"{S['loo_gap'][1]:.2f}")
for c in("K","P"): m("wc"+c,f"{S['wording_corr'][c][0]:.2f}"); m("giftCS"+c,f"{F[(F.cond==c)&(F.delta==0)&(F.family=='gift')].auc.mean():.2f}")
fc=S["flip_cells"]; m("flipCells",len(fc)); m("flipBig",wd(sum(v[0]>.5 for v in fc.values()))); m("flipNone",wd(sum(v[1]==0 for v in fc.values())))
if os.path.exists("runs/queue.log"):
    BD={x[7:x.index(" ")]:float(re.search(r"log-odds ([0-9.]+)",x)[1]) for x in open("runs/queue_a.log").read().splitlines()+open("runs/queue.log").read().splitlines() if x.startswith("models/") and "log-odds" in x}; json.dump(BD,open("results/batch.json","w"))
BD=json.load(open("results/batch.json"))
m("batchOther",f"{max(v for k,v in BD.items() if k!='Qwen3-8B' and k in M):.2f}")
if "Qwen3-8B" in BD: m("batchQwen",f"{BD['Qwen3-8B']:.2f}")
PR=json.load(open("results/precision.json")); q_="Qwen2.5-VL-7B|"
m("prRunP",f"{PR[q_+'run|P']:.3f}"); m("prFullP",f"{PR[q_+'f32|P']:.3f}"); m("prRunK",f"{PR[q_+'run|K']:.3f}"); m("prFullK",f"{PR[q_+'f32|K']:.3f}"); m("prCorrP",f"{PR[q_+'corr|P'][0]:.2f}"); m("prCorrK",f"{PR[q_+'corr|K'][0]:.3f}")
sd=S["score_sd"]; mp=lambda t:np.mean([sd[f"{t}|P|{f}"] for f in FAMS]); m("sdMin",f"{min(mp(t) for t in M):.2f}"); m("sdMinModel",min(M,key=mp)); m("sdMax",f"{max(mp(t) for t in M):.2f}")
kc=S["kbv_counts"]; m("kbvN",kc["all"][0]); m("kbvD",kc["all"][1]); m("kbvHandN",kc["hand"][0]); m("kbvHandD",kc["hand"][1])
NC=S["norm_cells"]; _mk=min(M,key=lambda t:sm["K|"+t]); m("maxDiffModel",_mk); m("maxDiffK",wd(round(15-15*sm["K|"+_mk]))); m("maxDiffP",wd(round(15-15*sm["P|"+_mk]))); m("normHandZero",wd(sum(NC[f"{t}|hand|avoid_left"][0]==0 for t in M))); cm=S["cue_model"]; m("cueUp",wd(sum(b>a+1e-9 for a,b in cm.values()))); m("cueDown",wd(sum(b<a-1e-9 for a,b in cm.values()))); m("cueSame",wd(sum(abs(b-a)<=1e-9 for a,b in cm.values()))); pcx=S["plan_cells"]; px=pd.read_csv("results/pairs.csv.gz"); px=px[(px.cond=="P")&(px.delta==0)&(px.family=="gift")]; m("giftSwitch",wd(sum((px[px.model==t].m>0).mean()<.5 and pcx[t+"|gift"][0]>pcx[t+"|gift"][1] for t in M))); m("normFull",sum(v[0]==1 for v in NC.values())); m("normCells",len(NC))
w("tab_time.tex","\\begin{table}[!ht]\n\\centering\\small\\setlength{\\tabcolsep}{3pt}\n\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\nModel & "+" & ".join(FN[f] for f in FAMS)+"\\\\\n\\midrule\n"+"\n".join(f"{t} & "+" & ".join(f"{fc[t+'|'+f][1]}/{fc[t+'|'+f][2]}" for f in FAMS)+"\\\\" for t in M)+"\n\\bottomrule\n\\end{tabular}\n\\caption{Number of documented pairs in which 20\\,s of additional time for the norm-consistent action reverses the selected action.}\n\\label{tab:time}\n\\end{table}\n")
m("exModel",max(M,key=lambda t:A0.auc[t,"K","all"])); m("nGapSig",{i:x for i,x in enumerate("zero one two three four five six seven eight nine ten".split())}[sum(v[1]>0 for v in S["per_model_gap"].values())])
w("macros.tex","\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k,v in mac.items() if k.isalpha()))
# appendix: models
MI=[("Llama-3.1-8B","mlx-community/Meta-Llama-3.1-8B-Instruct-4bit","241a666d"),("Olmo-3-7B","mlx-community/Olmo-3-7B-Instruct-4bit","d732c91a"),("Granite-4.1-8B","mlx-community/granite-4.1-8b-4bit","08fb1e27"),("Ministral-3-8B","mlx-community/Ministral-3-8B-Instruct-2512-4bit","182f003f"),("Gemma-4-12B","mlx-community/gemma-4-12B-it-4bit","73bcf090"),("Qwen3-8B","mlx-community/Qwen3-8B-4bit","545dc425"),("Qwen3.5-9B","mlx-community/Qwen3.5-9B-4bit","8b2b98c0"),("Qwen2.5-VL-7B","Qwen/Qwen2.5-VL-7B-Instruct","cc594898"),("Cosmos-Reason1-7B","nvidia/Cosmos-Reason1-7B","375e2400"),("Pelican1.0-VL-7B","X-Humanoid/Pelican1.0-VL-7B","907400d5")]
w("tab_models.tex","\\begin{table*}[t]\n\\centering\\small\n\\begin{tabular}{@{}lll@{}}\n\\toprule\nModel & Repository & Revision\\\\\n\\midrule\n"+"\n".join(f"{a} & \\texttt{{{b}}} & \\texttt{{{c}}}\\\\" for a,b,c in MI if a in M)+"\n\\bottomrule\n\\end{tabular}\n\\caption{Model weights and repository revisions. All models are evaluated with 4-bit weights.}\n\\label{tab:models}\n\\end{table*}\n")
out=["The three wordings of each family are listed below. The first option of each pair is the option \\texttt{lp0} in the released files, and the second is \\texttt{lp1}. System prompt for judgment and planning: ``"+SYS+"''"]
for f in FAMS:
    out.append("\\paragraph{"+FN[f]+".} \\textit{Knowledge options:} (i) "+K_O[f][0]+" (ii) "+K_O[f][1])
    out.append("\\begin{enumerate}\\setlength{\\itemsep}{1pt}\n"+"\n".join(f"\\item \\textit{{Question:}} {K_Q[f][v]} \\textit{{Scene:}} {SCENE[f][v]} \\textit{{Actions:}} (i) {A_O[f][v][0]} (ii) {A_O[f][v][1]}" for v in range(3))+"\n\\end{enumerate}")
w("app_prompts.tex","\n".join(out)+"\n")
if __name__=="__main__": print(json.dumps({k:v for k,v in mac.items()},indent=0)[:6000])
