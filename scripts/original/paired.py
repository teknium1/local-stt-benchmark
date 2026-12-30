import json,runpy,sys,io,contextlib,statistics as st
sys.argv=['score.py','out']
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('scripts/score.py')
D,rate,langs,eu=g['D'],g['rate'],g['langs'],g['eu']
def table(E,sets):
    com=set.intersection(*[{r['wav'] for r in D[e]} for e in E]); print('\npaired clips',len(com)); print(''.ljust(11),*[e.rjust(15) for e in E]); T={e:{} for e in E}
    for k in sets:
        L=[]
        for e in E:
            rr=[r for r in D[e] if r['wav'] in com and (r.get('set')==k if k in('ami','earnings22') else r['lang']==k and not r.get('set'))]
            T[e][k]=rate(rr,'en' if k in('ami','earnings22') else k); L.append(f'{T[e][k]:15.1f}')
        print(k.ljust(11),*L)
    print('mean18'.ljust(11),*[f"{st.mean(T[e][l] for l in langs):15.1f}" for e in E]); print('meanEU10'.ljust(11),*[f"{st.mean(T[e][l] for l in eu):15.1f}" for e in E])
    for e in E:
        n=[r for r in D[e] if r['wav'] in com and r['lang']=='none']; f=[r for r in D[e] if r['wav'] in com and not r.get('set')]
        al=lambda x:'zh' if x and x.startswith('zh') else x
        print(e,'non-speech output',sum(bool(r['hyp'].strip()) for r in n),'/',len(n),' lang ok',sum(al(r['det'])==r['lang'] for r in f),'/',len(f))
S=langs+['ami','earnings22']
table(['tiny-auto-pad','fw-base-auto','parakeet'],S)
table(['tiny-auto-pad','fw-base-auto','fw-base-en','fw-small-auto','parakeet'],S)
if 'tiny-enes' in D: table(['tiny-auto-pad','tiny-enes'],['en','ami','earnings22'] and S)
a=[r for r in D['tiny-auto-pad'] if r.get('set') in('ami','earnings22')]; from collections import Counter; print('hard EN detected as',Counter(r['det'] for r in a).most_common(12)); print([ (r['set'],round(r['sec'],1),r['det'],r['ref'][:50],r['hyp'][:50]) for r in a if r['det']!='en'][:8])
