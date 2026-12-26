# claude-skills

Personal [Claude Code](https://claude.com/claude-code) skills.

| Skill | What it does |
|---|---|
| [`paper-figures`](paper-figures/SKILL.md) | Multi-panel journal figures in a fixed house style: 183 mm wide PDF, Arial with fixed font sizes, bold panel letters, aligned subfigures, framed shared legends below the panels, grid on, no subfigure titles unless panels look alike, one colour palette for the whole paper (Okabe-Ito by default, readable for colour-blind readers), rules for schematic figures, evidence and image-integrity rules (data / analysis / drawing kept separate, captions no stronger than the data). Includes `figkit.py` (mm-based canvas helpers; `Canvas.save` stops on a broken grid / title / legend-position / palette rule) and `check_figure.py` (width / font / height check + preview PNG). |
| [`academic-slides`](academic-slides/SKILL.md) | Academic talks (seminar, group meeting, thesis defence, conference) on the AiRA Lab template: white slides, HUST + AiRA Lab logos top right, one accent colour, closing thank-you slide. Second choice: the university look from the official HUST template 2026 (`new_talk.sh <dir> <name> hust`, same blocks). The skill asks which of the two to use before it starts a deck. Default output: PDF from LaTeX Beamer (`scripts/new_talk.sh` copies the theme, `check_beamer.py` enforces it and builds); PowerPoint via `slides_lib.py` (python-pptx; `check_deck.py`) only on request, in either template (`open_deck("hust")`). Figures come from result files, reference papers, scripts (`slidefig.py`: explanatory figures drawn at their real size on the slide) or the web; AI-generated images only as a last resort, for context pictures, never for results. Slide claims follow the evidence (optionally a project claim registry) and keep negative results. Instructions are in English; the slides are in Vietnamese by default. |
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

How a skill starts: by default the agent reads each skill's `description` and loads the skill itself when the task matches. All five skills are **user-invoked only**: Claude Code via `disable-model-invocation: true` in the frontmatter, Codex via `agents/openai.yaml` (`policy.allow_implicit_invocation: false`). Start them by name (Claude Code: `/research-review <target>`; Codex: `$research-review <target>`). Antigravity has no such switch that I could confirm, so there the skills may still trigger from their description. The Claude Code flag is not part of the shared `SKILL.md` standard; a tool with strict frontmatter validation may reject it (delete that line then).

## Using `research-review` and `design-audit`

Both read the project's instruction files first, so they work best in a repo that records its intent (method notes, claim registry, technical decisions). Neither commits or edits code; they return a short list of things for you to inspect.

- `/research-review` checks a **change** (what moved). Name the boundary and, if you can, the intent: `/research-review working tree vs HEAD, I only meant to change the stopping rule`, or `/research-review branch fix-bc vs main`. Run it after a meaningful edit and before trusting new results; skip it for trivial refactors. Look first at the "scientific semantics" axis and the semantic-regression table: any row marked changed or unclear means earlier results may no longer be comparable.
- `/design-audit` checks a **capability** (what exists). Name one capability, not the whole repo: `/design-audit the loss and stopping rules of the training loop`. Run it before writing a paper section about it, when a result looks too good, or when picking up code you did not write. Look first at the leakage findings and the intended-vs-actual table; every "consequential mismatch" needs a decision: accept, clarify, change, or reproduce evidence.
- Typical order: `design-audit` once per component (understand it), then `research-review` on each later change (keep it consistent). Give them a narrow target and say what you intend; a vague target gives a vague audit.

`paper-figures` needs matplotlib and the Arial font (see the Fonts section of its `SKILL.md`).
