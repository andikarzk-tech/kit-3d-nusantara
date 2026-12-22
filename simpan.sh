#!/bin/bash
# Simpan video.mp4 ke cabang "hasil" (selalu satu commit, supaya repo tidak membengkak)
set -euo pipefail
NAMA="$1"; T=$(mktemp -d); cp video.mp4 "$T/$NAMA.mp4"; cd "$T"
git init -q -b hasil; git config user.name "github-actions[bot]"; git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A; git commit -q -m "Hasil render $NAMA"
git push -q -f "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" hasil
