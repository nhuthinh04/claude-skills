#!/usr/bin/env bash
# Usage: new_talk.sh <slides_dir> <name> [aira|hust]   -> creates <slides_dir>/<name>.tex (default: aira)
# Copies the theme (beamerthemeAiRA.sty) and both logos next to the .tex so the deck compiles anywhere.
set -euo pipefail
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dir="${1:?slides dir}"; name="${2:?file name without extension}"
tpl="${3:-aira}"
case "$tpl" in
  aira) A="$SK/assets/beamer"; need=(beamerthemeAiRA.sty hust_logo.png aira_logo.png example.tex) ;;
  hust) A="$SK/assets/beamer-hust"; need=(beamerthemeHUST.sty hust_cover.jpg hust_content.jpg hust_dark.jpg example.tex) ;;
  *) echo "ERROR: unknown template '$tpl' (aira or hust)"; exit 1 ;;
esac
for f in "${need[@]}"; do
  [ -f "$A/$f" ] || { echo "ERROR: $A/$f is missing - the skill install is incomplete (re-clone it). Do NOT improvise a theme."; exit 1; }
done
mkdir -p "$dir"
[ -e "$dir/$name.tex" ] && { echo "ERROR: $dir/$name.tex exists"; exit 1; }
cp "$SK"/assets/beamer/{beamerthemeAiRA.sty,hust_logo.png,aira_logo.png} "$dir"/   # always the template copy
[ "$tpl" = hust ] && cp "$A"/{beamerthemeHUST.sty,hust_cover.jpg,hust_content.jpg,hust_dark.jpg} "$dir"/   # HUST builds on AiRA
cp "$SK/scripts/slidefig.py" "$dir"/                                   # helpers for script-drawn figures
cp "$A/example.tex" "$dir/$name.tex"
echo "created $dir/$name.tex (edit it; build with: latexmk -xelatex -interaction=nonstopmode $name.tex)"
echo "script-drawn figures: put them in $dir/${name}_figs.py (import slidefig); examples: $SK/assets/figures/example_figures.py"
