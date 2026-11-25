import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("builder", ROOT / "scripts/build_clash_full.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class BuildTests(unittest.TestCase):
    def setUp(self):
        self.base = (ROOT / "Clash-Full.ini").read_text()
        self.custom = json.loads((ROOT / "custom/Clash-Full.json").read_text())

    def test_google_precedes_other_services_and_no_claude_group(self):
        out = builder.build(self.base, self.custom)
        rules = [x for x in out.splitlines() if x.startswith("ruleset=")]
        self.assertTrue(rules[0].startswith("ruleset=🌐 Google,"))
        self.assertLess(out.index("ruleset=🌐 Google,"), out.index("ruleset=✨ AI1,"))
        self.assertNotIn("🔒 Claude专用", out)
        for name in ["🍎✨ AppleAi", "💰 Crypto", "AI-GPT-自动", "list/Subs.list"]:
            self.assertIn(name, out)

    def test_new_upstream_group_survives(self):
        extra = "custom_proxy_group=NewService`select`[]DIRECT\n"
        self.assertIn(extra, builder.build(self.base + extra, self.custom))

    def test_missing_anchor_fails_instead_of_losing_customization(self):
        bad = self.base.replace("ruleset=🍎 Apple,", "ruleset=ChangedApple,")
        with self.assertRaises(ValueError):
            builder.build(bad, self.custom)

    def test_duplicate_group_fails(self):
        with self.assertRaises(ValueError):
            builder.build(self.base + "custom_proxy_group=✨ AI1`select`[]DIRECT\n", self.custom)

    def test_country_groups_never_have_empty_direct_fallback(self):
        out = builder.build(self.base, self.custom)
        for name in ["韩美日", "韩国", "美国", "日本"]:
            line = next(x for x in out.splitlines() if x.startswith("custom_proxy_group=" + name + "-自动`"))
            self.assertIn("`[]REJECT`", line)
            self.assertNotIn("DIRECT", line)

if __name__ == "__main__":
    unittest.main()
