#!/bin/bash
# simpan.sh NAMA : simpan NAMA.mp4 (dari video.mp4) atau isi folder NAMA ke cabang $CABANG (satu commit saja)
set -euo pipefail
NAMA="$1"; C="${CABANG:-hasil}"; T=$(mktemp -d)
if [ -d "$NAMA" ]; then cp -r "$NAMA"/. "$T"/; else cp video.mp4 "$T/$NAMA.mp4"; fi
cd "$T"; git init -q -b "$C"; git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A; git commit -q -m "Hasil $NAMA"
git push -q -f "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" "$C"
