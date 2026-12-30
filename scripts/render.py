"""Write docs/index.html and the README tables from results/summary.json and results/sizes.json.

    python scripts/render.py
"""
import json

from common import ROOT

S = json.load(open(ROOT / 'results/summary.json'))
Z = json.load(open(ROOT / 'results/sizes.json'))
G = S['engines']
E = ['tiny-auto-pad', 'cohere-q4', 'parakeet', 'fw-small-auto', 'fw-base-auto']
NAME = {'tiny-auto-pad': 'TinyASR', 'cohere-q4': 'Cohere Nano', 'cohere-q8': 'Cohere Nano 8-bit', 'parakeet': 'Parakeet v3',
        'fw-small-auto': 'Whisper small', 'fw-base-auto': 'Whisper base'}
# Facts from each project's own documentation, not measured here
CLAIM = {'languages': dict(zip(E, (75, 14, 25, 99, 99))),
         'live': dict(zip(E, ('Yes', 'No', 'Not in the engine tested', 'No', 'No'))),
         'license': dict(zip(E, ('Apache 2.0', 'Apache 2.0', 'CC BY 4.0', 'MIT', 'MIT')))}
A = 'Linux ARM64'
MB = lambda e, k: round((Z[e][f'model_{k}_bytes'] + Z[e]['engine'][A][f'{k}_bytes']) / 1e6)
r1 = lambda v: round(v, 1)
speed = lambda e: round(G[e]['speed']['times_real_time_cpu'])
wait = lambda e: G[e]['speed']['median_wait_s']
wait_s = lambda e: f'{wait(e):.2f} s' if wait(e) < 1 else f'{wait(e):.1f} s'
noise = lambda e: len(G[e]['noise_clips_with_text'])
sup = lambda e, ls: all(l in G[e]['supported_languages_tested'] for l in ls)
GL = {'european_8': ['en', 'es', 'fr', 'de', 'pt', 'it', 'nl', 'pl'], 'russian_ukrainian': ['ru', 'uk'],
      'ar_vi_zh_ja_ko': ['ar', 'vi', 'zh', 'ja', 'ko'], 'tr_hi_id': ['tr', 'hi', 'id']}
missing = lambda e: ', '.join(Z[e]['no_prebuilt_wheel']) or ('Every platform (source only)' if e == E[0] else 'None')

# label, value per engine for ranking (None: not supported), text per engine, best = min, max or None
def row(label, val, txt, best=min):
    v = [val(e) for e in E]
    return label, v, ['–' if x is None else txt(e, x) for e, x in zip(E, v)], best


pct = lambda e, x: f'{r1(x):.1f}%'
err = lambda f: (lambda e: r1(f(e)))
grp = lambda g: (lambda e: r1(G[e]['error_rate_mean'][g]) if sup(e, GL[g]) else None)
ROWS = [
    ('Size',),
    row('First download, with engine', lambda e: MB(e, 'download'), lambda e, x: f'{x} MB'),
    row('On disk', lambda e: MB(e, 'disk'), lambda e, x: f'{x} MB'),
    row('Peak memory', lambda e: G[e]['peak_memory_mb'], lambda e, x: f'{x / 1000:.1f} GB'),
    row('Python packages', lambda e: Z[e]['python_packages'], lambda e, x: str(x)),
    ('Speed on one CPU core',),
    row('Times real time', speed, lambda e, x: f'{x}x', max),
    row('Wait for an 11-second clip', wait, lambda e, x: wait_s(e)),
    ('Languages',),
    row('Supported', CLAIM['languages'].get, lambda e, x: str(x), max),
    row('Live text while you speak', CLAIM['live'].get, lambda e, x: x, None),
    ('Error rate',),
    row('English', err(lambda e: G[e]['error_rate']['en']), pct),
    row('Meeting English (AMI)', err(lambda e: G[e]['error_rate']['ami']), pct),
    row('Earnings calls', err(lambda e: G[e]['error_rate']['earnings22']), pct),
    row('Developer jargon', err(lambda e: G[e]['jargon_wer']), pct),
    row('8 European languages', grp('european_8'), pct),
    row('Russian, Ukrainian', grp('russian_ukrainian'), pct),
    row('Arabic, Vietnamese, Chinese, Japanese, Korean', grp('ar_vi_zh_ja_ko'), pct),
    row('Turkish, Hindi, Indonesian', grp('tr_hi_id'), pct),
    row('Invented text, 50 noise clips', noise, lambda e, x: str(x)),
    ('Shipping',),
    row('Model license', CLAIM['license'].get, lambda e, x: x, None),
    row('No ready-made build for', missing, lambda e, x: x, None),
]


def marks(v, best):
    if best is None:
        return [False] * len(v)
    b = best(x for x in v if x is not None)
    return [x == b for x in v]


html, md = [], ['| | ' + ' | '.join(NAME[e] for e in E) + ' |', '|---|' + '---:|' * len(E)]
for r in ROWS:
    if len(r) == 1:
        html.append(f'<tr class="group"><th colspan="6" scope="colgroup">{r[0]}</th></tr>')
        md.append(f'| **{r[0]}** |' + ' |' * len(E))
        continue
    label, v, txt, best = r
    m = marks(v, best)
    html.append(f'<tr><th scope="row">{label}</th>' + ''.join(
        f'<td class="best">{t}</td>' if b else '<td class="na">–</td>' if x is None else f'<td>{t}</td>'
        for t, b, x in zip(txt, m, v)) + '</tr>')
    md.append(f'| {label} | ' + ' | '.join(f'**{t}**' if b else t for t, b in zip(txt, m)) + ' |')

