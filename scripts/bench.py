"""Transcribe every clip in the manifests with one engine, one JSON line per clip.

    python scripts/bench.py ENGINE out.jsonl CORES data/fleurs.jsonl [data/ami.jsonl ...]

ENGINE  tiny-auto-pad   TinyASR, language detected by tinylid, 0.5 s silence added at both ends (the published setup)
        tiny-auto       the same without the silence
        tiny-oracle     TinyASR told the true language; tiny-oracle-pad adds the silence
        parakeet        Parakeet TDT 0.6B v3 int8
        cohere-q4 | cohere-q8            Cohere Transcribe 2 Nano, no language given (the model's own auto mode)
        cohere-q4-oracle | cohere-q8-oracle   told the true language (not used for any published number)
        fw-base-auto | fw-small-auto     Whisper, language detected; fw-base-en forces English
CORES   comma-separated CPU ids; the thread count is the number of ids
LIM=n   only the first n clips of each language or set.  FROM=m skips the first m.  SHARD=i/n takes every n-th clip.
ENPACK  TinyASR model file used for English (default en-ru-uk)
"""
import sys, os, json, time, resource
eng, out, cores = sys.argv[1:4]
os.sched_setaffinity(0, {int(c) for c in cores.split(',')})
TH = len(cores.split(','))
os.environ['OMP_NUM_THREADS'] = str(TH); os.environ['OMP_WAIT_POLICY'] = 'PASSIVE'
import numpy as np, soundfile as sf
from common import MODELS, read, wav

rows = [r for m in sys.argv[4:] for r in read(m)]
lim = int(os.environ.get('LIM', '0'))
if lim:
    c, k = {}, []
    for r in rows:
        g = (r['lang'], r.get('set'))
        c[g] = c.get(g, 0) + 1
        if int(os.environ.get('FROM', '0')) < c[g] <= lim:
            k.append(r)
    rows = k

sh = os.environ.get('SHARD')
if sh:
    i, n = map(int, sh.split('/')); rows = rows[i::n]
t0 = time.perf_counter()
if eng.startswith('tiny'):
    import tasr
    lid = tasr.Lid(TH)
    PK = json.load(open(tasr.M / 'langs.json'))
    cache = {}
    pref = {'en': os.environ.get('ENPACK', 'en-ru-uk')}
    skip = ('zh-Hant', 'sr_latn', 'hi-Deva', 'mr-Deva', 'ja-Hira', 'ja-Kana', 'uz-Latin-Russian', 'uz-Cyrl')
    CAND = ','.join(l for l in PK if not l.startswith('ar-') and l not in skip)
    pad = 8000 if 'pad' in eng else 0
    beam = 1 if 'greedy' in eng else 0

    def run(a, r):
        if pad:
            z = np.zeros(pad, 'f4')
            a = np.concatenate([z, a, z])
        if 'oracle' in eng:
            l = {'zh': 'zh-Hans', 'none': 'en'}.get(r['lang'], r['lang'])
        else:
            l, p = lid(a, CAND)
            if l is None:
                return '', None
        pk = pref.get(l) or PK[l][0]
        if pk not in cache:
            cache[pk] = tasr.Asr(pk, TH)
        return cache[pk](a, l, beam), l
elif eng.startswith('fw'):
    from faster_whisper import WhisperModel
    _, size, mode = eng.rsplit('-', 1)[0].split('-', 1)[0], eng.split('-', 1)[1].rsplit('-', 1)[0], eng.rsplit('-', 1)[1]
    m = WhisperModel(str(MODELS / f'whisper-{size}'), device='cpu', compute_type='int8', cpu_threads=TH)
    # the same kwargs Hermes builds in speech/transcription/local.py
    kw = dict(beam_size=5, condition_on_previous_text=False, vad_filter=True,
              vad_parameters=dict(min_silence_duration_ms=500), no_speech_threshold=.6, log_prob_threshold=-1.0)
    if mode == 'en':
        kw['language'] = 'en'

    def run(a, r):
        s, i = m.transcribe(a, **kw)
        return ' '.join(x.text.strip() for x in s if not (x.no_speech_prob > .6 and x.avg_logprob < -1)), i.language
elif eng == 'parakeet':
    import sherpa_onnx
    d = str(MODELS / 'parakeet') + '/'
    m = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', joiner=d + 'joiner.int8.onnx',
        tokens=d + 'tokens.txt', num_threads=TH, model_type='nemo_transducer')

    def run(a, r):
        s = m.create_stream()
        s.accept_waveform(16000, a)
        m.decode_stream(s)
        return s.result.text, None
elif eng.startswith('cohere'):
    import transcribe_cpp
    q = {'q8': 'Q8_0', 'q4': 'Q4_K_M'}[eng.split('-')[1]]
    m = transcribe_cpp.Model(str(MODELS / f'cohere/cohere-transcribe-2.0-nano-{q}.gguf'), backend='cpu')
    ses = m.session(n_threads=TH)

    def run(a, r):
        kw = {'language': r['lang']} if 'oracle' in eng and r['lang'] != 'none' else {}
        try:
            return ses.run(a, **kw).text, None
        except transcribe_cpp.OutputTruncated as e:
            return e.partial_result.text, 'TRUNC'
load = time.perf_counter() - t0


def rss():
    s = open('/proc/self/status').read()
    return {k: int(s.split(k + ':')[1].split()[0]) // 1024 for k in ('VmRSS', 'VmHWM')}


with open(out, 'w') as f:
    for r in rows:
        a, _ = sf.read(wav(r), dtype='float32')
        t = time.perf_counter(); c0 = time.process_time()
        h, l = run(a, r)
        dt = time.perf_counter() - t; cpu = time.process_time() - c0
        f.write(json.dumps(dict(id=r['id'], hyp=h, det=l, dt=dt, cpu=cpu), ensure_ascii=False) + '\n')
print(eng, 'load', round(load, 2), 'n', len(rows), 'audio', round(sum(r['sec'] for r in rows)),
      'wall', round(time.perf_counter() - t0 - load, 1), rss(), 'threads', TH, flush=True)
