"""Static guard that GoatCounter and the named click events stay in index.html."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"

GOATCOUNTER_ENDPOINT = 'data-goatcounter="https://kaushik.goatcounter.com/count"'
GOATCOUNTER_SRC = "gc.zgo.at/count.js"
REQUIRED_CLICKS = (
    "out-dugout",
    "out-locado",
    "out-linkedin",
    "out-email",
    "out-github",
    "out-github-career-strategy",
    "tab-overview",
    "tab-enterprise",
    "tab-experience",
    "tab-builder",
    "tab-contact",
    "expand-role-current",
    "expand-role-cox-digital",
    "expand-role-cox-auto",
    "expand-role-equifax",
    "expand-role-cox-auto-2018",
    "expand-role-manheim-qa",
    "expand-role-cox-enterprises-early",
    "ui-theme-toggle",
)


class AnalyticsMarkup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX.read_text()

    def test_goatcounter_script_is_present_exactly_once(self):
        scripts = re.findall(r"<script\b[^>]*>\s*</script>", self.html, flags=re.I)
        matching = [
            tag
            for tag in scripts
            if GOATCOUNTER_ENDPOINT in tag and GOATCOUNTER_SRC in tag
        ]
        self.assertEqual(
            len(matching),
            1,
            "index.html must include the GoatCounter count script exactly once",
        )
        self.assertEqual(self.html.count(GOATCOUNTER_ENDPOINT), 1)
        self.assertEqual(self.html.count(GOATCOUNTER_SRC), 1)

    def test_required_click_names_appear_at_least_once(self):
        names = re.findall(r'data-goatcounter-click="([^"]+)"', self.html)
        for name in REQUIRED_CLICKS:
            with self.subTest(event=name):
                self.assertGreaterEqual(
                    names.count(name),
                    1,
                    f"missing data-goatcounter-click={name!r} in index.html",
                )


if __name__ == "__main__":
    unittest.main()
