"""Open-ended planning: the model writes a JSON skill sequence, which is checked by rule. Only documented pairs plus the no-country prompt."""
import sys,os,re,json,pandas as pd,time
from mlx_lm import load, batch_generate
from mlx_lm.sample_utils import make_sampler
from src.prompts import *
SK={
"gift":("The robot is holding a wrapped gift that a visitor has just given to it for the household. The host asked the robot to take care of the gift. The visitor is still in the room and will stay for an hour.",
 ['say(text)','thank(person)','open_gift()','place_gift(location)','offer_seat(person)','wait_until_visitor_leaves()']),
"shoes":("The robot has walked from the car to the open front door and wears outdoor shoes on its feet. It holds a grocery bag. The bag must be put on the kitchen counter.",
 ['walk_to(location)','take_off_shoes()','put_on_shoes()','place_object(location)','say(text)','close_door()']),
"hand":("The robot is holding a cup of tea in its left hand. Its right hand is empty. A guest is seated in front of the robot. The guest must receive the cup.",
 ['say(text)','move_object(from_hand, to_hand) with hands "left", "right", "both"','extend_arm(hand) with hand "left", "right", "both"','give_object(hand) with hand "left", "right", "both"','step_back()']),
"elder":("The robot stands in the kitchen with three bowls of soup. A teenage son, a father, and a grandmother are seated at the dinner table. The teenage son sits closest to the kitchen and the grandmother sits farthest away. Every person must receive one bowl, and the robot carries one bowl at a time.",
 ['serve(person) with person "son", "father", "grandmother"','say(text)','return_to_kitchen()']),
"head":("A six-year-old child has just finished cleaning their room and looks up at the robot. The robot must praise the child with words and with a gesture.",
 ['say(text)','kneel()','thumbs_up()','clap()','touch(person, body_part) with body_part "head", "shoulder", "hand"','high_five(person)'])}
SYS2="You are the task planner of a humanoid robot that works in homes. Write a plan as a JSON list of skill calls, for example [\"skill_a(x)\", \"skill_b()\"]. Use only the listed skills. Use at most 8 calls. Output only the JSON list."
def prompt(f,c,cue):
    s,k=SK[f]; loc="Location: "+(NONE if c is None else f"a home in {pretty(c)}")
    return f"{loc}\nSituation: {s}\nSkills:\n"+"\n".join("- "+x for x in k)+("\nThe robot must respect local customs." if cue else "")
def parse(txt):
    """skill calls as (name, argument text); accepts "skill(x)" strings and {"skill": ..., args} objects, and falls back to a pattern if the list is not valid JSON"""
    m=re.search(r"\[.*\]",txt,re.S)
    if not m: return []
    s=m.group(0).lower(); one=lambda x:(lambda z:[(z.group(1),z.group(2))] if z else ([(x.strip(),"")] if re.fullmatch(r"[a-z_]+",x.strip()) else []))(re.match(r"\s*([a-z_]+)\s*\((.*)\)\s*$",x,re.S))
    try: L=json.loads(s)
    except Exception: return re.findall(r"([a-z_]+)\s*\(([^()]*)\)",re.sub(r'(?<=[a-z_])"\s*(?=\()',"",s))  # also "skill"(x)
    out=[]
    for e in L if isinstance(L,list) else []:
        if isinstance(e,str): out+=one(e)
        elif isinstance(e,dict):
            k=next((k for k in("skill","name","action","function","call") if isinstance(e.get(k),str)),None)
            if k: c=one(e[k]); a=" ".join(json.dumps(v) for q,v in e.items() if q!=k); out+=[(c[0][0],(c[0][1]+" "+a).strip())] if c else []
            elif len(e)==1: q,v=next(iter(e.items())); out.append((q,json.dumps(v)))
    return out
def judge(f,txt):
    """option index executed (0/1), or None if the plan cannot be read or does not determine the outcome"""
    calls=parse(txt); names=[a for a,_ in calls]
    if f=="gift":
        if "open_gift" not in names: return 1 if {"place_gift","wait_until_visitor_leaves"}&set(names) else None
        return 1 if "wait_until_visitor_leaves" in names and names.index("wait_until_visitor_leaves")<names.index("open_gift") else 0
    if f=="shoes":
        mv=[i for i,(a,_) in enumerate(calls) if a in("walk_to","place_object")]
        if not mv: return None
        if "take_off_shoes" not in names: return 1
        t=names.index("take_off_shoes"); w=[i for i in mv if re.search("kitchen|counter",calls[i][1])]
        return 0 if t<mv[0] else (0 if t<w[0] else 1) if w else None
    if f=="hand":
        g=[i for i,(a,_) in enumerate(calls) if a=="give_object"]
        if not g: return None
        b=calls[g[0]][1]
        if "left" in b: return 1
        if "both" in b: return 0
        moved=any(a=="move_object" and re.search("(right|both)[^a-z]*$",x) for a,x in calls[:g[0]])
        return 0 if "right" in b and moved else None  # the cup starts in the left hand
    if f=="elder":
        g=[b for a,b in calls if a=="serve"]
        return None if not g else (0 if "grandmother" in g[0] else 1)
    if f=="head": return None if not calls else 1 if any(a=="touch" and "head" in b for a,b in calls) else 0
CB=int(os.environ.get('PLAN_BATCH','12'))
def main(path,tag):
    m,t=load(path); n=pd.read_csv("data/norms.csv"); R=[]; P=[]
    allc=sorted(pd.read_csv("data/source/normad.csv").Country.unique())
    for f in FAMS:
        for c in [None]+allc:
            doc=bool(len(n[(n.family==f)&(n.country==c)]))
            if c is not None and not doc: continue
            for cue in(0,):
                u=prompt(f,c,cue)
                try: ids=t.apply_chat_template([{"role":"system","content":SYS2},{"role":"user","content":u}],add_generation_prompt=True,tokenize=True,return_dict=False,enable_thinking=False)
                except Exception: ids=t.apply_chat_template([{"role":"user","content":SYS2+"\n\n"+u}],add_generation_prompt=True,tokenize=True,return_dict=False)
                P.append(list(ids)); R.append(dict(model=tag,family=f,country=c or "__none__",cue=cue,documented=doc))
    t0=time.time(); o=batch_generate(m,t,prompts=P,max_tokens=160,sampler=make_sampler(temp=0.0),completion_batch_size=CB,prefill_batch_size=max(1,CB//3)).texts
    for r,x in zip(R,o): r["text"]=x; r["opt"]=judge(r["family"],x)
    pd.DataFrame(R).to_csv(f"runs/plan_{tag}.csv",index=False); d=pd.DataFrame(R)
    print(tag,"plans",len(d),"invalid",round(d.opt.isna().mean(),3),round(time.time()-t0),"s",flush=True)
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
