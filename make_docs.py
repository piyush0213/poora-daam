"""Draws the synthetic mandi papers. Every person, firm, vehicle, account and number is invented.
Run: python make_docs.py   (needs playwright + Pillow + numpy, and Chrome)"""
import csv, os, io, random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "documents")
os.makedirs(OUT, exist_ok=True)

BASE = dict(farmer="Gurmeet Singh", village="Rampura Kalan", vehicle="PB 00 T 4471", slip="WB-20814", bill_slip=None,
            gross=9460, tare=3180, bags=100, bagwt=58, net=None, qtl=None, rate=2441, grade="Common", moisture=16.2, amount=None,
            deds=[("Unloading (labour)", 540.0)], net_payable=None, paid=None, payee=None, acct="XXXX4471", pay_acct=None,
            d1="06/10/2026", d2="06/10/2026", d3="08/10/2026", bill="JF-3391", pay_bill=None, style="plain", look={}, skip=None, wrong=None)
def r2(x): return round(x + 1e-9, 2)
def inr(x, dec=2):
    s = f"{x:.{dec}f}"; i, _, d = s.partition("."); h, t = i[:-3], i[-3:]
    while len(h) > 2: t = h[-2:] + "," + t; h = h[:-2]
    return (h + "," if h else "") + t + ("." + d if d else "")

