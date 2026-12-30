#!/bin/bash
# Usage: run.sh <installed app folder> [new work folder]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); app=$1; work=${2:-$(mktemp -d)}; mkdir -p "$work"
[ -d "$here/node_modules" ] || npm ci --ignore-scripts --no-audit --no-fund --prefix "$here"
[ "$(ls "$app/resources/models" | sed 's/\.[^.]*$//' | sort -u | xargs)" = "digital-art-4x high-fidelity-4x upscayl-lite-4x upscayl-standard-4x" ]
for m in digital-art-4x high-fidelity-4x upscayl-lite-4x upscayl-standard-4x; do
  "$app/resources/bin/upscayl-bin" -i "$here/../branding/32x32.png" -o "$work/$m.png" -m "$app/resources/models" -n "$m" -f png >"$work/$m.log" 2>&1 || { cat "$work/$m.log"; exit 1; }
  file "$work/$m.png" | grep -q '128 x 128' && echo "PASS model: $m"
done
node "$here/smoke.mjs" "$app/frankenscale" "$work/app"
