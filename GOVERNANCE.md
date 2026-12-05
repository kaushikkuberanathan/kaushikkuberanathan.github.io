# Governance (Portfolio)

Profile `portfolio-light`. Canon lives in product-ops @ v0.1.1 (conceptually pinned). The PR body guard is **inlined** in `.github/workflows/pr-governance.yml` because GitHub blocks public→private reusable workflow calls from this public repo to private `product-ops` — do not reintroduce a `uses:` of the private workflow. Local overrides: live-smoke, accessibility CI (axe-core on Overview, Impact, Experience, Product Lab, and Contact, plus the skip link and a 390px tab-row pass, fail on serious/critical — see README “Accessibility check”), never edit activity-data from copy PRs.

## Release checklist

Before a cycle PR merges, listen through the Cox case card on Impact (the native commerce story) with VoiceOver or NVDA. Masked figures must announce as redacted. Raw mask characters must not be read. The figures themselves must never be exposed. This is a manual step. Do not relax the axe-core or live-smoke checks to cover it.

Cycle PRs (a release branch merging to `main`) must reference repository **issues** via `Closes` or `Part of`, not pull requests. Post-merge closeout (`.github/workflows/post-merge-closeout.yml`, inlined from product-ops v0.2.1) still requires `Closes #N`, `Fixes #N`, or `Resolves #N` where `#N` is an issue. `Part of #N` may sit beside that line when `#N` is an issue; it is not a closing keyword, and it does not count when `#N` is a pull request. Cycle PR #69 failed closeout because the body said `Part of #68` and #68 is a pull request, with no issue. Do not relax that check. The failure message may name the pull-request reference. The same rule is in `.github/PULL_REQUEST_TEMPLATE.md`.

## Shared agent CI policy

Every agent follows [AGENTS.md](AGENTS.md) and the versioned
[CI cost controls](docs/ops/CI_COST_CONTROLS.md). Draft browser deferral does not
replace final accessibility/live-smoke validation or the manual release check
above. The inlined private-canon adapters and their issue/merge requirements
remain authoritative.
