import json,os,numpy as np,soundfile as sf,jiwer,transcribe_cpp as T
from whisper_normalizer.english import EnglishTextNormalizer
os.sched_setaffinity(0,{8,9}); N=EnglishTextNormalizer(); S=json.load(open('data/jargon/s.json')); z=np.zeros(8000,'f4')
for q in('Q8_0','Q4_K_M'):
    ses=T.Model(f'hf/cohere/cohere-transcribe-2.0-nano-{q}.gguf',backend='cpu').session(n_threads=2)
    hs=[ses.run(np.concatenate([z,sf.read(p,dtype='float32')[0],z]),language='en',transcript_style='clean').text for p,_ in S]
    print('RES jargon',q,'WER',round(100*jiwer.wer([N(t) for _,t in S],[N(h) for h in hs]),1))
    if q=='Q8_0': [print('RES   ',h) for h in hs[:12]]
