"""Check the documents: links to files and headings, pictures, scripts named in the text, leftover placeholders.   python src/check_docs.py"""
import glob, os, re, sys
bad=0
def slug(h): return re.sub(r"[^\w\- ]","",re.sub(r"[*`]|\[([^\]]*)\]\([^)]*\)",r"\1",h).lower().strip()).replace(" ","-")
def anchors(p):
    s=open(p,encoding="utf8").read(); return {slug(h) for h in re.findall(r"^#+ (.+?)\s*$",s,re.M)}|set(re.findall(r'<a id="([^"]+)"',s))
D=["README.md","data/README.md"]+sorted(glob.glob("docs/*.md")); used=set()
for p in D:
    s=open(p,encoding="utf8").read(); base=os.path.dirname(p)
    for t in re.findall(r"\]\(([^)\s]+)\)",s):
        if t.startswith("http"): continue
        f,_,a=t.partition("#"); q=os.path.normpath(os.path.join(base,f)) if f else p; used.add(q.replace("\\","/"))
        if not os.path.exists(q): print(p,"missing file:",t); bad+=1
        elif a and q.endswith(".md") and a not in anchors(q): print(p,"missing heading:",t); bad+=1
    for t in set(re.findall(r"`(?:python )?((?:src|data|docs)/[\w/.\-]+\.\w+)",s)):
        if not os.path.exists(t) and "work/" not in t: print(p,"missing:",t); bad+=1
    for t in set(re.findall(r"`(\w+\.py)`",s)):
        if not any(os.path.exists(os.path.join(d,t)) for d in ("src","src/experiments")): print(p,"no such script:",t); bad+=1
    for t in re.findall(r"@@\w+@@",s): print(p,"placeholder",t); bad+=1
for f in glob.glob("docs/fig/*.png"):
    if f.replace("\\","/") not in used: print("picture not used:",f)
print(len(D),"documents,",bad,"problems"); sys.exit(bad>0)
