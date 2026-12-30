"""Make the 36 jargon clips again with Microsoft's online edge-tts voices. Needs ffmpeg (or set FF=/path/to/ffmpeg).

The service can change its voices at any time, so new clips may differ from ours; the script says how many match.
"""
import asyncio
import os
import subprocess

import edge_tts
import soundfile as sf
from common import AUDIO, ROOT, pcm_sha256, read


async def save(text, voice, path):
    for k in range(6):
        try:
            return await edge_tts.Communicate(text, voice).save(path)
        except Exception:
            await asyncio.sleep(2 + 2 * k)
    raise SystemExit('edge-tts refused ' + voice)


async def main():
    rows = read(ROOT / 'data/jargon.jsonl'); same = 0
    for r in rows:
        p = AUDIO / (r['id'] + '.wav'); p.parent.mkdir(parents=True, exist_ok=True); mp3 = str(p.with_suffix('.mp3'))
        await save(r['ref'], r['voice'], mp3)
        subprocess.run([os.environ.get('FF', 'ffmpeg'), '-v', 'error', '-y', '-i', mp3, '-ar', '16000', '-ac', '1', str(p)], check=True)
        same += pcm_sha256(sf.read(p, dtype='int16')[0]) == r['pcm_sha256']
    print(f'{same}/{len(rows)} clips identical to the ones we tested')


asyncio.run(main())
