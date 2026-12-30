"""Download the model files listed in models.json at their pinned revisions and check their SHA-256.

    python scripts/fetch_models.py [tinyasr parakeet cohere whisper-base whisper-small]

TinyASR also needs its library: run scripts/build_tinyasr.sh afterwards.
"""
import gzip
import hashlib
import json
import sys
import urllib.request

from common import MODELS, ROOT

want = set(sys.argv[1:])
sha = lambda p: hashlib.file_digest(open(p, 'rb'), 'sha256').hexdigest()
for f in json.load(open(ROOT / 'models.json')):
    if want and f['dest'].split('/')[0] not in want:
        continue
    p = MODELS / f['dest']
    if not (p.exists() and sha(p) == f['sha256']):
        p.parent.mkdir(parents=True, exist_ok=True)
        url = (f"https://raw.githubusercontent.com/{f['github']}/{f['revision']}/{f['file']}" if 'github' in f
               else f"https://huggingface.co/{f['repo']}/resolve/{f['revision']}/{f['file']}")
        with urllib.request.urlopen(url, timeout=120) as u, open(p, 'wb') as o:
            u = gzip.open(u) if 'github' in f else u
            while b := u.read(1 << 20):
                o.write(b)
        if sha(p) != f['sha256']:
            sys.exit(f"checksum mismatch: {f['dest']}")
    print('ok', f['dest'], flush=True)
