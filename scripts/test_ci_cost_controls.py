"""Dependency-free contracts for draft CI and deployed smoke completion."""

import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def workflow(filename):
    return (ROOT / ".github/workflows" / filename).read_text()


def job(text, name):
    match = re.search(rf"^  {re.escape(name)}:\n(.*?)(?=^  [\w-]+:\n|\Z)", text, re.M | re.S)
    if not match:
        raise AssertionError(f"Missing job {name}")
    return match.group(1)


def field(text, name, indent):
    match = re.search(rf"^{' ' * indent}{re.escape(name)}: (.+)$", text, re.M)
    if not match:
        raise AssertionError(f"Missing {name}")
    return match.group(1)


def evaluate(expression, event, draft=None, number=None, run=1):
    """Evaluate the workflow's small boolean expressions using event fixtures."""
    expression = expression.removeprefix("${{").removesuffix("}}").strip()
    values = {
        "github.event.pull_request.draft": draft,
        "github.event.pull_request.number": number,
        "github.event_name": event,
        "github.run_id": run,
    }
    for name, value in values.items():
        expression = expression.replace(name, repr(value))
    expression = re.sub(r"\btrue\b", "True", expression)
    expression = re.sub(r"\bfalse\b", "False", expression)
    expression = expression.replace("&&", " and ").replace("||", " or ")
    def visit(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BoolOp):
            value = visit(node.values[0])
            for operand in node.values[1:]:
                if isinstance(node.op, ast.Or) and value:
                    return value
                if isinstance(node.op, ast.And) and not value:
                    return value
                value = visit(operand)
            return value
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left, right = visit(node.left), visit(node.comparators[0])
            if isinstance(node.ops[0], ast.Eq):
                return left == right
            if isinstance(node.ops[0], ast.NotEq):
                return left != right
        raise AssertionError(f"Unsupported workflow expression: {expression}")

    return visit(ast.parse(expression, mode="eval").body)


def group(text, **event):
    template = field(text, "group", 2)
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: str(evaluate(m.group(1), **event)), template)


class CiCostControls(unittest.TestCase):
    def test_browser_jobs_defer_drafts_and_run_ready_push_and_manual_events(self):
        for filename, name in [("a11y.yml", "a11y"), ("live-smoke.yml", "smoke")]:
            text = workflow(filename)
            self.assertIn("types: [opened, synchronize, reopened, ready_for_review]", text)
            condition = field(job(text, name), "if", 4)
            for draft in [True, False, None]:
                with self.subTest(workflow=filename, event="pull_request", draft=draft):
                    self.assertEqual(evaluate(condition, "pull_request", draft=draft), draft is not True)
            for event in ["push", "workflow_dispatch"]:
                with self.subTest(workflow=filename, event=event):
                    self.assertTrue(evaluate(condition, event))

    def test_only_superseded_pull_requests_share_a_cancellable_group(self):
        for filename in ["a11y.yml", "live-smoke.yml", "pr-governance.yml"]:
            text = workflow(filename)
            concurrency = text.split("\nconcurrency:\n", 1)[1].split("\njobs:\n", 1)[0]
            cancel = field(concurrency, "cancel-in-progress", 2)
            self.assertTrue(evaluate(cancel, "pull_request"))
            for event in ["push", "workflow_dispatch"]:
                self.assertFalse(evaluate(cancel, event))
                self.assertNotEqual(group(concurrency, event=event, run=1), group(concurrency, event=event, run=2))
            self.assertEqual(group(concurrency, event="pull_request", number=7, run=1), group(concurrency, event="pull_request", number=7, run=2))
            self.assertNotEqual(group(concurrency, event="pull_request", number=7), group(concurrency, event="pull_request", number=8))
            self.assertNotEqual(group(concurrency, event="push"), group(concurrency, event="workflow_dispatch"))

    def test_live_smoke_keeps_local_pr_and_deployed_main_signals(self):
        text = workflow("live-smoke.yml")
        self.assertIn("  push:\n    branches: [main]", text)
        self.assertIn("  workflow_dispatch:", text)
        self.assertIn("if: github.event_name == 'pull_request'", text)
        self.assertIn("github.event_name == 'pull_request' && 'http://127.0.0.1:8000/' || 'https://kaushikkuberanathan.github.io/'", text)
        self.assertIn("github.event_name == 'pull_request' && '45' || '300'", text)
        self.assertIn("if: always() && github.event_name == 'push'", text)
        self.assertIn('"context": "live-portfolio-smoke"', text)
        self.assertIn('"${GITHUB_API_URL}/repos/${GITHUB_REPOSITORY}/statuses/${GITHUB_SHA}"', text)
        self.assertNotIn("    name:", job(text, "smoke"), "Keep the existing smoke check name")

    def test_browser_checks_stay_bounded_and_accessibility_evidence_is_retained(self):
        a11y = workflow("a11y.yml")
        self.assertEqual(field(job(a11y, "a11y"), "name", 4), "Accessibility (serious/critical)")
        for filename, name in [("a11y.yml", "a11y"), ("live-smoke.yml", "smoke")]:
            self.assertEqual(field(job(workflow(filename), name), "timeout-minutes", 4), "12")
        self.assertIn("        if: always()", a11y)
        self.assertIn("          retention-days: 7", a11y)
        self.assertNotIn("A11Y_WARN_ONLY:", a11y)

    def test_existing_path_filters_and_inline_canon_adapters_remain(self):
        for filename, script in [("a11y.yml", "scripts/a11y-check.mjs"), ("live-smoke.yml", "scripts/live-smoke.py")]:
            text = workflow(filename)
            for path in ["index.html", "assets/**", script, f".github/workflows/{filename}"]:
                self.assertIn(f"      - '{path}'", text)
        governance = workflow("pr-governance.yml")
        self.assertIn("uses: actions/github-script@v7", governance)
        self.assertIn("python3 -m unittest discover -s scripts -p 'test_ci_cost_controls.py'", governance)
        self.assertNotIn("draft", job(governance, "pr-body").split("    steps:", 1)[0])
        for filename in ["pr-governance.yml", "post-merge-closeout.yml"]:
            self.assertNotRegex(workflow(filename), r"uses: kaushikkuberanathan/product-ops/")
        closeout = workflow("post-merge-closeout.yml")
        self.assertIn("if: github.event.pull_request.merged == true", closeout)
        self.assertNotIn("\nconcurrency:", closeout)

    def test_all_agents_share_repo_policy_and_keep_manual_screen_reader_gate(self):
        agents = (ROOT / "AGENTS.md").read_text()
        self.assertIn("docs/ops/CI_COST_CONTROLS.md", agents)
        self.assertIn("GOVERNANCE.md", agents)
        policy = (ROOT / "docs/ops/CI_COST_CONTROLS.md").read_text()
        self.assertIn("workflow_dispatch", policy)
        self.assertIn("CI_PROFILE", policy)
        self.assertIn("VoiceOver or NVDA", (ROOT / "GOVERNANCE.md").read_text())


if __name__ == "__main__":
    unittest.main()
