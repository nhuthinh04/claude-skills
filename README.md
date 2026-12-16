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

Every skill is a folder with a `SKILL.md` (YAML frontmatter `name` + `description`, then instructions), the format shared by Claude Code, Codex and Antigravity, so the same folders work in all three. Clone once, then link (or copy) the skill folders into the tool's skills directory:

```bash
git clone https://github.com/nhuthinh04/claude-skills.git ~/claude-skills
SKILLS="paper-figures academic-slides research-debugging research-review design-audit"
```

| Tool | User-level (all projects) | Project-level |
|---|---|---|
| Claude Code | `~/.claude/skills/<name>/` | `.claude/skills/<name>/` |
| Codex | `~/.codex/skills/<name>/` | `.agents/skills/<name>/` (older builds: `.codex/skills/`) |
| Antigravity | `~/.gemini/config/skills/<name>/` (legacy `~/.gemini/antigravity/skills/`; the Antigravity CLI uses `~/.gemini/antigravity-cli/skills/`) | `.agents/skills/<name>/` (`.agent/skills/` still accepted) |

```bash
# Claude Code
mkdir -p ~/.claude/skills   && for s in $SKILLS; do ln -s ~/claude-skills/$s ~/.claude/skills/$s; done
# Codex (restart Codex if a skill does not show up)
mkdir -p ~/.codex/skills    && for s in $SKILLS; do ln -s ~/claude-skills/$s ~/.codex/skills/$s; done
# Antigravity
mkdir -p ~/.gemini/config/skills && for s in $SKILLS; do ln -s ~/claude-skills/$s ~/.gemini/config/skills/$s; done
```

Use `cp -r` instead of `ln -s` if the tool does not follow symlinks. Paths differ between tool versions; check the tool's skills documentation ([Codex](https://developers.openai.com/codex/skills), [Antigravity](https://antigravity.google/docs/skills)) if a skill is not found.

How a skill starts: the agent reads each skill's `description` and loads the skill itself when the task matches (so the descriptions say when to use it); you can also start one by name (Claude Code: `/paper-figures <request>`; Codex: `$paper-figures`).

`paper-figures` needs matplotlib and the Arial font (see the Fonts section of its `SKILL.md`).
