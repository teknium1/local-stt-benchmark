"""Download the exact clips named in data/*.jsonl and check each one against its SHA-256.

    python scripts/fetch_data.py [fleurs ami earnings22 noise] [--limit N]

--limit N fetches only the first N clips of each language or set. The published comparison uses --limit 20 for speech
and all 50 non-speech clips. Audio lands in audio/<clip id>.wav (16 kHz mono int16).
"""
import argparse
import io
import json
import pathlib
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import av
import numpy as np
import soundfile as sf
from common import AUDIO, ROOT, pcm_sha256, read

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('sets', nargs='*', default=['fleurs', 'ami', 'earnings22', 'noise'])
ap.add_argument('--limit', type=int, default=0)
A = ap.parse_args()
bad = []


def get(url, timeout=120):
    for wait in (5, 15, 30, 60, 120, 0):
        try:
            return urllib.request.urlopen(url, timeout=timeout)
        except urllib.error.HTTPError as e:
            if not wait or e.code != 429 and e.code < 500:
                raise
            time.sleep(wait)


def have(r):
    p = AUDIO / (r['id'] + '.wav')
    return p.exists() and pcm_sha256(sf.read(p, dtype='int16')[0]) == r['pcm_sha256']


def save(r, a):
    p = AUDIO / (r['id'] + '.wav')
    p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(p, a, 16000, subtype='PCM_16')
    if pcm_sha256(sf.read(p, dtype='int16')[0]) != r['pcm_sha256']:
        bad.append(r['id'])


def decode(b):
    c = av.open(io.BytesIO(b)); rs = av.AudioResampler(format='flt', layout='mono', rate=16000); x = []
    for f in c.decode(audio=0):
        for g in rs.resample(f):
            x.append(g.to_ndarray().ravel())
    for g in rs.resample(None):
        x.append(g.to_ndarray().ravel())
    return np.concatenate(x)


def fleurs(rows):
    """Stream one language's test archive and stop as soon as every wanted file has been seen."""
    r0 = rows[0]; want = {r['file']: r for r in rows}
    url = f"https://huggingface.co/datasets/{r0['dataset']}/resolve/{r0['revision']}/data/{r0['config']}/audio/test.tar.gz"
    with get(url) as u, tarfile.open(fileobj=u, mode='r|gz') as t:
        for m in t:
            r = want.pop(pathlib.PurePosixPath(m.name).name, None) if m.isfile() else None
            if r:
                a, sr = sf.read(io.BytesIO(t.extractfile(m).read()), dtype='float32'); assert sr == 16000
                save(r, a)
            if not want:
                break
    bad.extend(r['id'] for r in want.values())


def leaderboard(rows):
    """Read rows through the dataset viewer API, up to 50 per request. It serves the current revision only; the
    checksum catches any change."""
    r0 = rows[0]
    q = urllib.parse.urlencode(dict(dataset=r0['dataset'], config=r0['config'], split=r0['split'], offset=r0['row_idx'],
                                    length=rows[-1]['row_idx'] - r0['row_idx'] + 1))
    got = {x['row_idx']: x['row'] for x in json.load(get('https://datasets-server.huggingface.co/rows?' + q))['rows']}
    for r in rows:
        row = got[r['row_idx']]
        assert row['id'] == r['source_id'], r['id']
        save(r, decode(get(row['audio'][0]['src']).read()))


SYN = dict(syn_zeros=lambda: np.zeros(80000), syn_hiss=lambda: np.random.default_rng(0).normal(0, .003, 80000),
           syn_hum=lambda: .02 * np.sin(np.arange(80000) * 2 * np.pi * 60 / 16000),
           syn_loudhiss=lambda: np.random.default_rng(1).normal(0, .05, 80000))


def noise(r):
    if r['dataset'] == 'synthetic':
        return save(r, SYN[r['id'].split('/')[1]]().astype('f4'))
    k = av.open(io.BytesIO(get(f"https://raw.githubusercontent.com/{r['dataset']}/{r['revision']}/audio/{r['file']}").read()))
    rs = av.AudioResampler(format='flt', layout='mono', rate=16000)
    save(r, np.concatenate([g.to_ndarray().ravel() for f in k.decode(audio=0) for g in rs.resample(f)]))


for s in A.sets:
    rows, n = [], {}
    for r in read(ROOT / f'data/{s}.jsonl'):
        g = r['id'].rsplit('/', 1)[0]; n[g] = n.get(g, 0) + 1
        if not A.limit or n[g] <= A.limit:
            rows.append(r)
    todo = [r for r in rows if not have(r)]
    if s == 'noise':
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(noise, todo))
    else:
        by = {}
        for r in todo:
            by.setdefault(r['lang'] if s == 'fleurs' else r['row_idx'] // 50, []).append(r)
        with ThreadPoolExecutor(4 if s == 'fleurs' else 1) as ex:
            list(ex.map(fleurs if s == 'fleurs' else leaderboard, by.values()))
    print(s, len(rows), 'clips', flush=True)
if bad:
    sys.exit(f'{len(bad)} clips differ from the ones we tested or are missing: {bad[:20]}')
print('every clip matches its checksum')
