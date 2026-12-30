import os, sys, json, time, ctypes as C
os.environ['HF_HUB_OFFLINE'] = '1'
os.sched_setaffinity(0, {9}); os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np, soundfile as sf
import tasr
what = sys.argv[1]
man = json.load(open('data/fleurs/manifest.json'))
rss = lambda: int(open('/proc/self/status').read().split('VmRSS:')[1].split()[0]) // 1024


def trim(a):
    e = np.convolve(np.abs(a), np.ones(400) / 400, 'same'); i = np.where(e > .08 * e.max())[0]
    return a[i[0]:i[-1]]


if what == 'lid':
    from faster_whisper import WhisperModel
    W = WhisperModel('base', device='cpu', compute_type='int8', cpu_threads=1)
    lid = tasr.Lid(1); PK = json.load(open(tasr.M / 'langs.json'))
    skip = ('zh-Hant', 'sr_latn', 'hi-Deva', 'mr-Deva', 'ja-Hira', 'ja-Kana', 'uz-Latin-Russian', 'uz-Cyrl')
    allc = ','.join(l for l in PK if not l.startswith('ar-') and l not in skip)
    big = 'en,es,fr,de,pt,it,nl,pl,ru,uk,tr,ar,hi,id,vi,zh-Hans,ja,ko'
    al = lambda x: 'zh' if x and x.startswith('zh') else x
    rows, seen = [], {}
    for r in man:
        seen[r['lang']] = seen.get(r['lang'], 0) + 1
        if seen[r['lang']] <= 15: rows.append(r)
    for s in (1.5, 2, 3, 5, 10):
        ok = dict(tiny_all=0, tiny_18=0, tiny_pair=0, whisper_base=0); en = dict(ok); ne = 0; tt = tw = 0
        for r in rows:
            a = trim(sf.read(r['wav'], dtype='float32')[0])[:int(s * 16000)]
            a = np.concatenate([np.zeros(4800, 'f4'), a, np.zeros(4800, 'f4')])
            t = time.perf_counter(); x = al(lid(a, allc)[0]); tt += time.perf_counter() - t
            y = al(lid(a, big)[0])
            tag = 'zh-Hans' if r['lang'] == 'zh' else r['lang']
            pair = 'en,' + tag if tag != 'en' else 'en,es'
            z = al(lid(a, pair)[0])
            t = time.perf_counter(); w = W.detect_language(a)[0]; tw += time.perf_counter() - t
            for k, v in zip(ok, (x, y, z, w)):
                ok[k] += v == r['lang']
                if r['lang'] == 'en': en[k] += v == 'en'
            ne += r['lang'] == 'en'
        print(f'{s}s speech n={len(rows)}', {k: f'{100*v/len(rows):.0f}%' for k, v in ok.items()}, 'EN only', {k: f'{v}/{ne}' for k, v in en.items()},
              f'ms tiny {1000*tt/len(rows):.0f} whisper {1000*tw/len(rows):.0f}', flush=True)
elif what == 'mem':
    b = rss(); m = tasr.Asr('en-ru-uk', 1); l = tasr.Lid(1); print('python', b, 'MB; + one pack + lid', rss() - b)
    x = np.concatenate([sf.read(r['wav'], dtype='float32')[0] for r in man if r['lang'] == 'en'])
    t = time.perf_counter(); c = time.process_time(); h = m(x, 'en'); print(f'{len(x)/16000:.0f}s file: wall {time.perf_counter()-t:.1f}s cpu {time.process_time()-c:.1f}s, 1 thread; words {len(h.split())}; extra RSS', rss() - b)
elif what == 'stream':
    L = tasr.L; P = C.c_void_p; F = tasr.F
    tasr.sig('tinyasr_session_new', P, P, C.c_char_p, C.c_void_p, C.c_uint32, C.c_int, C.c_char_p, C.c_size_t)
    tasr.sig('tinyasr_session_push', C.c_char_p, P, F, C.c_size_t); tasr.sig('tinyasr_session_finish', C.c_char_p, P); tasr.sig('tinyasr_session_free', None, P)
    m = tasr.Asr('en-ru-uk', 1); first = []; cpu = aud = 0; worst = 0
    import jiwer
    from whisper_normalizer.english import EnglishTextNormalizer
    N = EnglishTextNormalizer(); R = []; H = []
    for r in [r for r in man if r['lang'] == 'en'][:40]:
        a = trim(sf.read(r['wav'], dtype='float32')[0]); a = np.concatenate([np.zeros(8000, 'f4'), a, np.zeros(8000, 'f4')])
        e = C.create_string_buffer(512); s = L.tinyasr_session_new(m.p, b'en', None, 0, 0, e, 512); assert s, e.value
        words = []; ft = None
        def eat(j):
            global words
            for ev in json.loads(j or b'[]'):
                if ev['type'] == 'commit': words += [w['text'] for w in ev['words']]
                if ev['type'] == 'replace': words = [w['text'] for w in ev['words']]
                if ev['type'] == 'partial' and (ev.get('open') or ev.get('tail')): return True
        for k in range(0, len(a), 1600):
            c = np.ascontiguousarray(a[k:k + 1600]); t = time.perf_counter(); j = L.tinyasr_session_push(s, c.ctypes.data_as(F), len(c)); d = time.perf_counter() - t
            cpu += d; worst = max(worst, d)
            if eat(j) and ft is None: ft = (k + 1600) / 16000 - .5
        t = time.perf_counter(); eat(L.tinyasr_session_finish(s)); fin = time.perf_counter() - t; cpu += fin
        aud += len(a) / 16000; first.append(ft); L.tinyasr_session_free(s); R.append(N(r['ref'])); H.append(N(' '.join(words)))
    f = sorted(x for x in first if x is not None)
    print(f'live mode, 1 thread: first words after {f[len(f)//2]:.2f}s of speech (median), compute {100*cpu/aud:.0f}% of real time, slowest 100ms push {1000*worst:.0f} ms, WER {100*jiwer.wer(R,H):.1f}')
elif what == 'jargon':
    from faster_whisper import WhisperModel
    import sherpa_onnx, glob, jiwer
    from whisper_normalizer.english import EnglishTextNormalizer
    N = EnglishTextNormalizer()
    S = json.load(open('data/jargon/s.json')); d = 'hf/parakeet/'
    pk = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', joiner=d + 'joiner.int8.onnx', tokens=d + 'tokens.txt', num_threads=1, model_type='nemo_transducer')
    def park(a): s = pk.create_stream(); s.accept_waveform(16000, a); pk.decode_stream(s); return s.result.text
    def fw(n):
        w = WhisperModel(n, device='cpu', compute_type='int8', cpu_threads=1)
        return lambda a: ' '.join(x.text.strip() for x in w.transcribe(a, language='en', beam_size=5, vad_filter=True, condition_on_previous_text=False)[0])
    t1, t2 = tasr.Asr('en-ru-uk', 1), tasr.Asr('en-es-it-pt', 1)
    eng = dict(tiny_en_ru=lambda a: t1(a, 'en'), tiny_en_es=lambda a: t2(a, 'en'), parakeet=park, fw_base=fw('base'), fw_small=fw('small'))
    for n, f in eng.items():
        hs = [f(np.concatenate([np.zeros(8000, 'f4'), sf.read(p, dtype='float32')[0], np.zeros(8000, 'f4')])) for p, _ in S]
        print(n, 'WER', round(100 * jiwer.wer([N(t) for _, t in S], [N(h) for h in hs]), 1))
        for (p, t), h in list(zip(S, hs))[:12]: print('   ', h)
