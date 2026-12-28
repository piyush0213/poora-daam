"""Scores the Playground's own batch JSON against expected.csv. Usage: python score.py"""
import csv,json
exp={r["case"]:r for f in ("expected.csv","expected_fresh.csv") for r in csv.DictReader(open(f,encoding="utf-8"))}
got={}
for x in json.load(open("results/final-run-raw.json",encoding="utf-8")):
    if x["status"]!="failed": got[x["file"][:3]]=x
rows=[]
for c,e in exp.items():
    x=got.get(c)
    if not x: rows.append([c,e["group"],e["what_is_wrong"],e["expected_outcome"],"NOT RUN","",e["expected_rupees_short"],"",""]); continue
    a=x["facts"]["c1"]; why="; ".join(r["detail"] for r in x["decision"]["rules"] if r["status"]!="pass")
    s=(x["log"]["endedAt"]-x["log"]["startedAt"])/1000
    rows.append([c,e["group"],e["what_is_wrong"],e["expected_outcome"],a.get("answer"),"yes" if a.get("answer")==e["expected_outcome"] else "NO",e["expected_rupees_short"],a.get("short","") if e["expected_rupees_short"] else "",f"{s:.0f}",why])
w=csv.writer(open("results/results.csv","w",newline="",encoding="utf-8")); w.writerow("case,group,what_is_wrong,expected,actual,match,expected_rupees_short,rupees_short,seconds,why".split(",")); w.writerows(rows)
for lab,pre in (("24 main cases","CAP"),("6 fresh cases","F")):
    R=[r for r in rows if r[0][0] in pre and r[4]!="NOT RUN"]; print(lab,":",sum(r[5]=="yes" for r in R),"of",len(R),"as expected")
for r in rows: print(*r[:2],r[3],"|",r[4],"|",r[6],r[7],r[8],r[9] if r[5]!="yes" and len(r)>9 else "")
