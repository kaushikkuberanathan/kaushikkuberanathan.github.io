# Instructions for every coding agent

Read [README.md](README.md), [GOVERNANCE.md](GOVERNANCE.md), and
[CI cost controls](docs/ops/CI_COST_CONTROLS.md) before changing this repository.
The CI policy applies to Codex, Claude Code, Grok, Cursor, Copilot, other agents,
and human automation. Use that shared versioned guidance rather than private
agent memory or a separate policy copy.

Keep related work in one feature branch and draft PR, validate locally, and
record the exact revision and actual checks. A draft browser skip is deferred
coverage. The final ready candidate still needs its applicable browser checks.
Preserve the public-safe inline governance adapters, confidential-figure rules,
and manual screen-reader release check. Work on `activity-data` is separate
from portfolio copy changes. Follow the existing owner/release approval process;
this policy grants no merge, deployment, or spending authorization.

Shared skills `ux-proposal-brief` and `ux-proposal-compare` live on private
`kaushikkuberanathan/product-ops` main at `skills/ux-proposal-brief/SKILL.md`
and `skills/ux-proposal-compare/SKILL.md`. The release name is v0.5.0. An agent
who cannot open product-ops should ask K for the skill file. Do not copy those
skills into this repository.
