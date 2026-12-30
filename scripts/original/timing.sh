#!/bin/bash
# single-thread CPU seconds per clip: comparable even on a busy host
cd "$(dirname "$0")/.."; export HF_HOME=$PWD/hf/home HF_HUB_OFFLINE=1
A="data/fleurs/manifest.json"
for r in 1 2; do for e in tiny-auto-pad parakeet fw-base-auto fw-small-auto; do LIM=2 venv/bin/python scripts/bench.py $e out/time-$e-$r.jsonl 19 $A; done; done
