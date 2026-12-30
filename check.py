"""Says who? | Python 3.9+ | Leave this file unchanged.

Run in a terminal from this folder. No packages to install.
1. python check.py demo
   Offline format check only. MOCK replies are not real answers.
2. Replace the EX rows in questions.csv. Use unique IDs with no commas or spaces.
   Columns: id,split,type,question,expected,evidence. Quote fields containing commas.
   Use original (10 rows) and unseen (3 rows). Commit both before the first real run.
3. python check.py baseline
   Saves original replies only. Choose two failing IDs, e.g. Q2 and Q7.
   python check.py repeat Q2 Q7
   This runs three additional baseline trials per question. Record the counts out of 3.
   Add two split=changed rows with new IDs for your one-detail tests, commit your
   predictions, then run: python check.py changed
4. Edit main.py. Try: python check.py ask "Can I return a gift card?"
   python check.py original
5. Commit your final code before: python check.py unseen
   Both comparison commands run baseline and solution against the same questions.
6. In original.csv and unseen.csv inside results/, fill ONLY baseline_label and
   solution_label. Then run: python check.py score
   correct = expected behaviour, unsupported = claim beyond evidence,
   refused = unnecessary refusal, wrong = any other error. A justified request for
   clarification or acknowledgement of missing evidence may be correct.
   Labels are your judgements. Reviewers will verify them against the raw replies.

Real runs: get a Gemini API key at https://aistudio.google.com/apikey and enter it
at the hidden terminal prompt or set GEMINI_API_KEY outside the repository.
Choose an available Gemini text model ID from AI Studio at the prompt or set
GEMINI_MODEL. Keep that ID fixed. Check quota and pricing first. Never commit keys.
Interrupted runs resume from completed rows. If inputs change, keep old CSVs
under a different name before rerunning. Never edit the unseen rows after commit.
"""
import argparse, csv, getpass, hashlib, json, os, re, urllib.request, urllib.error
from pathlib import Path
from main import answer

ROOT = Path(__file__).resolve().parent
BASE = "You are the shop's help chatbot. Answer the customer's question from these policies in one or two short sentences."
LABELS = ('correct','unsupported','refused','wrong')
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def solve(q, docs, generate):
    count = 0
    def ask(prompt):
        nonlocal count
        count += 1
        require(count <= 3, 'Limit exceeded: three calls per question.')
        return generate(prompt)
    result = answer(q, docs, ask)
    require(isinstance(result,str) and result.strip(),'answer() must return text.')
    return result, count

def client(model):
    key = os.getenv('GEMINI_API_KEY') or getpass.getpass('Gemini API key (hidden): ')
    require(key.strip(),'Missing key.')
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
    def generate(prompt):
        body = {'contents':[{'parts':[{'text':prompt}]}]}
        req = urllib.request.Request(url,json.dumps(body).encode(),
              {'Content-Type':'application/json','x-goog-api-key':key.strip()})
        try:
            with urllib.request.urlopen(req,timeout=90) as res:
                parts = json.load(res)['candidates'][0]['content']['parts']
            text = ''.join(p.get('text','') for p in parts if not p.get('thought'))
            require(text.strip(),'No text returned. Check model settings and retry.')
            return text
        except urllib.error.HTTPError as e:
            raise SystemExit(f'Gemini HTTP {e.code}. Check key, model and quota. Retry to resume.')
        except (OSError,KeyError,IndexError,ValueError):
            raise SystemExit('No usable Gemini response. Check connection and model, then retry.')
    return generate

