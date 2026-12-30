#!/bin/bash
# Run every test, one after another, on one core:  bash scripts/run_all.sh OUT_DIR CORE
# We ran the accuracy part split over several cores (SHARD=i/n); that does not change the text.
set -euo pipefail
O=$(realpath -m "$1"); C=$2
cd "$(dirname "$0")/.."
PY=${PY:-python}
SPEECH="data/fleurs.jsonl data/ami.jsonl data/earnings22.jsonl"
mkdir -p "$O"/{accuracy,noise,jargon,timing,memory,lid_short,retry}
grep '"fleurs/en/00[0-7]"' data/fleurs.jsonl > "$O/memory/clips.txt"
for e in tiny-auto-pad parakeet cohere-q4 cohere-q8 fw-base-auto fw-small-auto; do
  LIM=20 $PY scripts/bench.py $e "$O/accuracy/$e.jsonl" "$C" $SPEECH
  $PY scripts/bench.py $e "$O/noise/$e.jsonl" "$C" data/noise.jsonl
  for r in 1 2; do LIM=2 $PY scripts/bench.py $e "$O/timing/$e-run$r.jsonl" "$C" data/fleurs.jsonl; done
  $PY scripts/bench.py $e "$O/memory/$e.jsonl" "$C" "$O/memory/clips.txt" | tee -a "$O/memory/log.txt"
done
for e in tiny-en-ru-uk tiny-en-es-it-pt parakeet cohere-q4 cohere-q8 fw-base fw-small; do
  $PY scripts/jargon.py $e "$O/jargon/$e.jsonl" "$C"
done
LIM=20 $PY scripts/bench.py tiny-oracle-pad "$O/retry/tiny-told-english.jsonl" "$C" data/ami.jsonl data/earnings22.jsonl
$PY scripts/lid_short.py "$O/lid_short/1.5s.jsonl" "$C" 1.5
$PY scripts/score.py "$O"
