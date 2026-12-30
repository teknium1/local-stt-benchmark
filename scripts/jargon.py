"""Developer jargon: 36 synthetic clips. Every engine gets 0.5 s of silence at both ends, and every engine that
accepts a language is told the clip is English.

    python scripts/jargon.py ENGINE out.jsonl CORE

ENGINE: tiny-en-ru-uk, tiny-en-es-it-pt, parakeet, fw-base, fw-small, cohere-q4, cohere-q8
"""
import json
import os
import sys

eng, out, core = sys.argv[1:4]
os.sched_setaffinity(0, {int(core)})
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np
import soundfile as sf
from common import MODELS, ROOT, read, wav

if eng.startswith('tiny'):
    import tasr
    m = tasr.Asr(eng[5:], 1)
    run = lambda a: m(a, 'en')
elif eng == 'parakeet':
    import sherpa_onnx
    d = str(MODELS / 'parakeet') + '/'
    m = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', joiner=d + 'joiner.int8.onnx',
        tokens=d + 'tokens.txt', num_threads=1, model_type='nemo_transducer')

    def run(a):
        s = m.create_stream()
        s.accept_waveform(16000, a)
        m.decode_stream(s)
        return s.result.text
elif eng.startswith('fw'):
    from faster_whisper import WhisperModel
    m = WhisperModel(str(MODELS / f'whisper-{eng[3:]}'), device='cpu', compute_type='int8', cpu_threads=1)
    run = lambda a: ' '.join(x.text.strip() for x in m.transcribe(
        a, language='en', beam_size=5, vad_filter=True, condition_on_previous_text=False)[0])
elif eng.startswith('cohere'):
    import transcribe_cpp
    q = {'q8': 'Q8_0', 'q4': 'Q4_K_M'}[eng.split('-')[1]]
    m = transcribe_cpp.Model(str(MODELS / f'cohere/cohere-transcribe-2.0-nano-{q}.gguf'), backend='cpu')
    ses = m.session(n_threads=1)
    run = lambda a: ses.run(a, language='en', transcript_style='clean').text

z = np.zeros(8000, 'f4')
with open(out, 'w', encoding='utf-8') as f:
    for r in read(ROOT / 'data/jargon.jsonl'):
        h = run(np.concatenate([z, sf.read(wav(r), dtype='float32')[0], z]))
        f.write(json.dumps(dict(id=r['id'], hyp=h), ensure_ascii=False) + '\n')
print(eng, 'done')
