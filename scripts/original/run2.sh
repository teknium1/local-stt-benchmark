#!/bin/bash
cd "$(dirname "$0")/.."
PY="nice -n 5 venv/bin/python"; export HF_HOME=$PWD/hf/home HF_HUB_OFFLINE=1
A="data/fleurs/manifest.json data/hard/manifest.json data/hard/noise.json"
$PY scripts/bench.py tiny-auto-pad out/tiny-auto-pad.jsonl 5,6 $A &
LIM=20 $PY scripts/bench.py fw-base-auto out/fw-base-auto.jsonl 15,16,17 $A &
LIM=20 $PY scripts/bench.py fw-base-en out/fw-base-en.jsonl 7,8,9 $A &
wait
LIM=20 $PY scripts/bench.py fw-small-auto out/fw-small-auto.jsonl 15,16,17,18 $A &
LIM=20 ENPACK=en-es-it-pt $PY scripts/bench.py tiny-auto-pad out/tiny-enes.jsonl 5,6 $A &
wait
echo DONE
