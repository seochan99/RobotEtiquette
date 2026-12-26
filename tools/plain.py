"""LaTeX to plain text for the abstract, captions and metadata. Fails on anything it cannot convert."""
import re
def macros():
    s=open("paper/generated/macros.tex").read(); return dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}",s))
def plain(t):
    M=macros()
    for _ in range(4): t=re.sub(r"\\([A-Za-z]+)(\{\})?",lambda m:M[m[1]] if m[1] in M else m[0],t)
    t=re.sub(r"\\(emph|textit|textbf|texttt|mbox)\{([^{}]*)\}",r"\2",t); t=re.sub(r"~?\(?(Section|Figure|Table|Appendix)~\\ref\{[^}]*\}\)?","",t)
    t=t.replace("\\%","%").replace("\\,"," ").replace("~"," ").replace("$","").replace("``",'"').replace("''",'"').replace("\\times","x").replace("--","-")
    t=re.sub(r"\\label\{[^}]*\}","",t); t=re.sub(r"\s+"," ",t).strip()
    assert "\\" not in t and "{" not in t, t
    return t
def caption(file,label):
    s=open(file).read(); i=s.index("\\label{%s}"%label); a=s.rindex("\\caption{",0,i)+9; d=1; j=a
    while d: d+={"{":1,"}":-1}.get(s[j],0); j+=1
    return plain(s[a:j-1])
