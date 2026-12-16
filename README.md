# claude-skills

Personal [Claude Code](https://claude.com/claude-code) skills.

| Skill | What it does |
|---|---|
| [`paper-figures`](paper-figures/SKILL.md) | Multi-panel journal figures in a fixed house style: 183 mm wide PDF, Arial with fixed font sizes, bold panel letters, aligned subfigures, framed shared legends, rules for schematic figures, evidence and image-integrity rules (data / analysis / drawing kept separate, captions no stronger than the data). Includes `figkit.py` (mm-based canvas helpers) and `check_figure.py` (width / font / height check + preview PNG). |
| [`academic-slides`](academic-slides/SKILL.md) | Academic talks (seminar, group meeting, thesis defence, conference) on the AiRA Lab template: white slides, HUST + AiRA Lab logos top right, one accent colour, closing thank-you slide. Two outputs: PowerPoint via `slides_lib.py` (python-pptx; `check_deck.py` checks the deck) or LaTeX Beamer via `assets/beamer/beamerthemeAiRA.sty`. Figures come from result files, reference papers, scripts or the web; AI-generated images only as a last resort, for context pictures, never for results. Slide claims follow the evidence (optionally a project claim registry) and keep negative results. Instructions are in Vietnamese. |
| [`research-debugging`](research-debugging/SKILL.md) | Disciplined debugging of research code (solvers, learning, control, hardware): tight reproduction, minimization, ranked falsifiable hypotheses, one-question instrumentation, fix at the right seam without relaxing the success criterion, regression and handoff report. |
| [`research-review`](research-review/SKILL.md) | Review a diff / branch / PR on three axes: engineering, requested specification, scientific semantics (boundary conditions, units, metrics, success criteria, evidence comparability), with a semantic-regression table and a short human review surface. |
| [`design-audit`](design-audit/SKILL.md) | Audit what an existing research capability really does: trace the runtime path, label each choice as specified / inherited / AI-selected / assumed, check for hidden information leakage, tabulate intended vs actual behaviour. |

## Install

```bash
git clone https://github.com/nhuthinh04/claude-skills.git ~/claude-skills
mkdir -p ~/.claude/skills
ln -s ~/claude-skills/paper-figures ~/.claude/skills/paper-figures
ln -s ~/claude-skills/academic-slides ~/.claude/skills/academic-slides
for s in research-debugging research-review design-audit; do ln -s ~/claude-skills/$s ~/.claude/skills/$s; done
```

Then use it in any project with `/paper-figures <request>` (Claude also picks it up automatically for figure requests).

`paper-figures` needs matplotlib and the Arial font (see the Fonts section of its `SKILL.md`).
