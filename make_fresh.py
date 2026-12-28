"""Six fresh cases in a different paper layout, drawn AFTER the workflow was frozen, to see if it only works on papers it was tuned on."""
import csv, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
from make_docs import fill, look, inr, CSS, SYN, PAID, ASK, PERSON
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"documents_fresh")
C2=CSS+"<style>.p{width:1000px;font-family:Georgia,'Nirmala UI';font-size:22px}.k{display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin:20px 0}.k div{border-bottom:1px dotted #777;padding:6px 0}h1{text-align:left;border-bottom:4px double #333;padding-bottom:8px}</style>"
kv=lambda rows:"<div class=k>"+"".join(f"<div>{k}: <b>{v}</b></div>" for k,v in rows)+"</div>"
def slip(c): return C2+"<div class=p style='background:#eef4ee'><h1>KANTA PARCHI - WEIGHMENT SLIP</h1>"+kv([("Ticket / slip no.",c["slip"]),("Dt.",c["d1"]),("Lorry",c["vehicle"]),("Kisan (farmer)",c["farmer"]),("Material","Paddy"),("Jute bags",c["bags"]),("First weight (gross)",f"{c['gross']} kg"),("Second weight (tare)",f"{c['tare']} kg"),("Less empty bags",f"{c['bagwt']} kg"),("Net weight",f"{c['net']} kg")])+SYN+"</div>"
def bill(c):
    ded="".join(f"<tr><td>Less: {n}</td><td class=r>{inr(a)}</td></tr>" for n,a in c["deds"])
    return C2+"<div class=p><h1>FORM J (sale voucher for the farmer)</h1>"+kv([("Form no.",c["bill"]),("Date",c["d2"]),("Seller (farmer)",c["farmer"]),("Kanta slip no.",c["bill_slip"]),("A/c of seller",c["acct"]),("Moisture found",f"{c['moisture']}%")])+f"<table><tr><td>Paddy, quality: {c['grade']}</td><td class=r></td></tr><tr><td>Weight in quintals</td><td class=r>{c['qtl']:.2f}</td></tr><tr><td>Price per quintal, Rs</td><td class=r>{inr(c['rate'])}</td></tr><tr><td>Value of crop, Rs</td><td class=r>{inr(c['amount'])}</td></tr></table><b>Deductions</b><table>{ded}</table><table><tr><td><b>Net payable to seller, Rs</b></td><td class=r><b>{inr(c['net_payable'])}</b></td></tr></table>"+SYN+"</div>"
def pay(c): return C2+"<div class=p style='background:#eef2fa'><h1>CREDIT ADVICE - NEFT</h1><p>Sample Cooperative Bank</p>"+kv([("Value date",c["d3"]),("Beneficiary",c["payee"]),("Beneficiary a/c",c["pay_acct"]),("Remark: against bill no.",c["bill"]),("UTR","SAMPLE-UTR"),("Amount credited","Rs "+inr(c["paid"]))])+SYN+"</div>"
CASES=[
 ("F25","clean",PAID,"Nothing. New layout.",dict(farmer="Swaran Singh",gross=8230,tare=2790,bags=87,bagwt=50,slip="KP-5521",bill="J-90412",acct="XXXX1188",moisture=15.8)),
 ("F26","clean",PAID,"Nothing. New layout, crooked phone photos, Grade A.",dict(farmer="Rajinder Kaur",grade="Grade A",rate=2461,gross=9925,tare=3275,bags=106,bagwt=61,slip="KP-5537",bill="J-90420",acct="XXXX7063",moisture=16.7,look=dict(s="photo",b="photo",p="photo"))),
 ("F27","money short",ASK,"New layout. Grade A paid at Rs 2,390, below MSP.",dict(farmer="Joginder Pal",grade="Grade A",rate=2390,gross=10110,tare=3390,bags=107,bagwt=62,slip="KP-5549",bill="J-90433",acct="XXXX4437",moisture=16.0)),
 ("F28","money short",ASK,"New layout. Commission taken from the farmer, in a crooked photo.",dict(farmer="Nachhatar Singh",commission=True,gross=8675,tare=2905,bags=92,bagwt=53,slip="KP-5560",bill="J-90441",acct="XXXX3920",look=dict(b="photo"))),
 ("F29","person",PERSON,"New layout. The Form J belongs to another slip.",dict(farmer="Mukhtiar Singh",slip="KP-5571",bill_slip="KP-5517",bill="J-90456",acct="XXXX6684")),
 ("F30","person",PERSON,"New layout. The Form J was uploaded twice, once in place of the slip.",dict(farmer="Ajmer Singh",slip="KP-5583",bill="J-90462",acct="XXXX2251",twice=True)),
]
rows=[]
with sync_playwright() as p:
    pg=p.chromium.launch(channel="chrome").new_page(viewport={"width":1000,"height":600},device_scale_factor=1.4)
    for n,(cid,grp,exp,wrong,o) in enumerate(CASES):
        c=fill(o); d=os.path.join(OUT,cid); os.makedirs(d,exist_ok=True)
        for k,(name,fn) in enumerate([("1-slip",bill if o.get("twice") else slip),("2-bill",bill),("3-payment",pay)]):
            pg.set_content(fn(c)); im=Image.open(io.BytesIO(pg.locator(".p").screenshot())).convert("RGB")
            look(im,c["look"].get("sbp"[k]),500+n*10+k).save(os.path.join(d,name+".jpg"),quality=88)
        rows.append([cid,grp,wrong,exp,f"{c['gap']:.2f}" if grp!="person" else ""])
csv.writer(open("expected_fresh.csv","w",newline="",encoding="utf-8")).writerows([["case","group","what_is_wrong","expected_outcome","expected_rupees_short"]]+rows)
for r in rows: print(r)
