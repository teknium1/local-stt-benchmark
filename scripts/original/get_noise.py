import csv, io, json, urllib.request, sys, pathlib, random
import av, numpy as np, soundfile as sf

R = pathlib.Path(sys.argv[1])
B = 'https://raw.githubusercontent.com/karolpiczak/ESC-50/master/'
m = list(csv.DictReader(io.StringIO(urllib.request.urlopen(B + 'meta/esc50.csv').read().decode())))
bad = {'laughing', 'crying_baby', 'sneezing', 'coughing'}
random.seed(1)
out = []
for c in sorted({r['category'] for r in m} - bad):
    r = random.choice([r for r in m if r['category'] == c])
    b = urllib.request.urlopen(B + 'audio/' + r['filename']).read()
    k = av.open(io.BytesIO(b))
    rs = av.AudioResampler(format='flt', layout='mono', rate=16000)
    a = np.concatenate([g.to_ndarray().ravel() for f in k.decode(audio=0) for g in rs.resample(f)])
    p = R / f'noise_{c}.wav'
    sf.write(p, a, 16000, subtype='PCM_16')
    out.append(dict(lang='none', set='noise', wav=str(p), ref='', sec=len(a) / 16000))
syn = [('zeros', np.zeros(80000)), ('hiss', np.random.default_rng(0).normal(0, .003, 80000)),
       ('hum', .02 * np.sin(np.arange(80000) * 2 * np.pi * 60 / 16000)),
       ('loudhiss', np.random.default_rng(1).normal(0, .05, 80000))]
for n, a in syn:
    p = R / f'noise_syn_{n}.wav'
    sf.write(p, a.astype('f4'), 16000, subtype='PCM_16')
    out.append(dict(lang='none', set='noise', wav=str(p), ref='', sec=5.))
json.dump(out, open(R / 'noise.json', 'w'))
print(len(out))