# (id, group, expected outcome, rupees short expected (None = not scored), what is wrong, overrides)
PAID, ASK, PERSON = "PAID IN FULL", "ASK FOR THE MONEY", "A PERSON DECIDES"
CASES = [
 ("C01","clean",PAID,0,"Nothing. Plain papers.",{}),
 ("C02","clean",PAID,0,"Nothing. Grade A at the Grade A price; name in capitals on the payment paper.",dict(farmer="Harbhajan Kaur",payee="HARBHAJAN KAUR",grade="Grade A",rate=2461,gross=11240,tare=3620,bags=120,bagwt=70,slip="WB-20877",bill="JF-3420",vehicle="PB 00 K 1902",acct="XXXX9023",village="Dhilwan Khurd")),
 ("C03","clean",PAID,0,"Nothing. Two lawful labour charges are taken off.",dict(farmer="Sukhdev Ram",deds=[("Unloading (labour)",612.0),("Cleaning (labour)",438.0)],gross=8725,tare=2990,bags=92,bagwt=53,slip="WB-20901",bill="JF-3432",acct="XXXX3107")),
 ("C04","clean",PAID,0,"Nothing. All three are crooked phone photos with a shadow.",dict(farmer="Baljinder Singh",gross=7340,tare=2410,bags=79,bagwt=46,slip="WB-21003",bill="JF-3460",acct="XXXX6650",look=dict(s="photo",b="photo",p="photo"))),
 ("C05","clean",PAID,0,"Nothing. Hindi labels next to the English headings.",dict(farmer="Ramesh Kumar",style="hindi",vehicle="HR 00 B 7718",village="Kheri Naru",gross=9980,tare=3340,bags=106,bagwt=61,slip="KN-7741",bill="JF-118",acct="XXXX2280")),
 ("C06","clean",PAID,0,"Nothing. Sold above MSP, and the payment is rounded to the rupee.",dict(farmer="Jaspal Kaur",rate=2473.5,gross=8112,tare=2875,bags=84,bagwt=49,slip="WB-21040",bill="JF-3477",acct="XXXX5514",round_pay=True)),
 ("C07","clean",PAID,0,"Nothing. The slip and the bill are filled in by hand (handwriting font).",dict(farmer="Mohan Lal",style="hand",gross=6890,tare=2260,bags=74,bagwt=43,slip="WB-882",bill="JF-207",acct="XXXX7391")),
 ("C08","clean",PAID,0,"Nothing. No deduction line at all; dates written in words.",dict(farmer="Kulwant Singh",deds=[],d1="9 October 2026",d2="9 October 2026",d3="12 October 2026",gross=10350,tare=3410,bags=111,bagwt=64,slip="WB-21122",bill="JF-3502",acct="XXXX8846")),
 ("A09","money short",ASK,None,"The bill has 2.40 quintals less than the scale.",dict(farmer="Nirmal Singh",short_q=2.40,slip="WB-21140",bill="JF-3511",acct="XXXX1175")),
 ("A10","money short",ASK,None,"Paid Rs 2,150 a quintal, below MSP. All three papers agree with each other.",dict(farmer="Satpal Singh",rate=2150,gross=9120,tare=3050,bags=97,bagwt=56,slip="WB-21166",bill="JF-3524",acct="XXXX6032")),
 ("A11","money short",ASK,None,"The bill multiplies wrong: two digits are swapped in the amount.",dict(farmer="Paramjit Kaur",amount_delta=-3600,gross=9705,tare=3245,bags=103,bagwt=60,slip="WB-21180",bill="JF-3530",acct="XXXX4418")),
 ("A12","money short",ASK,None,"The agent's 2.5% commission is taken from the farmer.",dict(farmer="Darshan Singh",commission=True,gross=9300,tare=3120,bags=99,bagwt=57,slip="WB-21195",bill="JF-3541",acct="XXXX2907")),
 ("A13","money short",ASK,None,"The bill is right, but Rs 5,000 less was paid.",dict(farmer="Avtar Singh",pay_delta=-5000,gross=8840,tare=2960,bags=94,bagwt=55,slip="WB-21210",bill="JF-3549",acct="XXXX7720")),
 ("A14","money short",ASK,None,"The slip subtracts wrong by 200 kg. The bill and the payment copy the wrong figure, so everything matches.",dict(farmer="Lakhbir Singh",net_delta=-200,gross=10480,tare=3460,bags=112,bagwt=65,slip="WB-21233",bill="JF-3560",acct="XXXX3389")),
 ("A15","money short",ASK,None,"Grade A paddy paid at the Common price, Rs 20 a quintal less.",dict(farmer="Manjit Kaur",grade="Grade A",rate=2441,gross=11020,tare=3580,bags=119,bagwt=69,slip="WB-21251",bill="JF-3571",acct="XXXX9954")),
 ("A16","money short",ASK,None,"Two small cuts at once: market fee taken from the farmer, and the payment is short by Rs 300.",dict(farmer="Surjit Singh",fee=True,pay_delta=-300,gross=7980,tare=2650,bags=85,bagwt=49,slip="WB-21270",bill="JF-3580",acct="XXXX1246",look=dict(b="photo"))),
 ("P17","person",PERSON,None,"Below MSP, but the grain is at 19.4% moisture, over the 17% limit. The lower price may be fair.",dict(farmer="Balwinder Singh",rate=2290,moisture=19.4,slip="WB-21291",bill="JF-3588",acct="XXXX5063")),
 ("P18","person",PERSON,None,"The money went to another person's account.",dict(farmer="Charanjit Kaur",payee="Vikram Traders",pay_acct="XXXX7008",slip="WB-21304",bill="JF-3595",acct="XXXX8471")),
 ("P19","person",PERSON,None,"The bill quotes another weighbridge slip.",dict(farmer="Hardeep Singh",slip="WB-21318",bill_slip="WB-21381",bill="JF-3601",acct="XXXX6627")),
 ("P20","person",PERSON,None,"The payment is dated before the sale.",dict(farmer="Resham Singh",d1="14/10/2026",d2="14/10/2026",d3="10/10/2026",slip="WB-21335",bill="JF-3612",acct="XXXX2359")),
 ("P21","person",PERSON,None,"The weighbridge slip is too blurred to read.",dict(farmer="Jagtar Singh",slip="WB-21350",bill="JF-3620",acct="XXXX9106",look=dict(s="blur"))),
 ("P22","person",PERSON,None,"The payment paper is missing: a blank page is in its place.",dict(farmer="Amrik Singh",slip="WB-21366",bill="JF-3631",acct="XXXX3074",wrong="blank")),
 ("P23","person",PERSON,None,"Wrong document: an electricity bill is in place of the payment paper.",dict(farmer="Gurdial Singh",slip="WB-21377",bill="JF-3640",acct="XXXX4895",wrong="electricity")),
 ("P24","person",PERSON,None,"An unexplained 'Misc. adjustment' of Rs 1,850 is taken off.",dict(farmer="Kashmir Singh",deds=[("Unloading (labour)",540.0),("Misc. adjustment",1850.0)],slip="WB-21390",bill="JF-3652",acct="XXXX7542")),
]

def fill(o):
    c = {**BASE, **o}; true_net = c["gross"] - c["tare"] - c["bagwt"]
    c["net"] = true_net + o.get("net_delta", 0); c["qtl"] = r2(c["net"] / 100 - o.get("short_q", 0))
    c["amount"] = r2(c["qtl"] * c["rate"]) + o.get("amount_delta", 0); c["deds"] = list(c["deds"])
    if o.get("commission"): c["deds"].append(("Commission 2.5%", r2(c["amount"] * .025)))
    if o.get("fee"): c["deds"].append(("Market fee", r2(c["amount"] * .01)))
    c["net_payable"] = r2(c["amount"] - sum(d for _, d in c["deds"]))
    c["paid"] = r2(c["net_payable"] + o.get("pay_delta", 0))
    if o.get("round_pay"): c["paid"] = float(round(c["paid"]))
    c["payee"] = c["payee"] or c["farmer"]; c["pay_acct"] = c["pay_acct"] or c["acct"]; c["bill_slip"] = c["bill_slip"] or c["slip"]
    msp = 2461 if c["grade"] == "Grade A" else 2441
    lawful = sum(d for n, d in c["deds"] if "Commission" not in n and "fee" not in n)
    c["gap"] = r2(true_net / 100 * max(c["rate"], msp) - lawful - c["paid"])
    return c

