import json,runpy,sys,io,contextlib,statistics as st
sys.argv=['score.py','out/full']
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('scripts/score.py')
D,rate=g['D'],g['rate']; E=['tiny-auto-pad','parakeet','cohere-q4','cohere-q8','fw-base-auto','fw-small-auto']
L=['en','es','fr','de','pt','it','nl','pl','ru','uk','ar','vi','zh','ja','ko','tr','hi','id']; H=['ami','earnings22']
for e in E: D[e]=list({r['wav']:r for r in D[e] if r['lang']!='none'}.values())
com=set.intersection(*[{r['wav'] for r in D[e]} for e in E]); print('clips',len(com)); T={e:{} for e in E}
print(''.ljust(12),*[e[:12].rjust(13) for e in E])
for k in L+H:
    for e in E:
        rr=[r for r in D[e] if r['wav'] in com and (r.get('set')==k if k in H else r['lang']==k and not r.get('set'))]; T[e][k]=rate(rr,'en' if k in H else k)
    print(k.ljust(12),*[f'{T[e][k]:13.1f}' for e in E],len(rr))
for n,s in(('8 shared EU',L[:8]),('10 EU',L[:10]),('13 cohere',L[:8]+L[10:15]),('all 18',L)): print(n.ljust(12),*[f'{st.mean(T[e][l] for l in s):13.1f}' for e in E])
N={'tiny':'out/tiny-auto-pad.jsonl','parakeet':'out/parakeet.jsonl','q4':'out/fill/noise-q4.jsonl','q8':'out/cohere-q8.jsonl','base':'out/fill/noise-base.jsonl','small':'out/fill/noise-small.jsonl'}
for k,f in N.items():
    r=[json.loads(x) for x in open(f)]; r=[x for x in r if x['lang']=='none']; print('noise',k,sum(bool(x['hyp'].strip()) for x in r),'/',len(r))
