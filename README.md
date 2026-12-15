# claude-skills

Personal [Claude Code](https://claude.com/claude-code) skills.

| Skill | What it does |
|---|---|
| [`paper-figures`](paper-figures/SKILL.md) | Multi-panel journal figures in a fixed house style: 183 mm wide PDF, Arial with fixed font sizes, bold panel letters, aligned subfigures, framed shared legends, rules for schematic figures. Includes `figkit.py` (mm-based canvas helpers) and `check_figure.py` (width / font / height check + preview PNG). |

## Install

```bash
git clone https://github.com/nhuthinh04/claude-skills.git ~/claude-skills
mkdir -p ~/.claude/skills
ln -s ~/claude-skills/paper-figures ~/.claude/skills/paper-figures
```

Then use it in any project with `/paper-figures <request>` (Claude also picks it up automatically for figure requests).

`paper-figures` needs matplotlib and the Arial font (see the Fonts section of its `SKILL.md`).
