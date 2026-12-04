from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCAN = Path(__file__).resolve().parents[1] / "skills/workflow/skills-check/scripts/scan.py"


class SkillsCheckLinksTests(unittest.TestCase):
    # @wu-test type=boundary | scope=skills-check --check-links | protects=坏链接或跨 Skill 链接在校验时被判为通过
    def test_link_check_and_advisory_scan(self):
        with tempfile.TemporaryDirectory(dir="/private/tmp") as storage:
            root = Path(storage)
            skill = root / "sample"
            skill.mkdir()
            entry = skill / "SKILL.md"
            (skill / "valid.md").write_text("# Local")
            (root / "external.md").write_text("# External")

            def run(*options):
                return subprocess.run([sys.executable, "-B", str(SCAN), *options, str(skill)],
                                      capture_output=True, text=True)

            entry.write_text("[local](valid.md) [web](https://example.org/doc)")
            self.assertEqual(run("--check-links").returncode, 0)
            entry.write_text("[missing](missing.md) [external](../external.md)")
            strict = run("--check-links")
            self.assertEqual(strict.returncode, 1)
            self.assertIn("broken-link (1)", strict.stdout)
            self.assertIn("cross-skill (1)", strict.stdout)
            self.assertEqual(run("--signal", "broken-link").returncode, 0)
