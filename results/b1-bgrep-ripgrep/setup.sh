#!/usr/bin/env bash
# Downloads the official ripgrep binaries, builds bgrep from the pinned tag, generates the corpora.
# Usage: ./setup.sh WORKDIR     Needs: curl, git, python3, Blood 0.0.30 on PATH. No sudo.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mkdir -p "${1:?usage: setup.sh WORKDIR}" && cd "$1" && pwd)"
BLOOD_COMMIT=c28f09053cb2fdabfd3bd6ee6aa8222ad3614309   # tag v0.0.30
mkdir -p "$WORK/bin" "$WORK/dl" "$WORK/corpus"

for v in 14.1.1 16.0.0; do
  [ -x "$WORK/bin/rg-$v" ] && continue
  n="ripgrep-$v-x86_64-unknown-linux-musl"
  for f in "$n.tar.gz" "$n.tar.gz.sha256"; do
    curl --proto '=https' -fsSL --max-time 120 -o "$WORK/dl/$f" \
      "https://github.com/BurntSushi/ripgrep/releases/download/$v/$f"
  done
  (cd "$WORK/dl" && sha256sum -c "$n.tar.gz.sha256" && tar xzf "$n.tar.gz")
  cp "$WORK/dl/$n/rg" "$WORK/bin/rg-$v"
done

if [ ! -x "$WORK/bin/bgrep" ]; then
  [ -d "$WORK/blood/.git" ] ||
    git clone -q --depth 1 --branch v0.0.30 https://github.com/anomalyco/blood.git "$WORK/blood"
  [ "$(git -C "$WORK/blood" rev-parse HEAD)" = "$BLOOD_COMMIT" ] || { echo "unexpected Blood commit"; exit 1; }
  blood --version | grep -q '^blood 0\.0\.30 ' || { echo "Blood 0.0.30 required"; exit 1; }
  (cd "$WORK/blood" && BLOOD_CPU=x86-64-v3 blood --db "$WORK/blood-db" build bgrep.main --release -o "$WORK/bin/bgrep")
fi

python3 "$HERE/make_corpora.py" "$WORK/corpus"
(cd "$WORK" && sha256sum bin/* corpus/*)