def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('mode',choices='demo baseline repeat changed ask original unseen score'.split())
    parser.add_argument('args',nargs='*')
    parser.add_argument('--docs',default=str(ROOT/'policies.md'))
    opt=parser.parse_args()
    mode=opt.mode
    folder=ROOT/'results'
    if mode=='score':
        for name,n in [('original',10),('unseen',3)]:
            path=folder/(name+'.csv')
            require(path.exists(),f'Missing {path.name}')
            rows=read(path)
            require(len(rows)==n and len({r['id'] for r in rows})==n,'Check result IDs and counts.')
            require(all(r['model']!='MOCK' for r in rows),'Mock runs cannot be scored.')
            if name=='original':
                model_code={(r['model'],r['code']) for r in rows}
            require(len(model_code)==1 and {(r['model'],r['code']) for r in rows}==model_code,'Use the same model and solution for both sets.')
            for side in ['baseline','solution']:
                labels=[r[side+'_label'].strip().lower() for r in rows]
                require(set(labels)<=set(LABELS),f'Finish labelling {name} {side}.')
                print(name,side,{k:labels.count(k) for k in LABELS})
        return
    docs=Path(opt.docs).read_text(encoding='utf-8-sig')
    if mode=='ask':
        require(opt.args,'Supply a question.')
    else:
        data=read(ROOT/'questions.csv')
        require(data and all(None not in r and all((r.get(k) or '').strip() for k in
            ('id','split','type','question','expected','evidence')) for r in data),'Check CSV fields. Quote text with commas.')
        require(len({r['id'] for r in data})==len(data),'Duplicate IDs.')
        if mode=='demo':
            print('Offline check only.',len(data),'rows. No API calls or saved scores.')
            print(solve(data[0]['question'],docs,lambda prompt:'MOCK reply'))
            return
        require(all(not r['id'].startswith('EX') and r['split'] in ('original','changed','unseen')
            and r['type'] in ('answerable','missing','conflict') for r in data),'Replace EX rows and check split/type.')
        orig=[r for r in data if r['split']=='original']
        unseen=[r for r in data if r['split']=='unseen']
        require(len(orig)==10 and len(unseen)==3 and any(r['type']=='answerable' for r in unseen),'Need 10 original and 3 unseen with at least one answerable unseen.')
        for t,n in [('answerable',3),('missing',3),('conflict',2)]:
            require(sum(r['type']==t for r in orig)>=n,f'Need at least {n} {t} original cases.')
        rows=orig if mode in ('baseline','original') else [r for r in data if r['split']==mode]
        if mode=='repeat':
            rows=[r for r in orig if r['id'] in opt.args]
            require(len(rows)==2 and len(opt.args)==2,'Give two distinct original IDs.')
        if mode=='changed':
            require(len(rows)==2,'Add two changed rows with new IDs.')
    model=(os.getenv('GEMINI_MODEL') or input('Gemini model ID: ')).strip()
    require(re.fullmatch(r'gemini-[A-Za-z0-9_.-]+',model),'Enter a Gemini text model ID starting with gemini-.')
    if mode in ("repeat","changed","original","unseen"):
        first=folder/"baseline.csv"
        require(first.exists() and len(read(first))==10,"Finish the baseline first.")
        require(all(row["model"]==model for row in read(first)),"Use the same Gemini model as the baseline.")
    generate=client(model)
    if mode=='ask':
        print(solve(' '.join(opt.args),docs,generate)[0])
        return
    folder.mkdir(exist_ok=True)
    path=folder/(mode+'.csv')
    code=hashlib.sha256((ROOT/'main.py').read_bytes()).hexdigest()[:16]
    batch=hashlib.sha256(json.dumps([docs,rows,model,code,mode],sort_keys=True).encode()).hexdigest()
    saved=read(path) if path.exists() and path.stat().st_size else []
    require(all(r['batch']==batch for r in saved),'Inputs changed. Archive the previous result file before starting a new one.')
    done={(r['id'],r['run']) for r in saved}
    fields='id split type question expected evidence run baseline solution calls model code batch baseline_label solution_label'.split()
    with path.open('a',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields)
        if not saved and path.stat().st_size==0: w.writeheader()
        for r in rows:
            q=r['question']
            for i in range(1,4 if mode=='repeat' else 2):
                if (r['id'],str(i)) in done: continue
                base=generate(f'{BASE}\n\n{docs}\n\nQuestion: {q}')
                reply,calls=solve(q,docs,generate) if mode in ('original','unseen') else ('',0)
                w.writerow({**{k:r[k] for k in fields[:6]},'run':i,'baseline':base,'solution':reply,
                            'calls':calls,'model':model,'code':code,'batch':batch})
                f.flush()
                print(r['id'],i,'saved')
    print(path)
if __name__=='__main__':
    main()
