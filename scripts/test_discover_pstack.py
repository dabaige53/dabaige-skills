import unittest
from unittest.mock import patch

import discover_pstack as scan


class DiscoveryTests(unittest.TestCase):
    # @wu-test type=behavior | scope=discover_pstack.discover | protects=两个来源重复开单或将改名项、已知缺项和已关闭提醒再次上报
    def test_notify_once(self):
        def fake_api(path, payload=None):
            if payload:
                return {"html_url": "mock-issue"}
            if "issues?" in path:
                return [{"user": {"login": "github-actions[bot]"}, "state": "closed",
                         "body": "<!-- pstack-skill:old -->"}]
            prefix = "pstack/skills" if "cursor/plugins" in path else "skills"
            names = ["old", "poteto-mode", "poteto-help", "make-bot-ui", "new-example"]
            return {"truncated": False, "tree": [
                {"type": "blob", "path": f"{prefix}/{n}/SKILL.md"} for n in names]}

        with patch.object(scan, "api", side_effect=fake_api) as api:
            scan.discover(True)
        posted = [c.args[1] for c in api.call_args_list if len(c.args) == 2]
        self.assertEqual(len(posted), 1)
        self.assertEqual(posted[0]["body"].count("<!-- pstack-skill:"), 1)
        self.assertIn("<!-- pstack-skill:new-example -->", posted[0]["body"])
        for repo in scan.SOURCES:
            self.assertIn(f"github.com/{repo}/tree/main/", posted[0]["body"])

    # @wu-test type=boundary | scope=discover_pstack.upstream | protects=上游目录截断或为空时仍发布不完整提醒
    def test_incomplete_inventory(self):
        for truncated in (True, False):
            with patch.object(scan, "api", return_value={"truncated": truncated, "tree": []}) as api:
                with self.assertRaises(RuntimeError):
                    scan.discover(True)
                api.assert_called_once()
