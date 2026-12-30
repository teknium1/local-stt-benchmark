"""Measure download and installed size of each engine: model files plus every Python package it needs.

    python scripts/sizes.py            writes results/sizes.json (downloads about 400 MB of wheels to count unpacked bytes)

Wheels are the CPython 3.12 Linux ARM64 ones, the platform we tested on, plus Windows x64 for comparison.
It also records which platforms have no prebuilt wheel for some required package.
"""
import gzip
import io
import json
import re
import urllib.request
import zipfile

from common import MODELS, ROOT

WHISPER = '''anyio==4.17.0 av==18.1.1 click==8.5.1 ctranslate2==4.9.5 faster-whisper==1.2.1 filelock==4.7.0
flatbuffers==26.12.11 fsspec==2026.9.0 h11==0.16.0 hf-xet==1.8.2 httpcore2==2.18.4 httpx2==2.18.4 huggingface-hub==2.8.0
idna==3.22 numpy==2.6.0 onnxruntime==1.32.0 packaging==26.4 protobuf==7.37.1 pyyaml==6.0.5 tokenizers==0.23.3 tqdm==4.70.2
truststore==0.10.5 typing-extensions==4.16.0'''.split()
PKG = {'tiny-auto-pad': [], 'cohere-q4': ['transcribe-cpp==0.6.0', 'transcribe-cpp-native==0.6.0'],
       'parakeet': ['sherpa-onnx==1.13.8', 'sherpa-onnx-core==1.13.8'], 'fw-small-auto': WHISPER, 'fw-base-auto': WHISPER}
FILES = {'tiny-auto-pad': ['tinyasr/en-ru-uk.tzf', 'tinyasr/tinylid.bin', 'tinyasr/silero_vad.onnx'],
         'cohere-q4': ['cohere/cohere-transcribe-2.0-nano-Q4_K_M.gguf'],
         'parakeet': [f'parakeet/{n}' for n in ('encoder.int8.onnx', 'decoder.int8.onnx', 'joiner.int8.onnx', 'tokens.txt')],
         **{f'fw-{s}-auto': [f'whisper-{s}/{n}' for n in ('config.json', 'model.bin', 'tokenizer.json', 'vocabulary.txt')]
            for s in ('small', 'base')}}
PLAT = {'Linux ARM64': r'manylinux.*aarch64', 'Linux x64': r'manylinux.*x86_64', 'Windows x64': r'win_amd64',
        'Windows ARM64': r'win_arm64', 'Mac ARM64': r'macosx.*(arm64|universal2)', 'Mac Intel': r'macosx.*(x86_64|universal2)'}


def tag_ok(name, plat):
    py, abi, pl = name[:-4].split('-')[-3:]
    if pl == 'any':
        return True
    v = [int(x) for x in re.findall(r'cp3(\d+)', py)]
    return bool(re.search(PLAT[plat], pl)) and ('py3' in py or 12 in v or abi == 'abi3' and min(v) <= 12)


cache = {}


def wheels(spec):
    if spec not in cache:
        n, v = spec.split('==')
        u = json.load(urllib.request.urlopen(f'https://pypi.org/pypi/{n}/{v}/json', timeout=60))['urls']
        cache[spec] = {p: next(((x['filename'], x['size'], x['url']) for x in u if x['filename'].endswith('.whl')
                                and tag_ok(x['filename'], p)), None) for p in PLAT}
    return cache[spec]


un = {}


def unpacked(url):
    if url not in un:
        un[url] = sum(i.file_size for i in zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=300).read())).infolist())
    return un[url]


mf = {f['dest']: f for f in json.load(open(ROOT / 'models.json'))}
lib = (MODELS / 'tinyasr/libtinyasr.so').read_bytes()
out = {}
for e, pk in PKG.items():
    o = dict(python_packages=len(pk), model_files=FILES[e],
             model_download_bytes=sum(mf[f].get('gz_bytes', mf[f]['bytes']) for f in FILES[e]),
             model_disk_bytes=sum(mf[f]['bytes'] for f in FILES[e]), engine={},
             no_prebuilt_wheel={p: m for p in PLAT if (m := [s for s in pk if not wheels(s)[p]])})
    for p in ('Linux ARM64', 'Windows x64'):
        if not pk:  # TinyASR: our own build of the library, gzip -9 for the download; Linux ARM64 only
            if p == 'Linux ARM64':
                o['engine'][p] = dict(download_bytes=len(gzip.compress(lib, 9, mtime=0)), disk_bytes=len(lib))
            continue
        w = [wheels(s)[p] for s in pk]
        o['engine'][p] = dict(download_bytes=sum(x[1] for x in w), disk_bytes=sum(unpacked(x[2]) for x in w),
                              wheels={x[0]: x[1] for x in w})
    out[e] = o
    print(e, {p: (round((o['model_download_bytes'] + x['download_bytes']) / 1e6, 1),
                  round((o['model_disk_bytes'] + x['disk_bytes']) / 1e6, 1)) for p, x in o['engine'].items()},
          o['no_prebuilt_wheel'], flush=True)
json.dump(out, open(ROOT / 'results/sizes.json', 'w'), indent=1)
