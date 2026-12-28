"""Writes workflow/poora-daam.json, the file you Import in the Playground."""
import json,os
F=lambda k,t,h:{"key":k,"kind":t,"hint":h}
T="the printed heading at the top of the page, exactly as printed; null if there is none"
n=[0]
def rule(sev,op,value="",calc="",field="",label="",other="",value2="",key=""):
    n[0]+=1; r=dict(id=f"rule{n[0]:02d}",field=field,op=op,value=value,value2=value2,other=other,severity=sev)
    if calc: r["calc"]=calc
    if label: r["label"]=label
    if key: r["key"]=key
    return r
def doc(i,title,exp,after): return dict(id=i,title=title,type="document",expected=exp,verify=False,onMismatch="stop",sample=None,fileName=None,slot=title,after=after)
def ext(i,title,d,fields,tables=None): return dict(id=i,title=title,after=[d],type="extract",doc=d,pages=dict(mode="first",list=""),fields=fields,tables=tables or [],when=None)
OK='has(e1.title, "weigh", "kanta", "tol parchi") && has(e2.title, "sale", "form j", "j form", "purchase") && has(e3.title, "payment", "credit advice", "remittance", "transfer")'
MSP='if(has(e2.grade, "grade a"), 2461, 2441)'
NET='(e1.gross_kg - e1.tare_kg - e1.empty_bags_kg)'
BAD='has(e2.deductions[*].name, "commission", "arhtiya", "dami", "market fee", "cess", "rural development")'
LAW='has(e2.deductions[*].name, "unloading", "cleaning", "labour")'
# moisture over 17%: the price may be cut fairly, so the money sum uses the billed rate and a person looks
RATE=f'if(e2.moisture <= 17, max(e2.rate, {MSP}), e2.rate)'
GAP=f'{NET} / 100 * {RATE} - sum(pick(e2.deductions[*].amount, not({BAD}))) - e3.paid'
# the three papers must be the right papers, and about the same sale, before code may say "short"
SAME='e1.slip_no == e2.slip_no'
g=lambda x:f'if({OK}, if({SAME}, {x}, null), null)'
rules=[
 rule("flag","equals","true",calc='has(e1.title, "weigh", "kanta", "tol parchi")',label="Paper 1 is a weighbridge slip"),
 rule("flag","equals","true",calc='has(e2.title, "sale", "form j", "j form", "purchase")',label="Paper 2 is a sale bill"),
 rule("flag","equals","true",calc='has(e3.title, "payment", "credit advice", "remittance", "transfer")',label="Paper 3 is a payment advice"),
 rule("flag","same_as",field="e1.slip_no",other="e2.slip_no"),
 rule("flag","same_as",field="e2.bill_no",other="e3.bill_no"),
 rule("flag","name_match",field="e2.farmer",other="e1.farmer"),
 rule("flag","name_match",field="e3.payee",other="e2.farmer"),
 rule("flag","same_as",field="e3.account",other="e2.account"),
 rule("flag","at_least","0",calc="days(e1.date, e2.date)",label="Days from weighing to bill"),
 rule("flag","at_least","0",calc="days(e2.date, e3.date)",label="Days from bill to payment"),
 rule("flag","at_most","17",field="e2.moisture"),
 rule("flag","at_most","0.6",calc="e1.empty_bags_kg / e1.bags",label="Weight taken off per empty bag (kg)"),
 rule("flag","at_most","0",calc=f"howmany(not({LAW}) && not({BAD}))",label="Deductions nobody has explained"),
 rule("fail","at_most","1",calc=g(f"abs({NET} - e1.net_kg)"),label="Slip: kg wrong in gross minus tare minus bags"),
 rule("fail","at_most","1",calc=g(f"{NET} - e2.quintals * 100"),label="Kg on the scale that are not on the bill"),
 rule("fail","at_most","0",calc=g(f"{RATE} - e2.rate"),label="Rs per quintal below MSP"),
 rule("fail","at_most","2",calc=g("abs(e2.quintals * e2.rate - e2.amount)"),label="Bill: Rs wrong in weight times rate"),
 rule("fail","at_most","0",calc=g(f"howmany({BAD})"),label="Buyer's charges taken from the farmer"),
 rule("fail","at_most","2",calc=g("e2.net_payable - e3.paid"),label="Rs on the bill that were not paid"),
 rule("fail","at_most","5",calc=g(GAP),label="RUPEES THE FARMER IS SHORT",key="short"),
]
# One plain answer. howmany() counts only what is surely true, so an unread value can never lead to "paid" or "ask".
SURE=['has(e1.title, "weigh", "kanta", "tol parchi")','has(e2.title, "sale", "form j", "j form", "purchase")','has(e3.title, "payment", "credit advice", "remittance", "transfer")',SAME,'e2.bill_no == e3.bill_no','e2.account == e3.account',
 '(has(e2.farmer, e1.farmer) || has(e1.farmer, e2.farmer))','(has(e3.payee, e2.farmer) || has(e2.farmer, e3.payee))',
 'days(e1.date, e2.date) >= 0','days(e2.date, e3.date) >= 0','e2.moisture <= 17','e1.empty_bags_kg / e1.bags <= 0.6',
 f'howmany(not({LAW}) && not({BAD})) == 0','e1.net_kg > 0','e2.quintals * e2.rate > 0','e2.amount > 0','e2.net_payable > 0',f'{GAP} >= 0 - 50']
