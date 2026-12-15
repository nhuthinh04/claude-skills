# claude-skills

Personal [Claude Code](https://claude.com/claude-code) skills.

| Skill | What it does |
|---|---|
| [`paper-figures`](paper-figures/SKILL.md) | Multi-panel journal figures in a fixed house style: 183 mm wide PDF, Arial with fixed font sizes, bold panel letters, aligned subfigures, framed shared legends, rules for schematic figures, evidence and image-integrity rules (data / analysis / drawing kept separate, captions no stronger than the data). Includes `figkit.py` (mm-based canvas helpers) and `check_figure.py` (width / font / height check + preview PNG). |
| [`academic-slides`](academic-slides/SKILL.md) | Academic talks (seminar, group meeting, thesis defence, conference) on the AiRA Lab template: white slides, HUST + AiRA Lab logos top right, one accent colour, closing thank-you slide. Two outputs: PowerPoint via `slides_lib.py` (python-pptx; `check_deck.py` checks the deck) or LaTeX Beamer via `assets/beamer/beamerthemeAiRA.sty`. Figures come from result files, reference papers, scripts or the web; AI-generated images only as a last resort, for context pictures, never for results. Slide claims follow the evidence (optionally a project claim registry) and keep negative results. Instructions are in Vietnamese. |

## Install

```bash
git clone https://github.com/nhuthinh04/claude-skills.git ~/claude-skills
mkdir -p ~/.claude/skills
ln -s ~/claude-skills/paper-figures ~/.claude/skills/paper-figures
ln -s ~/claude-skills/academic-slides ~/.claude/skills/academic-slides
```

Then use it in any project with `/paper-figures <request>` (Claude also picks it up automatically for figure requests).

`paper-figures` needs matplotlib and the Arial font (see the Fonts section of its `SKILL.md`).
