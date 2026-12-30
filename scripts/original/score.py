import json, sys, unicodedata, pathlib, statistics as st
import jiwer, opencc
from whisper_normalizer.english import EnglishTextNormalizer
EN = EnglishTextNormalizer()
T2S = opencc.OpenCC('t2s')
O = pathlib.Path(sys.argv[1])
CJK = {'zh', 'ja', 'ko'}


def norm(t, l):
    if l == 'en':
        return EN(t)
    t = unicodedata.normalize('NFKC', t).lower()
    if l == 'zh':
        t = T2S.convert(t)
    t = ''.join(' ' if unicodedata.category(c)[0] in 'PS' else c for c in t)   # keep combining marks (Hindi, Arabic)
    if l == 'ar':
        t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = ' '.join(t.split())
    return t.replace(' ', '') if l in CJK else t


def rate(rows, l):
    p = [(norm(r['ref'], l), norm(r['hyp'], l)) for r in rows]
    p = [(a, b) for a, b in p if a]
    f = jiwer.cer if l in CJK else jiwer.wer
    return 100 * f([a for a, _ in p], [b for _, b in p])


D = {}
for p in sorted(O.glob('*.jsonl')):
    D[p.stem] = [json.loads(x) for x in open(p)]
langs = ['en', 'es', 'fr', 'de', 'pt', 'it', 'nl', 'pl', 'ru', 'uk', 'tr', 'ar', 'hi', 'id', 'vi', 'zh', 'ja', 'ko']
E = [e for e in D if not e.startswith('time-')]
print('ERROR % (WER; CER for zh/ja/ko)'); print('set'.ljust(12), *[e.replace('tiny-auto', 'ta')[:13].rjust(14) for e in E])
tab = {e: {} for e in E}
for k in langs + ['ami', 'earnings22']:
    line = []
    for e in E:
        rr = [r for r in D[e] if (r.get('set') == k if k in ('ami', 'earnings22') else r['lang'] == k and not r.get('set'))]
        v = rate(rr, 'en' if k in ('ami', 'earnings22') else k) if rr else float('nan')
        tab[e][k] = v; line.append(f'{v:14.1f}')
    print(k.ljust(12), *line)
print('mean18'.ljust(12), *[f'{st.mean(tab[e][l] for l in langs):14.1f}' for e in E])
eu = ['en', 'es', 'fr', 'de', 'pt', 'it', 'nl', 'pl', 'ru', 'uk']
print('mean EU10'.ljust(12), *[f'{st.mean(tab[e][l] for l in eu):14.1f}' for e in E])
print('\nNON-SPEECH clips with any output; EMPTY output on real speech')
for e in E:
    n = [r for r in D[e] if r['lang'] == 'none']; s = [r for r in D[e] if r['lang'] != 'none']
    print(e.ljust(24), f"{sum(bool(r['hyp'].strip()) for r in n)}/{len(n)}", f"{sum(not r['hyp'].strip() for r in s)}/{len(s)}")
print('\nLANGUAGE DETECTION correct (FLEURS)')
al = {'zh-Hans': 'zh', 'zh-Hant': 'zh'}
for e in E:
    f = [r for r in D[e] if not r.get('set') and r['det']]
    if not f or 'oracle' in e or e.endswith('-en'): continue
    w = [(r['lang'], r['det']) for r in f if al.get(r['det'], r['det']) != r['lang']]
    c = {}
    for x in w: c[x] = c.get(x, 0) + 1
    sh = [r for r in f if r['sec'] < 7]
    print(e, f"{len(f)-len(w)}/{len(f)}  short<7s {sum(al.get(r['det'], r['det'])==r['lang'] for r in sh)}/{len(sh)}", sorted(c.items(), key=lambda x: -x[1])[:12])
print('\nTIMING')
for e in D:
    if e.startswith('time-'):
        r = [x for x in D[e]][3:]
        print(e, f"x realtime {sum(x['sec'] for x in r)/sum(x['dt'] for x in r):.1f}  median/clip {1000*st.median(x['dt'] for x in r):.0f} ms  p95 {1000*sorted(x['dt'] for x in r)[int(.95*len(r))]:.0f} ms  median clip {st.median(x['sec'] for x in r):.1f}s")
