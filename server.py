import json,os,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
ROOT=Path(__file__).parent; STATE=Path(os.getenv('STATE_FILE') or str(ROOT/'data'/'state.json')); SEED=ROOT/'data'/'seed.json'
def read_state():
 if not STATE.exists(): STATE.parent.mkdir(parents=True,exist_ok=True); STATE.write_text(SEED.read_text())
 return json.loads(STATE.read_text())
def fallback(q,s,history=None):
 history=history or []; ql=q.lower()
 if any(z in ql for z in ['gender','demographic','age group','profit','revenue','causal lift','incremental lift','why did attendees','why people registered']): return "I can't answer that from this workbook: it has no gender, demographic, profit, causal-lift, or randomized-holdout fields. I can compare observed campaign cost and verified admissions, but association does not establish cause."
 if history and any(z in ql for z in ['why','that','it','more','explain']):
  prev=next((x.get('content','') for x in reversed(history) if x.get('role')=='assistant'),'')
  prevq=next((x.get('content','') for x in reversed(history) if x.get('role')=='user'),'')
  if prev: return f"Following up on ‘{prevq}’: {prev[:900]}\n\nFor a task, use the confirmation button below; nothing is added until you approve it."
 cs=s['campaigns']; totals={k:sum(x[k] for x in cs) for k in ['sessions','registrations','attendees','spend']}; totals['plannedBudget']=sum(x.get('budget',0) for x in cs); low=min(cs,key=lambda x:x['spend']/max(1,x['attendees'])); high=max(cs,key=lambda x:x['spend']/max(1,x['attendees']))
 if 'campaign' in ql and 'cost' not in ql and any(k in ql for k in ['registration','attendee','session']) and any(k in ql for k in ['most','highest','top','rank','best']):
  key='registrations' if 'registration' in ql else ('sessions' if 'session' in ql else 'attendees'); rank=sorted(cs,key=lambda x:x[key],reverse=True); return f"Campaigns ranked by {key}:\n"+'\n'.join(f"{i+1}. {x['name']}: {x[key]:,}" for i,x in enumerate(rank))+('\nAdmissions are distinct verified people; the 145 unattributed admissions are shown separately.' if key=='attendees' else '')
 if 'campaign' in ql and any(k in ql for k in ['perform','best','prioriti']) and not any(k in ql for k in ['cost','registration','attendee','session']): return "‘Best’ depends on the outcome. I can rank campaigns by cost per verified attendee, registrations, or unique admissions. Which should I optimize for?"
 if 'cost' in ql or 'best campaign' in ql:
  ranked=sorted([x for x in cs if x['spend'] and x['attendees']],key=lambda x:x['spend']/x['attendees']); return 'Cost per unique verified attendee (observed spend ÷ unique admissions):\n'+'\n'.join(f"{i+1}. {x['name']}: ₹{x['spend']/x['attendees']:.2f} ({x['attendees']} attendees; ₹{x['spend']:,} spend)" for i,x in enumerate(ranked))+ '\nThese are associations in the source data, not causal lift. Unattributed admissions are excluded because they have no spend record.'
 if 'bottleneck' in ql or 'funnel' in ql:
  rate=totals['registrations']/max(1,totals['sessions']); return f"The observable session-to-registration rate is {rate:.1%} ({totals['registrations']:,} ÷ {totals['sessions']:,}). {totals['sessions']-totals['registrations']:,} sessions did not map to a registration. This flags a place to investigate; the workbook does not contain page-level UX or reason-for-dropoff data, so it cannot explain the cause."
 if any(k in ql for k in ['scale','recommend','what should','next']):
  paid=[x for x in cs if x['spend'] and x['attendees']];low=min(paid,key=lambda x:x['spend']/x['attendees']);high=max(paid,key=lambda x:x['spend']/x['attendees']); return f"Prioritize a controlled test in {low['name']}: it has the lowest observed cost per unique attendee (₹{low['spend']/low['attendees']:.2f}, {low['attendees']} verified attendees). Protect a holdout and compare incremental cost before scaling. Review {high['name']} (₹{high['spend']/high['attendees']:.2f}/attendee) before adding budget. Attribution is observational; do not call this causal."
 if any(k in ql for k in ['target','goal','budget','overall','total','how many','verified admission','verified attendee count','registration count']):
  t=s['targets'];return f"Current dashboard totals: {totals['sessions']:,} landing sessions, {totals['registrations']:,} registrations, {totals['attendees']:,} unique verified attendees, and ₹{totals['spend']:,} source spend. Current planned campaign budget is ₹{totals['plannedBudget']:,}. Revised workbook goals: {t['registrationGoal']:,} registrations, {t['attendeeGoal']:,} unique visitors, ₹{t['budget']:,} marketing budget. These records describe a fictional 2025 event; dashboard edits persist as working scenarios, while the original source workbook remains unchanged."
 return "I can't answer that from the available workbook. It has campaign-level reach, sessions, registrations, spend, registration records, and verified admissions; it does not provide causal lift, attendee demographics, profit, or a randomized holdout. Ask about campaign comparisons, funnel math, target progress, or budget instead."
