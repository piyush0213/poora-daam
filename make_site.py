"""Builds site/ : a page that replays the recorded Playground runs, case by case."""
import base64,csv,io,json,glob,os
from PIL import Image
exp={r["case"]:r for f in ("expected.csv","expected_fresh.csv") for r in csv.DictReader(open(f,encoding="utf-8"))}
res={r["case"]:r for r in csv.DictReader(open("results/results.csv",encoding="utf-8"))}
raw={x["file"][:3]:x for x in json.load(open("results/final-run-raw.json",encoding="utf-8")) if x["status"]!="failed"}
D=[]
for c,e in exp.items():
    if c not in raw: continue
    imgs=[]
    for f in sorted(glob.glob(f"documents*/{c}/*.jpg")):
        m=Image.open(f); m.thumbnail((620,620)); b=io.BytesIO(); m.save(b,"WEBP",quality=42); imgs.append("data:image/webp;base64,"+base64.b64encode(b.getvalue()).decode())
    x=raw[c]
    D.append(dict(id=c,wrong=e["what_is_wrong"],exp=e["expected_outcome"],got=res[c]["actual"],short=x["facts"]["c1"].get("short"),imgs=imgs,read=[x["facts"].get(k,{}) for k in ("e1","e2","e3")],rules=[(r["status"],r["detail"]) for r in x["decision"]["rules"] if not r["detail"].startswith("ANSWER")]))
n=(len(D)+2)//3
for i in range(3): open(f"site/d{i}.js","w",encoding="utf-8").write("(window.D=window.D||[]).push(..."+json.dumps(D[i*n:(i+1)*n],ensure_ascii=False)+");")
print([os.path.getsize(f"site/d{i}.js") for i in range(3)])
