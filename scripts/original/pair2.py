import json,runpy,sys,io,contextlib,statistics as st
sys.argv=['score.py','out']
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('scripts/score.py')
D,rate=g['D'],g['rate']; L13=['en','es','fr','de','pt','it','nl','pl','ar','vi','zh','ja','ko']; UN=['ru','uk','tr','hi','id']; H=['ami','earnings22']
def table(E):
    com=set.intersection(*[{r['wav'] for r in D[e]} for e in E]); print('clips',len(com)); print(''.ljust(11),*[e.rjust(14) for e in E]); T={e:{} for e in E}
    for k in L13+UN+H:
        o=[]
        for e in E:
            rr=[r for r in D[e] if r['wav'] in com and (r.get('set')==k if k in H else r['lang']==k and not r.get('set'))]
            T[e][k]=rate(rr,'en' if k in H else k); o.append(f'{T[e][k]:14.1f}')
        print(k.ljust(11),*o)
    for n,s in(('mean13',L13),('mean unsup5',UN),('mean all18',L13+UN)): print(n.ljust(11),*[f'{st.mean(T[e][l] for l in s):14.1f}' for e in E])
table(['cohere-q8','cohere-q4','tiny-auto-pad','fw-base-auto','parakeet'])
n=[r for r in D['cohere-q8'] if r['lang']=='none']; print('noise output',[(r['wav'].split('/')[-1],r['hyp'][:40]) for r in n if r['hyp'].strip()],len(n))
print('trunc',sum(r['det']=='TRUNC' for r in D['cohere-q8']),'empty',sum(not r['hyp'].strip() for r in D['cohere-q8'] if r['lang']!='none'))
for l in UN: print([ (l,r['hyp'][:70]) for r in D['cohere-q8'] if r['lang']==l][:2])
import glob
for f in sorted(glob.glob('out/time-*-c*.jsonl')):
    r=[json.loads(x) for x in open(f)]
    if r: print(f, 'x realtime, 1 thread', round(sum(x['sec'] for x in r)/sum(x['cpu'] for x in r),1),'median s/clip',round(st.median(x['dt'] for x in r),2))
