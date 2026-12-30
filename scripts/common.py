"""Paths and small helpers. Set STT_AUDIO / STT_MODELS to keep audio or models outside the clone."""
import hashlib
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUDIO = pathlib.Path(os.environ.get('STT_AUDIO', ROOT / 'audio'))
MODELS = pathlib.Path(os.environ.get('STT_MODELS', ROOT / 'models'))


def read(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(x) for x in f if x.strip()]


def wav(r):
    return str(AUDIO / (r['id'] + '.wav'))


def pcm_sha256(a):
    """SHA-256 of the clip as 16 kHz mono little-endian int16 samples, without the WAV header."""
    return hashlib.sha256(a.astype('<i2').tobytes()).hexdigest()