SHORT=[f'abs({NET} - e1.net_kg) > 1',f'{NET} - e2.quintals * 100 > 1',f'{RATE} - e2.rate > 0','abs(e2.quintals * e2.rate - e2.amount) > 2',f'howmany({BAD}) > 0','e2.net_payable - e3.paid > 2',f'{GAP} > 5']
rules.insert(13,rule("flag","at_least","-50",calc=g(GAP),label="Rupees short (far below zero means a misread or an overpayment)"))
rules.append(rule("flag","present",calc=f'if(howmany({", ".join(SURE)}) == {len(SURE)}, if(howmany({", ".join(SHORT)}) > 0, "ASK FOR THE MONEY", "PAID IN FULL"), "A PERSON DECIDES")',label="ANSWER",key="answer"))
W=lambda v:dict(block="c1",field="answer",op="equals",value=v)
wf=dict(id="pooradaam",name="Poora Daam: was the farmer paid in full?",blocks=[
 doc("d1","Weighbridge slip","weighbridge slip",[]),doc("d2","Sale bill","mandi sale bill given to the farmer",["d1"]),doc("d3","Payment advice","bank payment advice",["d2"]),
 ext("e1","From the slip","d1",[F("title","str",T),F("slip_no","code",""),F("date","date","day first"),F("farmer","str","the farmer's name only"),F("bags","num","number of bags"),F("gross_kg","num","gross weight, in kg"),F("tare_kg","num","tare weight, the empty vehicle, in kg"),F("empty_bags_kg","num","weight of empty bags, in kg; 0 if the slip has no such line"),F("net_kg","num","net weight exactly as printed; do not work it out")]),
 ext("e2","From the bill","d2",[F("title","str",T),F("bill_no","code",""),F("date","date","day first"),F("farmer","str","the farmer's name only"),F("slip_no","code","the weighbridge slip number written on the bill"),F("account","code","farmer bank account, as printed"),F("moisture","num","moisture percent"),F("grade","str","grade of the crop: Common or Grade A"),F("quintals","num","weight in quintals"),F("rate","money","rate per quintal"),F("amount","money","amount for the crop before deductions, exactly as printed; do not work it out"),F("net_payable","money","net payable exactly as printed; do not work it out")],
   [dict(key="deductions",columns=[F("name","str","what is taken off"),F("amount","money","rupees taken off")],hint="every line under Deductions; an empty list if the bill has no Deductions table")]),
 ext("e3","From the payment","d3",[F("title","str",T),F("date","date","date of payment, day first"),F("payee","str","paid to"),F("account","code","the value beside 'Bank account'"),F("bill_no","code","the value beside 'Against bill no.', not the bank account"),F("paid","money","amount credited")]),
 dict(id="c1",title="Full price checks",after=["e1","e2","e3"],type="check",rules=rules,when=None),
 dict(id="r1",title="Ask for the money",after=["c1"],type="review",editable=True,ports=True,when=W("ASK FOR THE MONEY"),
  instruction="The papers belong together and money is missing. Compare the red figures with the papers. If Patram misread one, correct it here. Approve, and the farmer asks the agent in writing for the amount in RUPEES THE FARMER IS SHORT."),
 dict(id="r2",title="A person decides",after=["c1"],type="review",editable=True,ports=True,when=W("A PERSON DECIDES"),
  instruction="Code will not judge this one: a paper is unreadable, missing, wrong or about another sale, or there may be a fair reason. The yellow lines say which. Get the right paper or ask the farmer. Do not accuse anybody yet.")],
 version=2,real=["The farmer photographs three papers at a help desk.","If money is missing, the helper writes to the commission agent and the market committee with the amount."])
os.makedirs("workflow",exist_ok=True); json.dump(wf,open("workflow/poora-daam.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
for b in wf["blocks"]:
    if b["type"]=="document": b["batch"]=True
wf["name"]+=" (many farmers at once)"; wf["id"]="pooradaamb"
json.dump(wf,open("workflow/poora-daam-batch.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
