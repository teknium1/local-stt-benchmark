"""Language detection on the first N seconds of speech: TinyASR's tinylid against Whisper base.
15 FLEURS clips per language. Leading and trailing silence is cut, then 0.3 s is added back at both ends.

    python scripts/lid_short.py out.jsonl CORE [SECONDS]
"""
import json
import os
import sys

out, core = sys.argv[1:3]
sec = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
os.sched_setaffinity(0, {int(core)})
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
import tasr
from common import MODELS, ROOT, read, wav


def trim(a):
    e = np.convolve(np.abs(a), np.ones(400) / 400, 'same'); i = np.where(e > .08 * e.max())[0]
    return a[i[0]:i[-1]]


W = WhisperModel(str(MODELS / 'whisper-base'), device='cpu', compute_type='int8', cpu_threads=1)
lid = tasr.Lid(1)
PK = json.load(open(tasr.M / 'langs.json'))
skip = ('zh-Hant', 'sr_latn', 'hi-Deva', 'mr-Deva', 'ja-Hira', 'ja-Kana', 'uz-Latin-Russian', 'uz-Cyrl')
allc = ','.join(l for l in PK if not l.startswith('ar-') and l not in skip)
z = np.zeros(4800, 'f4')
with open(out, 'w', encoding='utf-8') as f:
    for r in read(ROOT / 'data/fleurs.jsonl'):
        if int(r['id'][-3:]) >= 15:
            continue
        a = np.concatenate([z, trim(sf.read(wav(r), dtype='float32')[0])[:int(sec * 16000)], z])
        f.write(json.dumps(dict(id=r['id'], seconds=sec, tinylid=lid(a, allc)[0], whisper_base=W.detect_language(a)[0])) + '\n')
