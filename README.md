# Local speech-to-text benchmark

**Can a 40 MB model replace Whisper as the free speech-to-text that runs on your own machine?** In our test, yes. TinyASR was about 10 times faster than Whisper base, about 6 times smaller to download, and more accurate in all 18 languages we tried. Whisper base did slightly better on meeting recordings only. Cohere Transcribe 2 Nano was more accurate than TinyASR, but it covers 14 languages and is about 8 times slower.

Run by [Nous Research](https://nousresearch.com) in December 2026, to choose the default for [Hermes Agent](https://github.com/NousResearch/hermes-agent). The makers of these models have not reviewed it.

**[Open the full page with interactive charts](https://teknium1.github.io/local-stt-benchmark/)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/speed-accuracy-dark.png">
  <img alt="Speed against accuracy for the five models" src="docs/img/speed-accuracy-light.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/languages-dark.png">
  <img alt="Error rate by language for the five models" src="docs/img/languages-light.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/costs-dark.png">
  <img alt="Download, disk, memory, waiting time, languages and invented text for the five models" src="docs/img/costs-light.png">
</picture>

## Results

Bold is best in the row. A dash means the model does not support those languages. Error rate is word error rate, or character error rate for Chinese, Japanese and Korean. Lower is better.

<!-- main:start -->
| | TinyASR | Cohere Nano | Parakeet v3 | Whisper small | Whisper base |
|---|---:|---:|---:|---:|---:|
| **Size** | | | | | |
| First download, with engine | **40 MB** | 353 MB | 689 MB | 575 MB | 237 MB |
| On disk | **46 MB** | 390 MB | 723 MB | 753 MB | 414 MB |
| Peak memory | **0.1 GB** | 0.6 GB | 1.2 GB | 0.7 GB | 0.4 GB |
| Python packages | **0** | 2 | 2 | 23 | 23 |
| **Speed on one CPU core** | | | | | |
| Times real time | **48x** | 6x | 24x | 2x | 5x |
| Wait for an 11-second clip | **0.24 s** | 1.9 s | 0.47 s | 7.7 s | 2.2 s |
| **Languages** | | | | | |
| Supported | 75 | 14 | 25 | **99** | **99** |
| Live text while you speak | Yes | No | Not in the engine tested | No | No |
| **Error rate** | | | | | |
| English | 5.2% | 3.9% | **3.6%** | 5.7% | 10.2% |
| Meeting English (AMI) | 17.4% | **8.9%** | **8.9%** | 16.3% | 16.0% |
| Earnings calls | 12.0% | **6.1%** | 6.7% | 11.8% | 14.8% |
| Developer jargon | 10.4% | **5.0%** | 8.2% | 8.2% | 12.2% |
| 8 European languages | 7.6% | **4.1%** | 5.0% | 10.1% | 20.8% |
| Russian, Ukrainian | 10.1% | – | **7.6%** | 15.6% | 29.5% |
| Arabic, Vietnamese, Chinese, Japanese, Korean | 6.0% | **4.4%** | – | 13.7% | 24.9% |
| Turkish, Hindi, Indonesian | **9.4%** | – | – | 31.4% | 55.8% |
| Invented text, 50 noise clips | **0** | 1 | 5 | 2 | 2 |
| **Shipping** | | | | | |
| Model license | Apache 2.0 | Apache 2.0 | CC BY 4.0 | MIT | MIT |
| No ready-made build for | Every platform (source only) | Windows ARM64 | None | Mac Intel | Mac Intel |
<!-- main:end -->

Languages supported, live text and license come from each project's own documentation. Everything else is computed from files in this repo.

### Every language, every model

These are the raw scores in percent. \* marks a score that includes languages the model does not support. Those scores say nothing about the model's quality; they are here so the averages can be checked.

<!-- full:start -->
| | TinyASR | Cohere Nano | Cohere Nano 8-bit | Parakeet v3 | Whisper small | Whisper base |
|---|---:|---:|---:|---:|---:|---:|
| English | 5.2 | 3.9 | 3.9 | 3.6 | 5.7 | 10.2 |
| Spanish | 3.8 | 2.3 | 2.5 | 2.5 | 4.4 | 9.6 |
| French | 9.0 | 5.4 | 5.8 | 6.9 | 13.1 | 26.0 |
| German | 7.8 | 3.3 | 3.3 | 4.0 | 6.9 | 14.7 |
| Portuguese | 7.1 | 4.0 | 3.6 | 5.5 | 7.1 | 16.2 |
| Italian | 4.7 | 1.6 | 2.0 | 1.4 | 7.9 | 18.5 |
| Dutch | 12.1 | 6.2 | 5.8 | 8.0 | 18.5 | 37.7 |
| Polish | 11.1 | 6.2 | 5.8 | 8.3 | 17.2 | 33.5 |
| Russian | 12.9 | 109.5\* | 109.0\* | 8.0 | 14.4 | 19.3 |
| Ukrainian | 7.3 | 104.5\* | 107.0\* | 7.3 | 16.9 | 39.7 |
| Arabic | 6.3 | 4.4 | 4.1 | 132.8\* | 22.4 | 41.8 |
| Vietnamese | 5.3 | 4.0 | 4.5 | 100.0\* | 18.7 | 35.1 |
| Chinese | 8.7 | 7.6 | 7.9 | 107.6\* | 12.3 | 18.3 |
| Japanese | 6.2 | 3.7 | 3.3 | 162.7\* | 11.2 | 18.7 |
| Korean | 3.6 | 2.1 | 2.0 | 171.0\* | 4.0 | 10.5 |
| Turkish | 8.2 | 126.0\* | 102.1\* | 101.1\* | 18.6 | 27.9 |
| Hindi | 14.2 | 103.8\* | 99.6\* | 99.4\* | 60.5 | 108.0 |
| Indonesian | 5.8 | 103.8\* | 100.0\* | 93.5\* | 15.1 | 31.5 |
| Meeting English (AMI) | 17.4 | 8.9 | 8.9 | 8.9 | 16.3 | 16.0 |
| Earnings calls | 12.0 | 6.1 | 6.3 | 6.7 | 11.8 | 14.8 |
| Developer jargon | 10.4 | 5.0 | 4.5 | 8.2 | 8.2 | 12.2 |
| Mean, 8 European languages | 7.6 | 4.1 | 4.1 | 5.0 | 10.1 | 20.8 |
| Mean, the 13 tested languages Cohere supports | 7.0 | 4.2 | 4.2 | 55.0\* | 11.5 | 22.4 |
| Mean, all 18 languages | 7.7 | 33.5\* | 31.8\* | 56.9\* | 15.3 | 28.7 |
| Noise clips with invented text, of 50 | 0 | 1 | 3 | 5 | 2 | 2 |
| Speed, times real time | 47.5 | 5.8 | 6.7 | 24.2 | 1.8 | 4.9 |
<!-- full:end -->

## What we tested

| Model | Version | Engine | Settings |
|---|---|---|---|
| [TinyASR](https://github.com/dkaraush/tinyasr) | commit `c2e03f2`, unmodified | its own C library | Language detected by its `tinylid`. 0.5 s of silence added before and after each clip. Default beam search. |
| [Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) | [GGUF](https://huggingface.co/handy-computer/cohere-transcribe-2.0-nano-gguf) `e964315`, Q4_K_M and Q8_0 | transcribe-cpp 0.6.0, CPU | No language given, so it ran in its own auto mode. It does not report the language it chose. |
| [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | [int8 ONNX](https://huggingface.co/csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8) `1b9656b` | sherpa-onnx 1.13.8 | It has no language setting. |
| Whisper [base](https://huggingface.co/Systran/faster-whisper-base), [small](https://huggingface.co/Systran/faster-whisper-small) | `ebe41f7`, `536b066` | faster-whisper 1.2.1, int8 | Language detected. Beam 5, voice activity filter on, `condition_on_previous_text` off. |

[`models.json`](models.json) has the full revision, size and SHA-256 of every model file.

- **Accuracy:** 400 clips that every model heard. That is 20 clips for each of 18 languages, 20 from meetings and 20 from earnings calls.
- **Scoring:** English goes through the Whisper English normalizer. Other languages are lowercased and lose their punctuation. Chinese is converted to simplified characters. An average over languages gives each language the same weight.
- **Developer jargon:** 36 synthetic clips. This test had different settings: every model got the 0.5 s of silence, and every model except Parakeet was told the clip was English. Cohere used its "clean" style here and its default style everywhere else.
- **Invented text:** 50 clips with no speech in them. A clip counts if the model wrote anything at all.
- **Speed:** CPU time for one thread on one core, over 36 clips (2 per language). We pool every timing run we made: four for TinyASR and Parakeet, two for Cohere and Whisper base, one for Whisper small. The wait is the median wall-clock time per clip.
- **Memory:** peak memory of the whole Python process over 8 English clips. We report the highest of two runs.
- **Size:** model files plus every Python package the engine needs, on Linux ARM64. TinyASR counts one language file, the language detector and the speech detector. 1 MB is 1,000,000 bytes.
- **Machine:** NVIDIA DGX Spark class (GB10): 10 Cortex-X925 and 10 Cortex-A725 cores, 122 GB memory. Speed and memory runs were pinned to one X925 core (3.9 GHz). Ubuntu 24.04.5, Linux 6.17, Python 3.12.3, rustc 1.101.0. No GPU was used.

## Limits

- **The samples are small.** Treat a gap of a point or two as a tie.
- **Whisper is not fully repeatable.** When it is unsure, it retries with random sampling. From a clean copy of this repo, TinyASR gave identical text on all 450 speech and noise clips. In a smaller check, Whisper base matched on 64 of 66. The two that changed were garbled Hindi clips.
- **FLEURS is read speech.** Real speech is harder, as the meeting and earnings-call rows show.
- **The host was busy.** CPU time holds up well under load, but wall-clock waits include some noise.
- **Linux ARM only.** We did not measure speed or memory on x64, Windows or Mac.
- **TinyASR can drop whole phrases in long audio.** After this comparison we found that its default beam search lost 58 of 80 words in one joined Dutch clip, and we built a patched version, [hermes-asr](https://github.com/NousResearch/hermes-asr); every number here is for the unpatched TinyASR.
- **TinyASR's language detection is weak on short or messy clips.** It was right on 98.5% of the 1,080 full FLEURS clips, but only 70% on the first 1.5 seconds. It also picked the wrong language on 6 of 120 meeting and earnings-call clips.

- **The jargon audio cannot be downloaded again exactly.** Microsoft's voices give nearly the same audio each time, not the same bytes. With freshly made clips, TinyASR changed on 1 of 36 and scored 10.7% instead of 10.4%.

Some raw output was not saved the first time:

- **Re-run later the same day:** jargon, 1.5-second language detection, and the "told it was English" retry. We used the same audio, settings and versions, and the files here are from the re-run. Every score came out the same as in the first run.
- **Memory:** only the printed totals exist. They are in [`results/memory/log.txt`](results/memory/log.txt).
- **The Dutch clip above:** it came from later testing and its data is not in this repo.

## Reproduce it

You need Linux, Python 3.12, git and Rust. Jargon clips also need ffmpeg. The core number in the last argument is the CPU core to use.

```sh
python3.12 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

python scripts/fetch_data.py --limit 20            # speech clips, each checked against its SHA-256
python scripts/fetch_data.py noise                 # 50 non-speech clips
python scripts/make_jargon.py                      # 36 synthetic clips
python scripts/fetch_models.py                     # about 3.3 GB, each file checked against its SHA-256
bash scripts/build_tinyasr.sh                      # builds the unmodified TinyASR library

python scripts/bench.py fw-base-auto out.jsonl 0 data/fleurs.jsonl    # one engine; see the top of bench.py for the names
bash scripts/run_all.sh my-results 0               # or everything, into my-results/

python scripts/score.py                            # results/ -> results/summary.json
python scripts/render.py                           # summary.json -> docs/index.html and the tables above
```

`python scripts/score.py my-results` scores your own run. `fetch_data.py` without `--limit` gets all 1,250 clips. `scripts/screenshots.py` makes the PNG charts and needs Playwright.

## What is in here

| Path | Contents |
|---|---|
| [`data/`](data) | One line per clip: dataset, revision, config, split, file or row, reference text, license, SHA-256. No audio. |
| [`results/accuracy/`](results/accuracy) | Every transcript, with wall-clock (`dt`) and CPU (`cpu`) seconds. TinyASR and Parakeet ran on 60 clips per group; only the shared 20 are scored. |
| [`results/noise/`](results/noise), [`jargon/`](results/jargon), [`timing/`](results/timing), [`memory/`](results/memory) | Raw output of the other tests |
| [`results/lid_short/`](results/lid_short), [`retry/`](results/retry) | Language detection on 1.5 seconds of speech, and TinyASR told that real English clips are English |
| [`results/extra/`](results/extra) | Runs behind no published number: TinyASR without added silence (`tiny-auto`), TinyASR told the language (`tiny-oracle`), TinyASR with another English file (`tiny-enes`), Whisper base forced to English (`fw-base-en`) |
| [`results/summary.json`](results/summary.json), [`sizes.json`](results/sizes.json) | Every computed number |
| [`scripts/`](scripts) | The code. [`scripts/original/`](scripts/original) holds the scripts exactly as we ran them. |

The cleaned scripts change paths, file formats and downloads, not the settings or the scoring. One difference: `jargon.py` runs Cohere on one thread where the original used two. The `cpu` field is `null` in a few early result files because we added it to the harness partway through the day. No published speed uses those files.

## Data and licenses

| Data | Source | License |
|---|---|---|
| FLEURS, test split | [google/fleurs](https://huggingface.co/datasets/google/fleurs) | CC BY 4.0 |
| AMI Meeting Corpus | [the `ami` config of hf-audio/open-asr-leaderboard](https://huggingface.co/datasets/hf-audio/open-asr-leaderboard), originally [AMI](https://groups.inf.ed.ac.uk/ami/corpus/) | CC BY 4.0 |
| Earnings-22 | [the `earnings22` config of hf-audio/open-asr-leaderboard](https://huggingface.co/datasets/hf-audio/open-asr-leaderboard), originally [Rev](https://github.com/revdotcom/speech-datasets/tree/main/earnings22) | CC BY-SA 4.0 |
| ESC-50 | [karolpiczak/ESC-50](https://github.com/karolpiczak/ESC-50) | CC BY-NC 3.0; the ESC-10 part is CC BY 3.0 |
| Developer jargon | Our sentences, read by Microsoft edge-tts voices | CC BY 4.0 for the sentences |

Code is under the [MIT license](LICENSE). Our results, charts and text are under [CC BY 4.0](LICENSE-RESULTS.md). The reference texts in `data/` keep the license of their dataset, and each model keeps its own.
