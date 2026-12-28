"""Compares one plain question to Patram with the workflow, on the same cases. Usage: python score_baseline.py"""
import csv,json
exp={r["case"]:r for r in csv.DictReader(open("expected.csv",encoding="utf-8"))}
wf={r["case"]:r for r in csv.DictReader(open("results/results.csv",encoding="utf-8"))}
got={x["file"][:3]:x for x in json.load(open("results/baseline-raw.json",encoding="utf-8")) if x["status"]!="failed"}
rows=[];b=w=0
for c in sorted(got,key=list(exp).index):
    e=exp[c];f=next((v for v in got[c]["facts"].values() if "answer" in v),{})
    ok=str(f.get("answer") or "").strip().upper()==e["expected_outcome"];b+=ok;w+=wf[c]["match"]=="yes"
    rows.append([c,e["expected_outcome"],f.get("answer"),f.get("rupees_short"),"yes" if ok else "NO",wf[c]["actual"],wf[c]["match"]]);print(*rows[-1],sep=" | ")
o=csv.writer(open("results/baseline.csv","w",newline="",encoding="utf-8"));o.writerow("case,expected,one_question_answer,one_question_rupees,one_question_match,workflow_answer,workflow_match".split(","));o.writerows(rows)
print("One question:",b,"of",len(rows)," Workflow:",w,"of",len(rows))
