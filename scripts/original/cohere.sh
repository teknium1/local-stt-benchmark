#!/bin/bash
cd "$(dirname "$0")/.."
A="data/fleurs/manifest.json data/hard/manifest.json"
for i in 0 1 2; do LIM=20 SHARD=$i/3 venv/bin/python scripts/bench.py cohere-q8 out/sh/cohere-q8.$i.jsonl $((5+i)) $A & done
for i in 0 1 2; do LIM=20 SHARD=$i/3 venv/bin/python scripts/bench.py cohere-q4 out/sh/cohere-q4.$i.jsonl $((15+i)) $A & done
wait
for i in 0 1; do venv/bin/python scripts/bench.py cohere-q8 out/sh/cohere-q8.n$i.jsonl $((5+i)) data/hard/noise.json & break; done; wait
for q in q8 q4; do cat out/sh/cohere-$q.*.jsonl > out/cohere-$q.jsonl; done
echo "== timing 1 thread"
for r in 1 2; do for e in cohere-q8 cohere-q4 tiny-auto-pad parakeet; do LIM=2 venv/bin/python scripts/bench.py $e out/time-$e-c$r.jsonl 19 data/fleurs/manifest.json; done; done
echo DONE
