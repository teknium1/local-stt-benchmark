#!/bin/bash
# Build the unmodified TinyASR library at the pinned commit. Needs git and Rust (we used rustc 1.101.0).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python}
M=${STT_MODELS:-$PWD/models}
REV=c2e03f26442ab2e4b9e14c3919a85eede2f86d84
SRC=$M/tinyasr-src
mkdir -p "$M/tinyasr" "$SRC"
if [ ! -d "$SRC/.git" ]; then
  git -C "$SRC" init -q
  git -C "$SRC" remote add origin https://github.com/dkaraush/tinyasr
fi
# the models live in the same repository; fetch_models.py gets those, so skip them here
git -C "$SRC" sparse-checkout set --no-cone '/*' '!/models/'
git -C "$SRC" fetch -q --depth 1 --filter=blob:none origin "$REV"
git -C "$SRC" checkout -q "$REV"
(cd "$SRC" && cargo rustc --release --features c-api --crate-type cdylib)
cp "$SRC"/target/release/libtinyasr.* "$M/tinyasr/" 2>/dev/null || true
test -f "$M/tinyasr/libtinyasr.so"
"$PY" scripts/langs.py > /dev/null
echo "built $M/tinyasr/libtinyasr.so"
