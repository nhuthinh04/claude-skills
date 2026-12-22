#!/usr/bin/env bash
# Usage: new_talk.sh <slides_dir> <name>   -> creates <slides_dir>/<name>.tex from the AiRA template
# Copies the theme (beamerthemeAiRA.sty) and both logos next to the .tex so the deck compiles anywhere.
set -euo pipefail
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dir="${1:?slides dir}"; name="${2:?file name without extension}"
for f in beamerthemeAiRA.sty hust_logo.png aira_logo.png example.tex; do
  [ -f "$SK/assets/beamer/$f" ] || { echo "ERROR: $SK/assets/beamer/$f is missing - the skill install is incomplete (re-clone it). Do NOT improvise a theme."; exit 1; }
done
mkdir -p "$dir"
cp "$SK"/assets/beamer/{beamerthemeAiRA.sty,hust_logo.png,aira_logo.png} "$dir"/   # always the template copy
cp "$SK/scripts/slidefig.py" "$dir"/                                   # helpers for script-drawn figures
[ -e "$dir/$name.tex" ] && { echo "ERROR: $dir/$name.tex exists"; exit 1; }
cp "$SK/assets/beamer/example.tex" "$dir/$name.tex"
echo "created $dir/$name.tex (edit it; build with: latexmk -xelatex -interaction=nonstopmode $name.tex)"
echo "script-drawn figures: put them in $dir/${name}_figs.py (import slidefig); examples: $SK/assets/figures/example_figures.py"
