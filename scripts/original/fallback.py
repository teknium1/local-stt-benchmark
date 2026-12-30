import os,json; os.sched_setaffinity(0,{16,17})
import numpy as np,soundfile as sf,tasr,jiwer
from whisper_normalizer.english import EnglishTextNormalizer
N=EnglishTextNormalizer(); PK=json.load(open(tasr.M/'langs.json')); lid=tasr.Lid(1)
skip=('zh-Hant','sr_latn','hi-Deva','mr-Deva','ja-Hira','ja-Kana','uz-Latin-Russian','uz-Cyrl'); C=','.join(l for l in PK if not l.startswith('ar-') and l not in skip)
c={}
memo={}
def tx(a,l):
    k=(id(a),l)
    if k not in memo: memo[k]=_tx(a,l)
    return memo[k]
def _tx(a,l):
    p='en-ru-uk' if l=='en' else PK[l][0]
    if p not in c:c[p]=tasr.Asr(p,1)
    return c[p](a,l)
al=lambda x:'zh' if x and x.startswith('zh') else x
hard=[r for r in json.load(open('data/hard/manifest.json'))]; fl=json.load(open('data/fleurs/manifest.json')); s={}; F=[]
for r in fl:
    s[r['lang']]=s.get(r['lang'],0)+1
    if s[r['lang']]<=20:F.append(r)
z=np.zeros(8000,'f4'); P=[]
for r in hard+F:
    a=np.concatenate([z,sf.read(r['wav'],dtype='float32')[0],z]); l,p=lid(a,C); P.append((r,a,l,p))
print('misdetected (true, det, p):',[(r['lang'],l,round(p,2)) for r,a,l,p in P if al(l)!=r['lang']])
hs=lambda f:100*jiwer.wer([N(r['ref']) for r,*_ in P if r.get('set')],[N(f(a,l,p)) for r,a,l,p in P if r.get('set')])
print('conversational EN WER: auto',round(hs(lambda a,l,p:tx(a,l) if l else ''),1))
for th in(.5,.7,.8,.9):
    f=lambda a,l,p:tx(a,l) if l and p>=th else tx(a,'en')
    bad=sum(1 for r,a,l,p in P if not r.get('set') and r['lang']!='en' and al(l)==r['lang'] and p<th)
    print('fallback to user lang below p',th,'WER',round(hs(f),1),'| other-language clips wrongly pulled to en:',bad,'/',sum(1 for r,*_ in P if not r.get('set') and r['lang']!='en'))
print('+retry when empty',round(hs(lambda a,l,p:(tx(a,l) if l else '') or tx(a,'en')),1)); print('always en',round(hs(lambda a,l,p:tx(a,'en')),1))