CSS = """<meta charset=utf-8><style>*{box-sizing:border-box}body{margin:0;background:#fff;color:#1a1a1a;font:21px/1.45 Arial,'Nirmala UI'}
.p{width:900px;padding:44px 50px;position:relative}table{width:100%;border-collapse:collapse;margin:14px 0}td,th{border:1px solid #555;padding:8px 12px;text-align:left}
h1{font-size:30px;text-align:center;margin:6px 0}.c{text-align:center}.s{font-size:16px;color:#555}.r{text-align:right}.big{font-size:27px;font-weight:700}
.syn{margin-top:22px;font-size:14px;color:#777;text-align:center}.hand{font-family:'Ink Free','Segoe Print',cursive;font-size:27px;color:#12307a;font-weight:700}
.stamp{position:absolute;right:70px;bottom:75px;border:3px solid #5b3a8f;color:#5b3a8f;border-radius:50%;width:135px;height:135px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:15px;transform:rotate(-14deg);opacity:.55}
.slip{background:#fffdf0;font-family:Consolas,'Nirmala UI'}.bill{background:#fdf6f3}</style>"""
SYN = "<div class=syn>SYNTHETIC SAMPLE made for a hackathon test. No real person, firm or account.</div>"
HI = dict(slip="धर्मकांटा पर्ची ", bill="बिक्री पर्चा ", pay="भुगतान सूचना ")
def lab(c, en, hi): return f"{hi} / {en}" if c["style"] == "hindi" else en
def val(c, v): return f"<span class=hand>{v}</span>" if c["style"] == "hand" else f"{v}"
def slip(c):
    rows = [("Slip no.","पर्ची नं.",c["slip"]),("Date","तारीख",c["d1"]),("Farmer","किसान",c["farmer"]),("Village","गाँव",c["village"]),("Vehicle no.","गाड़ी नं.",c["vehicle"]),
            ("Goods","माल",f"Paddy, {c['bags']} jute bags"),("Gross weight (kg)","कुल वजन (kg)",c["gross"]),("Tare weight (kg)","खाली गाड़ी का वजन (kg)",c["tare"]),
            ("Weight of empty bags (kg)","खाली बोरियों का वजन (kg)",c["bagwt"]),("NET WEIGHT (kg)","शुद्ध वजन (kg)",f"<b class=big>{c['net']}</b>")]
    return CSS+f"<div class='p slip'><h1>{HI['slip'] if c['style']=='hindi' else ''}WEIGHBRIDGE SLIP</h1><p class='c s'>Sample Dharam Kanta, New Grain Market</p><table>"+"".join(f"<tr><td width=48%>{lab(c,e,h)}</td><td>{val(c,v)}</td></tr>" for e,h,v in rows)+"</table><p class='s'>Operator signature: ____________</p>"+SYN+"</div>"
def bill(c):
    ded = "".join(f"<tr><td>{n}</td><td class=r>{val(c,inr(a))}</td></tr>" for n,a in c["deds"])
    ded = f"<table><tr><th>{lab(c,'Deductions','कटौती')}</th><th class=r>Rs</th></tr>{ded}</table>" if ded else ""
    v = lambda x: val(c, x)
    return CSS+f"<div class='p bill'><h1>{HI['bill'] if c['style']=='hindi' else ''}SALE BILL (to the farmer)</h1><p class='c s'>Sample Commission Agents, Shop 00, New Grain Market</p><table><tr><td>{lab(c,'Bill no.','बिल नं.')}</td><td>{v(c['bill'])}</td><td>{lab(c,'Date','तारीख')}</td><td>{v(c['d2'])}</td></tr><tr><td>{lab(c,'Farmer','किसान')}</td><td>{v(c['farmer'])}</td><td>{lab(c,'Weighbridge slip no.','कांटा पर्ची नं.')}</td><td>{v(c['bill_slip'])}</td></tr><tr><td>{lab(c,'Farmer bank a/c','बैंक खाता')}</td><td>{v(c['acct'])}</td><td>{lab(c,'Moisture %','नमी %')}</td><td>{v(c['moisture'])}</td></tr></table><table><tr><th>{lab(c,'Crop','फसल')}</th><th>{lab(c,'Grade','ग्रेड')}</th><th class=r>{lab(c,'Weight (quintal)','वजन (quintal)')}</th><th class=r>{lab(c,'Rate (Rs/quintal)','भाव (Rs/quintal)')}</th><th class=r>{lab(c,'Amount (Rs)','रकम (Rs)')}</th></tr><tr><td>Paddy</td><td>{v(c['grade'])}</td><td class=r>{v('%.2f'%c['qtl'])}</td><td class=r>{v(inr(c['rate']))}</td><td class=r>{v(inr(c['amount']))}</td></tr></table>{ded}<table><tr><td class=big>{lab(c,'NET PAYABLE (Rs)','देय रकम (Rs)')}</td><td class='r big'>{v(inr(c['net_payable']))}</td></tr></table><div class=stamp>SAMPLE<br>MANDI<br>STAMP</div>"+SYN+"</div>"
