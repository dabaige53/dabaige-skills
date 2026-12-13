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

    # @wu-test type=boundary | scope=validate_candidate | protects=行内示例误报缺失文件或真实坏链接被忽略
    def test_inline_example_and_missing_link(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "SKILL.md"
            skill.write_text("---\nname: sample\ndescription: Demo\n---\n`[Open](...)`")
            updater.validate_candidate(root)
            skill.write_text(skill.read_text() + " [real](missing.md)")
            with self.assertRaisesRegex(updater.UpdateError, "missing.md"):
                updater.validate_candidate(root)

    # @wu-test type=behavior | scope=preserve_overlays | protects=更新覆盖跨平台安装路径或生成指向不存在规则的链接
    def test_path_overlays(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "SKILL.md"
            for name, old, expected in [
                ("cli-creator", "$CODEX_HOME/skills/<tool-name>", "${CODEX_HOME:-$HOME/.codex}"),
                ("interface-bts", "node .claude/skills/interface-bts/scripts/capture.mjs", "${SKILL_DIR:?"),
            ]:
                skill.write_text("---\nname: sample\ndescription: Demo\n---\n" + old)
                updater.preserve_overlays(root, root, {"name": name})
                self.assertIn(expected, skill.read_text())
            (root / "rules").mkdir()
            (root / "rules/a.md").touch()
            ref = root / "REFERENCE.md"
            ref.write_text("[A](./a.md) [B](./b.md)")
            updater.preserve_overlays(root, root, {"name": "vercel-react-best-practices"})
            self.assertEqual(ref.read_text(), "[A](./rules/a.md) [B](./b.md)")


if __name__ == "__main__":
    unittest.main()
