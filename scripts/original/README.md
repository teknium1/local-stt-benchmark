# The scripts as we ran them

Kept for review. They expect our working folder and will not run from a clone. Use the ones in [`scripts/`](..).

| Script | What it did |
|---|---|
| `get_fleurs.py`, `get_hard.py`, `get_noise.py`, `tts.py` | Chose and downloaded the clips |
| `bench.py`, `tasr.py`, `langs.py` | The harness, the TinyASR wrapper, and the list of TinyASR language files |
| `run*.sh`, `cohere.sh`, `fill.sh`, `timing.sh` | The runs. `run2.sh` was stopped and its Whisper jobs were redone by `run3.sh`; `fill.sh` added clips 11 to 20 for Whisper small. |
| `score.py`, `full.py` | Scoring and the final comparison table |
| `pair2.py`, `paired.py`, `extra.py`, `cohere_extra.py`, `fallback.py` | Earlier tables, jargon, short clips, memory, live text and the retry test |

- `bench.py` is the last version. Early runs that day used the same settings before the `cpu` field and the `FROM` option were added.
- `get_hard.py` also asks for non-speech clips from another copy of ESC-50. None of those were used. The 50 noise clips come from `get_noise.py`.
