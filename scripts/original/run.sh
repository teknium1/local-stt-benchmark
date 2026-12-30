#!/bin/bash
cd "$(dirname "$0")/.."
PY=venv/bin/python
export HF_HOME=$PWD/hf/home HF_HUB_DISABLE_PROGRESS_BARS=1
A="data/fleurs/manifest.json data/hard/manifest.json data/hard/noise.json"
$PY -I scripts/get_noise.py data/hard
venv/bin/hf download csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8 encoder.int8.onnx decoder.int8.onnx joiner.int8.onnx tokens.txt --local-dir hf/parakeet >/dev/null
$PY -c "from faster_whisper import WhisperModel as W; [W(s,device='cpu',compute_type='int8') for s in('base','small')]"
echo "== accuracy"
( for e in tiny-auto tiny-oracle tiny-auto-pad tiny-auto-pad-greedy; do $PY scripts/bench.py $e out/$e.jsonl 5,6 $A; done
  ENPACK=en-es-it-pt $PY scripts/bench.py tiny-auto-pad out/tiny-enes.jsonl 5,6 data/hard/manifest.json data/fleurs/manifest.json ) &
$PY scripts/bench.py parakeet out/parakeet.jsonl 7,8,9 $A &
$PY scripts/bench.py fw-base-auto out/fw-base-auto.jsonl 15,16 $A &
$PY scripts/bench.py fw-base-en out/fw-base-en.jsonl 10,11,12,13 $A &
LIM=30 $PY scripts/bench.py fw-small-auto out/fw-small-auto.jsonl 17,18,19 $A &
wait
echo "== timing: 4 fast cores, one engine at a time"
for e in tiny-auto-pad parakeet fw-base-auto fw-small-auto; do LIM=5 $PY scripts/bench.py $e out/time-$e.jsonl 5,6,7,8 $A; done
echo DONE
