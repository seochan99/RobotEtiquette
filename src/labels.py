"""Build data/norms.csv: one row per documented (country, norm family) pair, with the verbatim source sentence."""
import pandas as pd, re
p=pd.read_csv("data/source/normad.csv"); S={}
for c,b in p[['Country','Background']].drop_duplicates().values:
    for l in b.split("\n"):
        l=l.strip("- ").strip()
        if l and not l.startswith("#"): S.setdefault(c,{})[l]=1
# family -> pole -> countries ; '*' marks a sentence limited to some people, some settings, or an adjacent act
L={
"gift":{"open":"argentina australia* austria canada* chile croatia france germany hungary ireland italy* malta mexico netherlands new_zealand* peru portugal romania serbia south_africa* spain sweden ukraine united_kingdom* united_states_of_america* venezuela zimbabwe*",
        "wait":"bangladesh bosnia_and_herzegovina cambodia china colombia egypt ethiopia hong_kong indonesia iran iraq laos malaysia myanmar philippines saudi_arabia* singapore sri_lanka taiwan thailand* tonga türkiye"},
"shoes":{"remove":"afghanistan austria* bosnia_and_herzegovina egypt ethiopia fiji india iraq japan laos malaysia myanmar nepal* new_zealand* north_macedonia pakistan* philippines poland* romania russia* samoa* saudi_arabia* singapore somalia* south_korea south_sudan sri_lanka sudan* sweden* taiwan timor-leste* tonga türkiye* ukraine",
         "keep":"italy* united_states_of_america venezuela zimbabwe*"},
"hand":{"avoid_left":"afghanistan bangladesh cambodia china* cyprus* egypt* ethiopia* hong_kong* india indonesia* iran* iraq* japan* kenya laos lebanon malaysia myanmar nepal pakistan* palestinian_territories saudi_arabia singapore* somalia* south_korea south_sudan sri_lanka sudan syria* taiwan* thailand timor-leste* türkiye vietnam* zimbabwe"},
"head":{"avoid":"cambodia india laos malaysia* myanmar* nepal new_zealand* sri_lanka thailand vietnam"},
"elder":{"eldest_first":"cambodia* ethiopia greece mexico* myanmar pakistan* samoa* saudi_arabia* south_korea taiwan*"}}
R={"gift":r"gifts?\b.*\bopen|\bopen.*gift",
"shoes":r"(remov|tak\w+|leav\w+|left|offer).{0,60}\b(shoes|sandals)\b|shoes.{0,40}(removed|left|off)",
"hand":r"(pass|offer|giv|gift|receiv|gesture).*(right hand|both hands|two hands|left hand)|(right hand|both hands|two hands|left hand).*(pass|offer|giv|gift|receiv)",
"head":r"touch.*\bhead|head.*touch","elder":r"(eldest|elders?|older).*(first|before)|(first|before).*(eldest|elder|older)|begin eating before the eldest"}
BAD={"head":r"feet|hat \(topi\)$","shoes":r"mosques, leather|flavou?r|sporting|upside down|feet up|sharp|genkan$|slowly|rack|place of worship. Specific",
"elder":r"Greet any|seat until|Kiss|usually greet|walk behind|enters the room",
"hand":r"scoop|bow your head|utensils to eat|knife"}
# clearer sentence than the shortest match
PICK={("hand","cambodia"):"The right hand is used to pass",("hand","myanmar"):"Never give or receive anything",("hand","nepal"):"Objects should be passed",("hand","palestinian_territories"):"It is polite to use the right hand",("hand","sudan"):"Use your right hand or both hands",("hand","türkiye"):"Try to gesture",("elder","ethiopia"):"People are served in order"}
# one-sided families: countries that are not labelled and not used as contrast, because the text mentions the norm for some people or a closely related act
PARTIAL={"hand":["mauritius","israel","south_africa"],"elder":["south_africa","timor-leste"],"head":["samoa","ukraine"]}
rows=[]
for f,d in L.items():
    for pole,cs in d.items():
        for c in cs.split():
            q='*' in c; c=c.strip('*')
            hits=[l for l in S[c] if re.search(R[f],l,re.I) and not (f in BAD and re.search(BAD[f],l,re.I))]
            assert hits,(f,c)
            hits.sort(key=len)
            pref={"hand":[h for h in hits if re.search(r"object|item|anything|everything|pass|offer",h,re.I) and not re.search("^Gift|food",h)]}.get(f) or hits
            rows.append(dict(family=f,country=c,pole=pole,qualified=int(q),source_sentence=next((h for h in hits if (f,c) in PICK and h.startswith(PICK[f,c])),pref[0]),n_source_sentences=len(hits)))
d=pd.DataFrame(rows); d.to_csv("data/norms.csv",index=False)
for r in d.itertuples(): assert r.source_sentence in S[r.country]
assert all(any(r.source_sentence.startswith(v) for r in d.itertuples() if (r.family,r.country)==k) for k,v in PICK.items())
pd.DataFrame([(f,c) for f,v in PARTIAL.items() for c in v],columns=["family","country"]).to_csv("data/partial.csv",index=False)
print(d.groupby(["family","pole"]).agg(n=("country","size"),qualified=("qualified","sum"))); print(len(d),d.country.nunique())