def pay(c):
    if c["wrong"] == "blank": return CSS+"<div class=p style='height:900px;background:#fbfbf8'></div>"
    if c["wrong"] == "electricity":
        return CSS+f"<div class=p><h1>ELECTRICITY BILL</h1><p class='c s'>Sample Power Distribution Company</p><table><tr><td>Consumer</td><td>{c['farmer']}</td></tr><tr><td>Consumer no.</td><td>SAMPLE-000-118</td></tr><tr><td>Bill date</td><td>{c['d3']}</td></tr><tr><td>Units used</td><td>412</td></tr><tr><td>Amount payable (Rs)</td><td class=big>2,846.00</td></tr><tr><td>Due date</td><td>24/10/2026</td></tr></table>"+SYN+"</div>"
    rows = [("Date of payment","भुगतान की तारीख",c["d3"]),("Paid to","किसको",c["payee"]),("Bank account","बैंक खाता",c["pay_acct"]),("Against bill no.","बिल नं.",c["bill"]),("Reference","संदर्भ","SAMPLE"+c["bill"][3:]+"UTR"),("Amount credited (Rs)","जमा रकम (Rs)",f"<b class=big>{inr(c['paid'])}</b>")]
    return CSS+f"<div class=p><h1>{HI['pay'] if c['style']=='hindi' else ''}PAYMENT ADVICE</h1><p class='c s'>Sample Gramin Bank</p><table>"+"".join(f"<tr><td width=45%>{lab(c,e,h)}</td><td>{v}</td></tr>" for e,h,v in rows)+"</table>"+SYN+"</div>"

def look(im, kind, seed):
    rnd = random.Random(seed)
    if kind == "photo":
        w, h = im.size; bg = Image.new("RGB", (w+160, h+160), (112, 92, 74)); bg.paste(im, (80, 80))
        bg = bg.rotate(rnd.choice([-4.5, -3.2, 3.4, 5]), resample=Image.BICUBIC, fillcolor=(112, 92, 74))
        W, H = bg.size; a = np.asarray(bg).astype(float); g = np.linspace(1.05, .58, W)[None, :, None]; a *= g
        a += np.random.default_rng(seed).normal(0, 7, a.shape); im = Image.fromarray(a.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.9))
    if kind == "blur": im = im.filter(ImageFilter.GaussianBlur(11))
    return im

if __name__ == "__main__":
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 900, "height": 600}, device_scale_factor=1.5)
        for n, (cid, grp, exp, gap, wrong, o) in enumerate(CASES):
            c = fill(o); d = os.path.join(OUT, cid); os.makedirs(d, exist_ok=True)
            for k, (name, fn) in enumerate([("1-slip", slip), ("2-bill", bill), ("3-payment", pay)]):
                pg.set_content(fn(c)); im = Image.open(io.BytesIO(pg.locator(".p").screenshot())).convert("RGB")
                look(im, c["look"].get("sbp"[k]), n*10+k).save(os.path.join(d, name + ".jpg"), quality=88)
            eg = f"{c['gap']:.2f}" if grp != "person" else ""
            if grp == "clean": assert abs(c["gap"]) <= 1, (cid, c["gap"])
            if grp == "money short": assert c["gap"] > 50, (cid, c["gap"])
            rows.append([cid, grp, wrong, exp, eg])
    with open(os.path.join(OUT, "..", "expected.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["case", "group", "what_is_wrong", "expected_outcome", "expected_rupees_short"]); w.writerows(rows)
    for r in rows: print(r[0], r[3], r[4])
