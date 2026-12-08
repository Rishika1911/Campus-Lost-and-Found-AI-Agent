#!/usr/bin/env python3
"""Campus Lost & Found Intelligent Agent — standard-library web application."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from pathlib import Path
from datetime import datetime
import json, re, html

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'reports.json'
SEED = [
 {'id':1,'kind':'found','item':'Black wireless earbuds in charging case','category':'Electronics','color':'Black','location':'Library, second floor','date':'2026-12-06','details':'Found near the group study tables. Small oval case with a scratch on the lid.','contact':'lostfound@campus.edu'},
 {'id':2,'kind':'found','item':'Blue water bottle','category':'Bottle','color':'Blue','location':'Main cafeteria','date':'2026-12-06','details':'Metal bottle with a white sticker and flip-top lid.','contact':'lostfound@campus.edu'},
 {'id':3,'kind':'found','item':'Brown leather wallet','category':'Wallet','color':'Brown','location':'Basketball court entrance','date':'2026-12-05','details':'Slim wallet handed to security desk.','contact':'security@campus.edu'},
 {'id':4,'kind':'found','item':'Black earbuds case','category':'Electronics','color':'Black','location':'Library, first floor','date':'2026-12-04','details':'Charging case found beside a computer station.','contact':'lostfound@campus.edu'},
 {'id':5,'kind':'lost','item':'Grey hoodie','category':'Clothing','color':'Grey','location':'Auditorium','date':'2026-12-06','details':'Medium size hoodie left after a club event.','contact':'student@example.com'}
]
def load_data():
    if not DB.exists(): DB.write_text(json.dumps(SEED, indent=2), encoding='utf-8')
    try: return json.loads(DB.read_text(encoding='utf-8'))
    except Exception: return SEED.copy()
def save_data(rows):
    DB.parent.mkdir(exist_ok=True); DB.write_text(json.dumps(rows, indent=2), encoding='utf-8')
def tokens(text):
    return set(re.findall(r'[a-z0-9]+', (text or '').lower())) - {'the','a','an','in','on','near','with','and','of','to','for'}
def similarity(lost, found):
    lt=tokens(lost.get('item','')+' '+lost.get('details','')); ft=tokens(found.get('item','')+' '+found.get('details',''))
    overlap=len(lt & ft)/max(1,len(lt | ft)); score=overlap*42; reasons=[]
    if overlap>0.05: reasons.append('item description shares keywords')
    if lost.get('category','')==found.get('category','') and lost.get('category'): score+=22; reasons.append('same item category')
    if lost.get('color','').lower() and lost.get('color','').lower()==found.get('color','').lower(): score+=16; reasons.append('same colour')
    ll=tokens(lost.get('location','')); fl=tokens(found.get('location','')); loc=len(ll & fl)/max(1,len(ll | fl))
    if loc: score+=min(12,loc*20); reasons.append('location is similar')
    try:
        days=abs((datetime.fromisoformat(lost['date'])-datetime.fromisoformat(found['date'])).days)
        if days==0: score+=8; reasons.append('reported on the same day')
        elif days<=2: score+=5; reasons.append('reported within two days')
    except Exception: pass
    return min(100,round(score)), reasons or ['limited matching information']
def agent_matches(lost, rows):
    candidates=[]
    for row in rows:
        if row.get('kind')=='found':
            score,reasons=similarity(lost,row); candidates.append({'row':row,'score':score,'reasons':reasons})
    return sorted(candidates,key=lambda x:x['score'],reverse=True)
def esc(s): return html.escape(str(s or ''))
STYLE='''<style>
:root{--ink:#17243a;--muted:#66758b;--line:#e4eaf2;--blue:#315efb;--bg:#f5f7fb}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 Inter,Segoe UI,Arial,sans-serif}header{background:#111d35;color:white;padding:22px max(calc((100% - 1080px)/2),24px);display:flex;align-items:center;justify-content:space-between}.brand{font-size:18px;font-weight:800}.brand span{color:#9fb4ff}header small{color:#c8d2e7}.wrap{max-width:1080px;margin:32px auto;padding:0 22px}.hero{background:linear-gradient(120deg,#172746,#315efb);color:white;padding:30px;border-radius:20px;margin-bottom:22px}.eyebrow{text-transform:uppercase;letter-spacing:1.6px;font-size:11px;font-weight:800;color:#c9d6ff}h1{font-size:30px;line-height:1.15;margin:8px 0}.hero p{color:#e2e9ff;max-width:650px;margin:8px 0 0}.grid{display:grid;grid-template-columns:1.05fr .95fr;gap:20px}.panel{background:white;border:1px solid var(--line);border-radius:16px;padding:22px;box-shadow:0 8px 25px #1a31500a}h2{font-size:18px;margin:0 0 15px}.sub{color:var(--muted);font-size:13px;margin-top:-10px;margin-bottom:16px}label{display:block;font-weight:650;font-size:13px;margin:11px 0 5px}input,select,textarea{width:100%;border:1px solid #d8e0ec;border-radius:9px;padding:11px 12px;font:inherit;color:var(--ink);background:#fff}textarea{min-height:76px;resize:vertical}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}button,.btn{display:inline-block;border:0;background:var(--blue);color:white;padding:11px 17px;border-radius:9px;font-weight:750;cursor:pointer;text-decoration:none;margin-top:15px}.secondary{background:#edf2ff;color:#294dd0}.muted{color:var(--muted)}.result{border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}.result-top{display:flex;justify-content:space-between;gap:10px;align-items:center}.pill{font-size:11px;font-weight:800;border-radius:30px;padding:4px 9px;background:#edf2ff;color:#3154c8}.score{font-size:20px;font-weight:850;color:#234fda}.bar{height:7px;background:#edf0f6;border-radius:9px;margin:9px 0;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#7a9bff,#315efb)}.reason{font-size:12px;color:#56667e;margin-top:5px}.recommend{background:#f0f7ff;border:1px solid #dceaff;padding:13px;border-radius:11px;margin-top:14px}.statrow{display:flex;gap:10px;margin-top:15px}.stat{flex:1;background:#ffffff18;border:1px solid #ffffff2c;padding:12px;border-radius:11px}.stat b{font-size:21px;display:block}footer{text-align:center;color:#8994a7;font-size:12px;padding:28px}@media(max-width:760px){.grid{grid-template-columns:1fr}.two{grid-template-columns:1fr}header{padding:18px 22px}.hero{padding:23px}h1{font-size:25px}}
</style>'''
def page(body,title='Campus Lost & Found Agent'):
    return f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>{STYLE}</head><body><header><div class="brand">◈ CAMPUS<span>CONNECT</span></div><small>INTELLIGENT LOST &amp; FOUND</small></header><main class="wrap">{body}</main><footer>Campus Lost &amp; Found Intelligent Agent · Explainable matching · Local demo data</footer></body></html>'
def dashboard(rows,notice=''):
    found=sum(r['kind']=='found' for r in rows); lost=sum(r['kind']=='lost' for r in rows)
    body=f'''<section class="hero"><div class="eyebrow">A small agent with a useful mission</div><h1>Lost something?<br>Let the agent look for it.</h1><p>Describe an item once. The agent compares it with found-item reports, ranks possible matches and explains why each result was selected.</p><div class="statrow"><div class="stat"><b>{lost}</b><small>Lost reports</small></div><div class="stat"><b>{found}</b><small>Found reports</small></div><div class="stat"><b>24/7</b><small>Local demo agent</small></div></div></section>{f'<div class="recommend">{esc(notice)}</div>' if notice else ''}<div class="grid"><section class="panel"><h2>◉ Submit an item report</h2><p class="sub">Choose whether you lost an item or found one.</p><form method="post" action="/report"><label>Report type</label><select name="kind"><option value="lost">I lost an item</option><option value="found">I found an item</option></select><label>Item name / short description</label><input name="item" required placeholder="e.g. Black wireless earbuds in case"><div class="two"><div><label>Category</label><select name="category"><option>Electronics</option><option>Wallet</option><option>Keys</option><option>Clothing</option><option>Bottle</option><option>Books</option><option>Accessories</option><option>Other</option></select></div><div><label>Colour</label><input name="color" placeholder="e.g. Black"></div></div><label>Last seen / found location</label><input name="location" required placeholder="e.g. Library, second floor"><label>Date</label><input type="date" name="date" value="{datetime.now().date().isoformat()}" required><label>Extra identifying details</label><textarea name="details" placeholder="Brand, stickers, marks, size or other clues"></textarea><label>Contact email (optional)</label><input name="contact" type="email" placeholder="you@example.com"><button type="submit">Submit report &amp; run agent →</button></form></section><section class="panel"><h2>◎ How the agent reasons</h2><p class="sub">Transparent scoring, not a black-box guess.</p><div class="result"><b>01 · Perceive</b><div class="reason">Reads the item description, category, colour, date and location.</div></div><div class="result"><b>02 · Compare</b><div class="reason">Checks text overlap and matching attributes against every found report.</div></div><div class="result"><b>03 · Rank</b><div class="reason">Calculates a 0–100 match score and sorts candidates from strongest to weakest.</div></div><div class="result"><b>04 · Recommend</b><div class="reason">Explains matching signals and suggests a safe next step.</div></div><div class="recommend"><b>Privacy note</b><div class="reason">This classroom demo stores reports locally in a JSON file. Do not enter sensitive personal information.</div></div></section></div><section class="panel" style="margin-top:20px"><h2>Recent reports</h2><p class="sub">Sample records help demonstrate the agent immediately.</p>'''
    for r in sorted(rows,key=lambda x:x['id'],reverse=True)[:7]:
        body+=f'<div class="result"><div class="result-top"><b>{esc(r["item"])}</b><span class="pill">{esc(r["kind"].upper())}</span></div><div class="reason">{esc(r["category"])} · {esc(r["color"])} · {esc(r["location"])} · {esc(r["date"])}</div></div>'
    return page(body+'</section>')
def results_page(lost,matches):
    body=f'<section class="hero"><div class="eyebrow">Agent analysis complete</div><h1>Here are the closest matches.</h1><p>The agent compared your lost-item report with all available found reports and ranked the candidates using explainable signals.</p></section><section class="panel"><h2>Your lost-item report</h2><b>{esc(lost["item"])}</b><div class="reason">{esc(lost["category"])} · {esc(lost["color"])} · {esc(lost["location"])} · {esc(lost["date"])}</div></section><section class="panel" style="margin-top:18px"><h2>Ranked candidate matches</h2>'
    if not matches: body+='<p class="muted">No found reports are available yet. Add a found-item report and try again.</p>'
    for i,m in enumerate(matches[:5],1):
        r=m['row']; score=m['score']; level='Strong candidate' if score>=65 else 'Possible candidate' if score>=35 else 'Weak candidate'
        body+=f'<div class="result"><div class="result-top"><div><span class="pill">#{i} · {level}</span><h3 style="margin:8px 0 0">{esc(r["item"])}</h3></div><div class="score">{score}%</div></div><div class="bar"><i style="width:{score}%"></i></div><div class="reason">{esc(r["category"])} · {esc(r["color"])} · {esc(r["location"])} · {esc(r["date"])}</div><div class="reason"><b>Why it matched:</b> {esc(", ".join(m["reasons"]))}</div><div class="reason">Extra details: {esc(r.get("details",""))}</div></div>'
    top=matches[0] if matches else None
    advice='Contact the campus lost-and-found desk and quote the report details. Verify a distinctive feature before collecting the item.' if top and top['score']>=35 else 'No convincing match yet. Add more identifying details or check again after new found reports are submitted.'
    return page(body+f'<div class="recommend"><b>Agent recommendation</b><div class="reason">{advice}</div></div><a class="btn secondary" href="/">← Back to dashboard</a></section>')
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        rows=load_data()
        if self.path.startswith('/match/'):
            try:
                rid=int(self.path.rsplit('/',1)[1]); lost=next(r for r in rows if r['id']==rid and r['kind']=='lost'); self.respond(results_page(lost,agent_matches(lost,rows)))
            except Exception: self.respond(page("<section class='panel'><h2>Report not found</h2><a href='/'>Back</a></section>"),404)
        else: self.respond(dashboard(rows))
    def do_POST(self):
        n=int(self.headers.get('Content-Length',0)); form=parse_qs(self.rfile.read(n).decode()); get=lambda k:form.get(k,[''])[0].strip(); kind=get('kind')
        if kind not in ('lost','found') or not get('item') or not get('location') or not get('date'): return self.respond(dashboard(load_data(),'Please complete the required fields and try again.'),400)
        rows=load_data(); rid=max([r['id'] for r in rows],default=0)+1
        record={'id':rid,'kind':kind,'item':get('item'),'category':get('category'),'color':get('color'),'location':get('location'),'date':get('date'),'details':get('details'),'contact':get('contact')}; rows.append(record); save_data(rows)
        if kind=='lost': self.send_response(303); self.send_header('Location',f'/match/{rid}'); self.end_headers()
        else: self.respond(dashboard(rows,'Found-item report saved. It is now available for the agent to compare against lost reports.'))
    def respond(self,content,status=200):
        data=content.encode('utf-8'); self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def log_message(self,*args): pass
if __name__=='__main__':
    load_data(); server=HTTPServer(('127.0.0.1',8000),Handler); print('Campus Lost & Found Agent running at http://127.0.0.1:8000')
    try: server.serve_forever()
    except KeyboardInterrupt: print('\nAgent stopped.'); server.server_close()
