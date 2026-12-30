#!/bin/bash
cd "$(dirname "$0")/.."; export HF_HOME=$PWD/hf/home HF_HUB_OFFLINE=1; mkdir -p out/sh
A="data/fleurs/manifest.json data/hard/manifest.json data/hard/noise.json"
job() { LIM=$2 SHARD=$3 venv/bin/python scripts/bench.py $1 out/sh/$1.${3/\//of}.jsonl $4 $A; }
for i in 0 1 2; do job fw-base-auto 20 $i/3 $((5+i)) & done
job fw-base-en 10 0/1 8 &
for i in 0 1 2 3 4; do job fw-small-auto 10 $i/5 $((15+i)) & done
wait
LIM=20 ENPACK=en-es-it-pt venv/bin/python scripts/bench.py tiny-auto-pad out/tiny-enes.jsonl 5 $A
for e in fw-base-auto fw-base-en fw-small-auto; do cat out/sh/$e.*.jsonl > out/$e.jsonl; done
echo DONE