LN = dict(en='English', es='Spanish', fr='French', de='German', pt='Portuguese', it='Italian', nl='Dutch', pl='Polish',
          ru='Russian', uk='Ukrainian', ar='Arabic', vi='Vietnamese', zh='Chinese', ja='Japanese', ko='Korean', tr='Turkish',
          hi='Hindi', id='Indonesian')
E6 = ['tiny-auto-pad', 'cohere-q4', 'cohere-q8', 'parakeet', 'fw-small-auto', 'fw-base-auto']
full = ['| | ' + ' | '.join(NAME[e] for e in E6) + ' |', '|---|' + '---:|' * len(E6)]
cell = lambda e, l, v: f'{v:.1f}' if l is None or l in G[e]['supported_languages_tested'] else f'{v:.1f}\\*'
for l, n in LN.items():
    full.append(f'| {n} | ' + ' | '.join(cell(e, l, r1(G[e]['error_rate'][l])) for e in E6) + ' |')
for k, n in (('ami', 'Meeting English (AMI)'), ('earnings22', 'Earnings calls')):
    full.append(f'| {n} | ' + ' | '.join(cell(e, None, r1(G[e]['error_rate'][k])) for e in E6) + ' |')
full.append('| Developer jargon | ' + ' | '.join(f"{r1(G[e]['jargon_wer']):.1f}" for e in E6) + ' |')
for g, n in (('european_8', 'Mean, 8 European languages'), ('cohere_13', 'Mean, the 13 tested languages Cohere supports'),
             ('all_18', 'Mean, all 18 languages')):
    ls = list(LN) if g == 'all_18' else [l for l in LN if l not in ('ru', 'uk', 'tr', 'hi', 'id')] if g == 'cohere_13' else GL[g]
    full.append(f'| {n} | ' + ' | '.join(f"{r1(G[e]['error_rate_mean'][g]):.1f}" + ('' if sup(e, ls) else '\\*') for e in E6) + ' |')
full.append('| Noise clips with invented text, of 50 | ' + ' | '.join(str(noise(e)) for e in E6) + ' |')
full.append('| Speed, times real time | ' + ' | '.join(f"{G[e]['speed']['times_real_time_cpu']:.1f}" for e in E6) + ' |')

style = {'tiny-auto-pad': dict(c='var(--teal)', note='live text', at='above'), 'cohere-q4': dict(c='var(--blue)'),
         'parakeet': dict(c='var(--grey)', at='below'), 'fw-small-auto': dict(c='var(--grey)'),
         'fw-base-auto': dict(c='var(--grey)')}
JE = [dict(n=NAME[e], speed=speed(e), err=r1(G[e]['error_rate_mean']['european_8']), dl=MB(e, 'download'), disk=MB(e, 'disk'),
           mem=G[e]['peak_memory_mb'], wait=round(wait(e), 2), lang=CLAIM['languages'][e], noise=noise(e), **style[e]) for e in E]
JH = []
for lab, name, f in ([('EN', 'English', 'en'), ('Mtg', 'Meeting English (AMI)', 'ami'), ('Call', 'Earnings calls', 'earnings22'), ('Dev', 'Developer jargon', None)]
                     + [(l.upper(), n, l) for l, n in LN.items() if l != 'en']):
    JH.append([lab, name] + [r1(G[e]['jargon_wer']) if f is None else r1(G[e]['error_rate'][f])
                             if f in ('ami', 'earnings22') or sup(e, [f]) else None for e in E])
L = S['language_detection']
P = lambda x: 100 * x[0] / x[1]
W = L['real_english_wer']
V = dict(E=json.dumps(JE, indent=1), H=json.dumps(JH, ensure_ascii=False).replace('], [', '],\n ['), table='\n'.join(html),
         size_ratio=round(MB(E[4], 'download') / MB(E[0], 'download')),
         speed_ratio=round(G[E[0]]['speed']['times_real_time_cpu'] / G[E[4]]['speed']['times_real_time_cpu']),
         tiny_speed=speed(E[0]), cohere_eu8=r1(G['cohere-q4']['error_rate_mean']['european_8']),
         lid_full=f"{P(L['tinylid_full_fleurs_clips']):.1f}", lid_short=round(P(L['first_1_5_seconds']['tinylid'])),
         lid_short_whisper=round(P(L['first_1_5_seconds']['whisper_base'])), lid_wrong=L['real_english_wrong'][0],
         lid_hard=L['real_english_wrong'][1], wer_auto=f"{r1(W['detected']):.1f}",
         wer_retry=f"{r1(W['detected_retry_empty_as_english']):.1f}", wer_told=f"{r1(W['told_english']):.1f}", clips=S['clips_common'])
page = (ROOT / 'scripts/page_template.html').read_text(encoding='utf-8')
for k, v in V.items():
    assert '{{' + k + '}}' in page, k
    page = page.replace('{{' + k + '}}', str(v))
assert '{{' not in page
(ROOT / 'docs/index.html').write_text(page, encoding='utf-8')

rm = ROOT / 'README.md'
t = rm.read_text(encoding='utf-8')
for tag, body in (('main', md), ('full', full)):
    a, z = f'<!-- {tag}:start -->', f'<!-- {tag}:end -->'
    i, j = t.index(a) + len(a), t.index(z)
    t = t[:i] + '\n' + '\n'.join(body) + '\n' + t[j:]
rm.write_text(t, encoding='utf-8')
print('wrote docs/index.html and the README tables')
