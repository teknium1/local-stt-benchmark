#!/bin/bash
cd "$(dirname "$0")/.."; export HF_HOME=$PWD/hf/home HF_HUB_OFFLINE=1; mkdir -p out/fill out/mem
A="data/fleurs/manifest.json data/hard/manifest.json"; N=data/hard/noise.json; B="venv/bin/python scripts/bench.py"
C=(5 6 7 8 9 15 16)
for i in 0 1 2 3 4 5 6; do FROM=10 LIM=20 SHARD=$i/7 $B fw-small-auto out/fill/small.$i.jsonl ${C[$i]} $A & done; wait
$B fw-small-auto out/fill/noise-small.jsonl 5 $N & $B fw-base-auto out/fill/noise-base.jsonl 6 $N & $B cohere-q4 out/fill/noise-q4.jsonl 7 $N & wait
python3 -I -c "
import json; json.dump([r for r in json.load(open('data/fleurs/manifest.json')) if r['lang']=='en'][:8],open('out/mem/m.json','w'))"
for e in tiny-auto-pad fw-base-auto fw-small-auto parakeet cohere-q4 cohere-q8; do $B $e out/mem/$e.jsonl 9 out/mem/m.json; done
echo DONE
