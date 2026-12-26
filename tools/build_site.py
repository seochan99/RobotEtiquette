"""site/template.html + paper sources -> dist/site (static files only). ARXIV=2612.xxxxx adds the arXiv link."""
import os,shutil,subprocess,html,glob,sys; sys.path.insert(0,"."); from tools.plain import plain,caption
R="RobotEtiquette"; T="The Same Action in Every Country: Measuring Cultural Etiquette in Language Model Planners for Humanoid Robots"; X=os.environ.get("ARXIV","")
O="dist/site"; shutil.rmtree(O,ignore_errors=True); shutil.copytree("site/static",O+"/static"); shutil.copy("site/favicon.svg",O); shutil.copy("dist/arxiv/main.pdf",O+"/paper.pdf"); open(O+"/.nojekyll","w").close()
for f in("countries","models","time","path"): subprocess.run(["pdftoppm","-r","300","-png","-singlefile",f"paper/figures/{f}.pdf",f"{O}/static/{f}"],check=True)
src="".join(open(f).read() for f in ("paper/sec_results.tex",)); C=lambda l:html.escape(caption("paper/sec_results.tex",l))
bib="@article{seo2026sameaction,\n  title   = {The Same Action in Every Country: Measuring Cultural Etiquette in Language Model Planners for Humanoid Robots},\n  author  = {Seo, Huichan},\n"+(f"  journal = {{arXiv preprint arXiv:{X}}},\n" if X else "  journal = {arXiv preprint},\n")+"  year    = {2026}\n}"
_m=dict(__import__("re").findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}",open("paper/generated/macros.tex").read()))
V={"nmodels":_m["nModels"],"p0":_m["tPZero"].replace("\\",""),"norm0":_m["tNormZero"].replace("\\",""),"title":html.escape(T),"desc":"Etiquette differs between countries, but language models select the same robot action in almost all of them.","repo":R,"arxiv":f'<a href="https://arxiv.org/abs/{X}">arXiv</a>' if X else "","abstract":html.escape(plain(open("paper/abstract.tex").read())),"cap_countries":C("fig:countries"),"cap_models":C("fig:path"),"cap_time":html.escape(caption("paper/appendix_results.tex","fig:time")),"bibtex":html.escape(bib)}
s=open("site/template.html").read()
for k,v in V.items(): s=s.replace("{{%s}}"%k,v)
assert "{{" not in s; open(O+"/index.html","w").write(s)
from PIL import Image,ImageDraw,ImageFont
W=Image.new("RGB",(1200,630),"white"); d=ImageDraw.Draw(W); F=lambda z,b=0:ImageFont.truetype("/System/Library/Fonts/Supplemental/"+("Georgia Bold.ttf" if b else "Georgia.ttf"),z)
d.text((60,48),"The Same Action in Every Country",font=F(50,1),fill="#1a1a1a"); d.text((60,118),"Measuring Cultural Etiquette in Language Model Planners\nfor Humanoid Robots",font=F(28),fill="#444",spacing=8)
g=Image.open(O+"/static/countries.png").convert("RGB"); g=g.resize((1080,round(g.height*1080/g.width)),Image.LANCZOS); W.paste(g,(60,222)); W.save(O+"/static/og.png"); print("site",os.path.getsize(O+"/index.html"),g.size)
