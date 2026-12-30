"""Recompute every published number from the raw files in results/ and write results/summary.json.

    python scripts/score.py [RESULTS_DIR]
"""
import json
import pathlib
import re
import statistics as st
import sys
import unicodedata

import jiwer
import opencc
from common import ROOT, read
from whisper_normalizer.english import EnglishTextNormalizer

O = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'results'
EN = EnglishTextNormalizer()
T2S = opencc.OpenCC('t2s')
CJK = {'zh', 'ja', 'ko'}
ENGINES = ['tiny-auto-pad', 'cohere-q4', 'cohere-q8', 'parakeet', 'fw-small-auto', 'fw-base-auto']
LANGS = ['en', 'es', 'fr', 'de', 'pt', 'it', 'nl', 'pl', 'ru', 'uk', 'ar', 'vi', 'zh', 'ja', 'ko', 'tr', 'hi', 'id']
GROUPS = {'european_8': LANGS[:8], 'russian_ukrainian': LANGS[8:10], 'ar_vi_zh_ja_ko': LANGS[10:15],
          'tr_hi_id': LANGS[15:], 'cohere_13': LANGS[:8] + LANGS[10:15], 'all_18': LANGS}
SUPPORTED = {'parakeet': LANGS[:10], 'cohere-q4': LANGS[:8] + LANGS[10:15], 'cohere-q8': LANGS[:8] + LANGS[10:15]}
JARGON = {'tiny-auto-pad': 'tiny-en-ru-uk', 'cohere-q4': 'cohere-q4', 'cohere-q8': 'cohere-q8', 'parakeet': 'parakeet',
          'fw-small-auto': 'fw-small', 'fw-base-auto': 'fw-base'}


# norm() and rate() are unchanged from scripts/original/score.py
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


REF = {r['id']: r for s in ('fleurs', 'ami', 'earnings22', 'noise', 'jargon') for r in read(ROOT / f'data/{s}.jsonl')}


def load(p):
    return [dict(REF[r['id']], **r) for r in read(O / p)]


def main():
    D = {e: {r['id']: r for r in load(f'accuracy/{e}.jsonl')} for e in ENGINES}
    common = set.intersection(*[set(d) for d in D.values()])
    al = lambda x: 'zh' if x and x.startswith('zh') else x
    out = dict(clips_common=len(common), engines={})
    for e in ENGINES:
        s = out['engines'][e] = {}
        T = {}
        for k in LANGS + ['ami', 'earnings22']:
            rr = [r for i, r in sorted(D[e].items()) if i in common and (r.get('set') == k if k in ('ami', 'earnings22')
                                                                       else r['lang'] == k and not r.get('set'))]
            assert len(rr) == 20, (e, k, len(rr))
            T[k] = rate(rr, 'en' if k in ('ami', 'earnings22') else k)
        s['error_rate'] = {k: round(v, 4) for k, v in T.items()}
        s['error_rate_mean'] = {g: round(st.mean(T[l] for l in ls), 4) for g, ls in GROUPS.items()}
        s['supported_languages_tested'] = SUPPORTED.get(e, LANGS)
        j = load(f'jargon/{JARGON[e]}.jsonl')
        assert len(j) == 36
        s['jargon_wer'] = round(rate(j, 'en'), 4)
        n = load(f'noise/{e}.jsonl')
        assert len(n) == 50
        s['noise_clips_with_text'] = {r['id']: r['hyp'] for r in n if r['hyp'].strip()}
        s['empty_on_speech'] = sum(not r['hyp'].strip() for i, r in D[e].items() if i in common)
        if e.startswith('cohere'):
            s['hit_output_limit'] = sorted(i for i, r in D[e].items() if i in common and r['det'] == 'TRUNC')
        t = [load(f'timing/{p.name}') for p in sorted((O / 'timing').glob(f'{e}-run*.jsonl'))]
        a = [r for x in t for r in x]
        s['speed'] = dict(runs=len(t), clips_per_run=len(t[0]),
                          times_real_time_cpu=round(sum(r['sec'] for r in a) / sum(r['cpu'] for r in a), 2),
                          per_run=[round(sum(r['sec'] for r in x) / sum(r['cpu'] for r in x), 2) for x in t],
                          median_wait_s=round(st.median(r['dt'] for r in a), 3),
                          median_clip_s=round(st.median(r['sec'] for r in t[0]), 2))
        m = [int(x) for x in re.findall(rf"^{e} .*'VmHWM': (\d+)", (O / 'memory/log.txt').read_text(), re.M)]
        s['peak_memory_mb'] = max(m)
    det = lambda e: [r for r in D[e].values() if not r.get('set')]
    d = det('tiny-auto-pad')
    hard = [r for r in D['tiny-auto-pad'].values() if r.get('set')]
    told = {r['id']: r for r in load('retry/tiny-told-english.jsonl')}
    retry = [r if r['hyp'].strip() else told[r['id']] for r in hard]
    lid = load('lid_short/1.5s.jsonl')
    out['language_detection'] = dict(
        tinylid_full_fleurs_clips=[sum(al(r['det']) == r['lang'] for r in d), len(d)],
        first_1_5_seconds={k: [sum(al(r[k]) == r['lang'] for r in lid), len(lid)] for k in ('tinylid', 'whisper_base')},
        real_english_wrong=[sum(r['det'] != 'en' for r in hard), len(hard)],
        real_english_wer=dict(detected=round(rate(hard, 'en'), 4), detected_retry_empty_as_english=round(rate(retry, 'en'), 4),
                              told_english=round(rate(told.values(), 'en'), 4)))
    json.dump(out, open(O / 'summary.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