class H(BaseHTTPRequestHandler):
 def sendj(self,obj,code=200):
  b=json.dumps(obj).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Access-Control-Allow-Origin','*');self.end_headers();self.wfile.write(b)
 def do_OPTIONS(self):self.send_response(204);self.send_header('Access-Control-Allow-Headers','Content-Type');self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS');self.end_headers()
 def do_GET(self):
  if self.path=='/api/state':self.sendj(read_state());return
  p=ROOT/'app'/'index.html';b=p.read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0)) or 0))
  if self.path=='/api/state':STATE.write_text(json.dumps(data,indent=2));self.sendj({'ok':True});return
  if self.path=='/api/chat':
   q=data.get('question','');s=data.get('state') or read_state(); key=os.getenv('OPENAI_API_KEY') or os.getenv('GEMINI_API_KEY')
   try:
    if key and os.getenv('GEMINI_API_KEY'):
     model=os.getenv('GEMINI_MODEL','gemini-2.0-flash');url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}";payload={'contents':[{'parts':[{'text':'Answer the user using only current dashboard data and label assumptions. Explain missing evidence honestly.\nDATA: '+json.dumps(s)+'\nHISTORY: '+json.dumps(data.get('history',[]))+'\nQUESTION: '+q}]}]};req=urllib.request.Request(url,json.dumps(payload).encode(),{'Content-Type':'application/json'});out=json.loads(urllib.request.urlopen(req,timeout=30).read());answer=out['candidates'][0]['content']['parts'][0]['text']
    elif key:
     url=os.getenv('OPENAI_BASE_URL','https://api.openai.com/v1').rstrip('/')+'/chat/completions';model=os.getenv('OPENAI_MODEL','gpt-4o-mini');payload={'model':model,'messages':[{'role':'system','content':'Answer strictly from current dashboard JSON; distinguish facts and assumptions, show calculations, admit missing data, and use conversation history to answer follow-ups.'}]+data.get('history',[])+[{'role':'user','content':'CURRENT DATA: '+json.dumps(s)+'\nQUESTION: '+q}],'temperature':0.2};req=urllib.request.Request(url,json.dumps(payload).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+key});out=json.loads(urllib.request.urlopen(req,timeout=30).read());answer=out['choices'][0]['message']['content']
    else: answer=fallback(q,s,data.get('history',[]))
    self.sendj({'answer':answer,'mode':'llm' if key else 'fallback'})
   except Exception as e:self.sendj({'answer':fallback(q,s,data.get('history',[]))+'\n\nConfigured model call failed ('+type(e).__name__+'); this response uses the transparent dataset-grounded fallback.','mode':'fallback'})
  else:self.sendj({'error':'not found'},404)
 def log_message(self,*a):pass
if __name__=='__main__':
 port=int(os.getenv('PORT','8000'));print(f'RISA Growth Command Center: http://localhost:{port}');HTTPServer((os.getenv('BIND_HOST','127.0.0.1'),port),H).serve_forever()
