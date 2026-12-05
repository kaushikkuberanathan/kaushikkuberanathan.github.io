# CI cost controls and agent working agreement

Policy version: December 5, 2026. Applies to Codex, Claude Code, Grok, Cursor,
Copilot, other agents, and human automation working on this portfolio.

## Validate once per meaningful candidate

Read `AGENTS.md`, `README.md`, `GOVERNANCE.md`, and the current workflows first.
Coordinate one integration owner, inspect existing PRs, batch related changes,
and reuse valid evidence for the same revision and environment. Run relevant
local checks before pushing. Start a draft PR; do not repeatedly push, mark
ready, or dispatch workflows merely to refresh a status.

These controls preserve the existing workflow and check names. No required
branch-protection settings are changed. Do not weaken the serious/critical axe
gate, live smoke assertions, governance, issue closeout, or the manual
VoiceOver or NVDA release check documented in `GOVERNANCE.md`.

## What each event does

The existing browser path filters still select `index.html`, `assets/**`, the
relevant browser script, and its workflow file. There is no new broad docs
allowlist: this is a static site, and files that look like docs or assets can
be published inputs.

| Event | Browser work | Other work |
| --- | --- | --- |
| Feature-branch push | No browser workflow trigger | No new feature-push CI added |
| Matching draft PR opened/updated | Both browser jobs deferred | Cheap governance and CI contracts run |
| Matching PR marked ready or updated while ready | Local desktop/mobile smoke and accessibility run | Cheap governance and CI contracts run |
| Matching push to `main` | Deployed desktop/mobile smoke waits for Pages and publishes `live-portfolio-smoke` | Merged-PR issue closeout retains its separate event |
| `workflow_dispatch` | Accessibility uses a local server; live smoke tests the deployed site | Intentional per-run browser execution, even without a PR payload |

Only superseded runs of the same PR share a cancellable concurrency group.
Main push and manual runs each get a unique run group: a later run must not
cancel or replace their pending/deployed evidence. Preserve both PR/local and
main/deployed smoke modes; they validate different environments. The deployed
status remains attached to the triggering push SHA. A green skipped draft job
does not mean browser assertions ran.

Browser jobs retain their existing 12-minute limits. Cheap governance/contracts
are bounded to five minutes. Axe reports upload even on failure and expire
after seven days, which bounds PR-triage storage; preserve any longer-lived
release evidence explicitly before expiration. Mutating closeout is not put
under superseded-test cancellation.

## Local checks and final evidence

For CI or guidance edits:

```sh
python3 -m unittest discover -s scripts -p 'test_ci_cost_controls.py'
python3 -m py_compile scripts/live-smoke.py
node --check scripts/a11y-check.mjs
git diff --check
```

Validate workflow YAML and run Actionlint when available. For site changes,
run the existing local desktop/mobile and accessibility scripts using the
pinned dependencies in the workflows. These contract checks do not claim a
browser pass. Record actual local and hosted results, exact head SHA, deferred
suites, and manual release evidence. Mark ready and release only under the
project's current owner process. Hosted runs and Pages propagation are separate
from a local test result.

## Keep automation proportional to the project

- Retain essential governance, security, accessibility, deployed health and
  release signals. Inspect consumers, both rename paths, event context and
  complete file coverage before adding future path skips. Uncertainty selects
  full validation; matching head SHAs alone do not prove equivalent contexts.
- Keep dependency versions pinned and use valid runtime/dependency keys if
  measurements justify a cache. This rollout adds no browser cache or duplicate
  setup-sharing scheme without evidence. The site still needs no npm build.
- No profiler is installed. If a bounded profiling investigation is added,
  require `vars.CI_PROFILE == 'true'` on its start, finish, and profile uploads,
  off by default; keep workload diagnostics and cleanup independent.
- Inspect schedules, dependency bots, Pages/preview builds, and automatic AI
  reviews before claiming total automation savings. This rollout adds no
  schedule, workflow dispatch, runner purchase, or self-hosted execution.
- Standard hosted-runner execution for this public repository is generally
  free. Artifact storage, paid runner classes, Pages/other hosting, and model
  provider charges have separate accounting. Cancellation does not refund
  elapsed runtime. Forecasts need comparable workload data; net savings need
  billing evidence. No monetary or AI-token saving is established here.
- Preserve the public-safe inline adapters to private governance canon; do not
  replace them with inaccessible public-to-private reusable calls. Do not
  expose private evidence or confidential metrics in this public repository.
- Apply the same inspect/batch/local-validate/event-review policy when adding
  future automation or repositories. Leave inactive projects, passive forks,
  probes, archives, and the separate deferred runner pilot inactive unless
  specifically authorized. One repo's workflow does not enforce another's.

For rollback, revert this control/guidance change through the normal feature
branch and PR process. Preserve check names and final validation evidence.
