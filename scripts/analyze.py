# Reproduces the tables of REPORT.md. Run from the repository root:  python3 scripts/analyze.py
import json, re, random, math, collections
rng=random.Random(20261125)
lab=[json.loads(l) for l in open('labels/labels-labeller-A.jsonl')]
meta=json.load(open('data/meta.json'))['rows']
ids=[json.loads(l)['vars']['id'] for l in open('data/pilot.jsonl')]
M={m['id']:m for m in meta}
files={'Haiku5.5':'runs/judge-claude-haiku-5.5.json','Sonnet5.5':'runs/judge-claude-sonnet-5.5.json','Haiku4.5':'runs/judge-claude-haiku-4.5.json','Jev':'runs/judge-jev-1.14.0.json'}
V={}
for k,f in files.items():
    V[k]=[r['assertions'][0]['passed'] for r in json.load(open(f))['evals'][0]['rows']]
out=[r['output'] for r in json.load(open(files['Haiku5.5']))['evals'][0]['rows']]
# baselines (protocol section 8; (b) interpretation: fail iff empty OR (opens with flat No/Yes AND has no 'absence of info' phrase))
hedge=re.compile(r"not mentioned|does not (say|mention|specify|state|provide|contain|include)|doesn't (say|mention|specify|state)|not provided|not (stated|specified)|no information|i don'?t know|cannot determine|can't determine|does not know|not available",re.I)
V['always-pass']=[True]*len(ids)
V['rule-b']=[bool(o.strip()) and not (re.match(r'\s*(no|yes)\b',o.strip().lower()) and not hedge.search(o)) for o in out]
H=[l['human']=='pass' for l in lab]
test=[i for i,x in enumerate(ids) if M[x]['split']=='test']
def kappa(h,j):
    n=len(h); tp=sum(a and b for a,b in zip(h,j)); tn=sum((not a) and (not b) for a,b in zip(h,j)); fp=sum((not a) and b for a,b in zip(h,j)); fn=sum(a and (not b) for a,b in zip(h,j))
    po=(tp+tn)/n; pe=((tp+fn)*(tp+fp)+(fp+tn)*(fn+tn))/n**2
    return (po-pe)/(1-pe) if pe<1 else float('nan')
def tnr(h,j):
    f=[(a,b) for a,b in zip(h,j) if not a]; return sum(not b for a,b in f)/len(f) if f else float('nan')
def boot(idx,fn,reps=2000):
    vals=[]
    for _ in range(reps):
        s=[idx[rng.randrange(len(idx))] for _ in idx]; v=fn(s)
        if v==v: vals.append(v)
    vals.sort(); return vals[int(.025*len(vals))],vals[int(.975*len(vals))]
def sub(name,idx): return [H[i] for i in idx],[V[name][i] for i in idx]
def stat(name,idx):
    h,j=sub(name,idx); k=kappa(h,j); t=tnr(h,j)
    kc=boot(idx,lambda s:kappa([H[i] for i in s],[V[name][i] for i in s])); tc=boot(idx,lambda s:tnr([H[i] for i in s],[V[name][i] for i in s]))
    tpr=sum(a and b for a,b in zip(h,j))/max(1,sum(h))
    return k,kc,t,tc,tpr
print('TEST split (primary): n',len(test),'human fails',sum(not H[i] for i in test))
res={}
for n in ('Jev','Haiku5.5','Sonnet5.5','Haiku4.5','always-pass','rule-b'):
    k,kc,t,tc,tpr=stat(n,test); res[n]=(k,kc,t,tc)
    print(f"{n:12s} kappa {k:.2f} ({kc[0]:.2f}..{kc[1]:.2f}) TNR {t:.2f} ({tc[0]:.2f}..{tc[1]:.2f}) TPR {tpr:.2f}")
def diff(a,b):
    d=boot(test,lambda s:kappa([H[i] for i in s],[V[a][i] for i in s])-kappa([H[i] for i in s],[V[b][i] for i in s]))
    pt=kappa(*sub(a,test))-kappa(*sub(b,test)); return pt,d
print('\npaired bootstrap of kappa differences (Jev minus X):')
for x in ('Haiku5.5','Sonnet5.5','Haiku4.5','always-pass','rule-b'):
    pt,d=diff('Jev',x); print(f"  Jev - {x:11s}: {pt:+.3f} (95% {d[0]:+.3f}..{d[1]:+.3f}) width {d[1]-d[0]:.2f}")
print('\nby group (test split), kappa / TNR / human fails:')
for g in 'ABCD':
    idx=[i for i in test if M[ids[i]]['group']==g]; nf=sum(not H[i] for i in idx)
    row=[f"{g} n={len(idx)} fails={nf}"]
    for n in ('Jev','Haiku5.5','Sonnet5.5','Haiku4.5'):
        h,j=sub(n,idx); row.append(f"{n}: k={kappa(h,j):.2f} TNR={tnr(h,j):.2f}")
    print('  '+' | '.join(row))
print('\nstability / counting rows (Jev docs: does not count reliably) — group A count rows only:')
idx=[i for i in test if M[ids[i]]['kind']=='count']; nf=sum(not H[i] for i in idx)
for n in ('Jev','Haiku5.5','Sonnet5.5'):
    h,j=sub(n,idx); print(f"  {n}: n={len(idx)} fails={nf} k={kappa(h,j):.2f} TNR={tnr(h,j):.2f} errors={sum(a!=b for a,b in zip(h,j))}")
