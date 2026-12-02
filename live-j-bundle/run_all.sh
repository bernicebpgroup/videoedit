#!/usr/bin/env bash
# Usage: put the source video as 1-cut/live.mp4, then run: bash run_all.sh [1 2 3 4 5]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
CLIPS="${*:-1 2 3 4 5}"
mkdir -p "$ROOT/out"
for n in $CLIPS; do
  echo "== clip $n: cut"
  (cd "$ROOT/1-cut" && python3 cut_framed.py "$n")          # -> 1-cut/framed$n.mp4
  W="$ROOT/work/c$n"; mkdir -p "$W"
  cp "$ROOT/1-cut/framed$n.mp4" "$W/src.mp4"
  echo "== clip $n: style J render (Chrome + ffmpeg, ~8 min)"
  (cd "$W" && python3 "$ROOT/2-style/web/render_web.py" "$ROOT/2-style/spec$n.json" "$W/J_clip$n.mp4")
  echo "== clip $n: sound effects"
  python3 "$ROOT/3-sfx/add_sfx.py" "$ROOT/2-style/spec$n.json" "$W/J_clip$n.mp4" "$ROOT/out/J_clip$n.mp4"
done
echo "done -> $ROOT/out"
