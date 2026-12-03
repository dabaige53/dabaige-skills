import tempfile
import unittest
from pathlib import Path

import update_upstream_skills as updater


class PublicSkillUpdateTests(unittest.TestCase):
    # @wu-test type=behavior | scope=preserve_overlays | protects=上游更新后仍保留旧描述而偏离已选择的上游描述
    def test_update_can_follow_upstream_description(self):
        with tempfile.TemporaryDirectory() as directory:
            current = Path(directory) / "current"
            candidate = Path(directory) / "candidate"
            current.mkdir()
            candidate.mkdir()
            (current / "SKILL.md").write_text("---\nname: sample\ndescription: Old\n---\nOld body\n")
            (candidate / "SKILL.md").write_text("---\nname: sample\ndescription: New\n---\nNew body\n")
            updater.preserve_overlays(current, candidate, {"mode": "github_yaml", "follow_upstream_description": True})
            front, _, body = updater.split_frontmatter((candidate / "SKILL.md").read_bytes())
            self.assertEqual(front["description"], "New")
            self.assertEqual(body, b"New body\n")

    # @wu-test type=behavior | scope=preserve_overlays | protects=上游更新覆盖用户描述、调用策略和许可证
    def test_update_preserves_local_metadata_and_license(self):
        with tempfile.TemporaryDirectory() as directory:
            current = Path(directory) / "current"
            candidate = Path(directory) / "candidate"
            (current / "agents").mkdir(parents=True)
            candidate.mkdir()
            (current / "SKILL.md").write_text(
                "---\nname: sample\ndescription: My description\n"
                "disable-model-invocation: true\nuser-invocable: true\n---\nOld\n"
            )
            (current / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
            (current / "LICENSE").write_text("Upstream license\n")
            (candidate / "SKILL.md").write_text(
                "---\nname: sample\ndescription: Upstream description\n"
                "disable-model-invocation: false\nuser-invocable: false\n---\nNew\n"
            )
            updater.preserve_overlays(current, candidate, {"mode": "github_yaml"})
            data = (candidate / "SKILL.md").read_bytes()
            front, _, body = updater.split_frontmatter(data)
            self.assertEqual(front["description"], "My description")
            self.assertIs(front["disable-model-invocation"], True)
            self.assertIs(front["user-invocable"], True)
            self.assertEqual(body, b"New\n")
            self.assertEqual((candidate / "agents/openai.yaml").read_text(), "policy:\n  allow_implicit_invocation: false\n")
            self.assertEqual((candidate / "LICENSE").read_text(), "Upstream license\n")

    # @wu-test type=boundary | scope=preserve_overlays | protects=上游限制覆盖本地允许主动或手动调用的默认设置
    def test_update_preserves_default_enabled_invocation(self):
        with tempfile.TemporaryDirectory() as directory:
            current = Path(directory) / "current"
            candidate = Path(directory) / "candidate"
            current.mkdir()
            candidate.mkdir()
            (current / "SKILL.md").write_text("---\nname: sample\ndescription: Mine\n---\nOld\n")
            (candidate / "SKILL.md").write_text(
                "---\nname: sample\ndescription: Upstream\n"
                "disable-model-invocation: true\nuser-invocable: false\n---\nNew\n"
            )
            updater.preserve_overlays(current, candidate, {"mode": "github_yaml"})
            front, _, _ = updater.split_frontmatter((candidate / "SKILL.md").read_bytes())
            self.assertIs(front["disable-model-invocation"], False)
            self.assertIs(front["user-invocable"], True)


if __name__ == "__main__":
    unittest.main()
