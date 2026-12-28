"""What would a tool that only asks "do the three papers match, and does the bill add up?" have said? Uses the same Patram readings. Usage: python compare_match_only.py"""
import csv,json
exp={r["case"]:r for f in ("expected.csv","expected_fresh.csv") for r in csv.DictReader(open(f,encoding="utf-8"))}
wf={r["case"]:r for r in csv.DictReader(open("results/results.csv",encoding="utf-8"))}
raw={x["file"][:3]:x["facts"] for x in json.load(open("results/final-run-raw.json",encoding="utf-8")) if x["status"]!="failed"}
near=lambda a,b,t:a is not None and b is not None and abs(a-b)<=t
rows=[]
for c,e in exp.items():
    s,b,p=(raw[c].get(k,{}) for k in ("e1","e2","e3")); g=lambda d,k:d.get(k)
    ded=sum((d.get("amount") or 0) for d in g(b,"deductions") or [])
    ok=dict(slip_no=bool(g(s,"slip_no")) and g(s,"slip_no")==g(b,"slip_no"),bill_no=bool(g(b,"bill_no")) and g(b,"bill_no")==g(p,"bill_no"),account=bool(g(b,"account")) and g(b,"account")==g(p,"account"),
     weight=near(g(s,"net_kg"),(g(b,"quintals") or -9)*100,1),rate_sum=near(g(b,"amount"),(g(b,"quintals") or 0)*(g(b,"rate") or 0),2),bill_sum=near(g(b,"net_payable"),(g(b,"amount") or 0)-ded,2),paid=near(g(p,"paid"),g(b,"net_payable"),2))
    rows.append([c,e["expected_outcome"],"all match" if all(ok.values()) else "does not match: "+", ".join(k for k,v in ok.items() if not v),wf[c]["actual"]])
w=csv.writer(open("results/match-only.csv","w",newline="",encoding="utf-8"));w.writerow(["case","expected","match_only_check","workflow"]);w.writerows(rows)
for r in rows: print(*r,sep=" | ")
ask=[r for r in rows if r[1]=="ASK FOR THE MONEY"];print("Money missing, but the papers match:",[r[0] for r in ask if r[2]=="all match"],"of",len(ask))
