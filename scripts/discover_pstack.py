"""Compare pstack main branches with this checkout. Default to a read-only preview."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {"cursor/plugins": "pstack/skills", "backnotprop/pstack": "skills"}
KNOWN = {"make-bot-ui"}  # Already reviewed before moving reminders to Actions.


def api(path, payload=None):
    cmd = ["gh", "api", path]
    if payload is not None:
        cmd.extend(["--method", "POST", "--input", "-"])
    return json.loads(subprocess.check_output(
        cmd, input=json.dumps(payload).encode() if payload is not None else None, timeout=60
    ))


def upstream(repo, prefix):
    tree = api(f"repos/{repo}/git/trees/main?recursive=1")
    if tree["truncated"]:
        raise RuntimeError(f"Incomplete tree for {repo}")
    pattern = re.compile(re.escape(prefix) + r"/([^/]+)/SKILL\.md")
    names = {m[1] for f in tree["tree"] if f["type"] == "blob" and (m := pattern.fullmatch(f["path"]))}
    if not names or any(not re.fullmatch(r"[a-zA-Z0-9_.-]+", n) for n in names):
        raise RuntimeError(f"Check upstream skill paths in {repo}")
    return names


def covered(root):
    names = {p.parent.name for p in (root / "skills").glob("*/*/SKILL.md") if p.is_file()}
    if not names:
        raise RuntimeError("Local skills directory is empty")
    entries = json.loads((root / "skills-update-lock.json").read_text())["skills"]
    for entry in entries:
        prefix = SOURCES.get(entry.get("repo"))
        path = Path(entry.get("prefix") or "")
        if prefix and str(path.parent) == prefix and (root / entry["path"] / "SKILL.md").is_file():
            names.add(path.name)
    return names


def previous_issues():
    seen = set()
    page = 1
    while True:
        batch = api(f"repos/{{owner}}/{{repo}}/issues?state=all&per_page=100&page={page}")
        for issue in batch:
            if "pull_request" not in issue and issue["user"]["login"] == "github-actions[bot]":
                seen.update(re.findall(r"<!-- pstack-skill:([a-zA-Z0-9_.-]+) -->", issue["body"] or ""))
        if len(batch) < 100:
            return seen
        page += 1


def discover(notify=False):
    installed = covered(ROOT)
    sources = {repo: upstream(repo, prefix) for repo, prefix in SOURCES.items()}
    missing = set.union(*sources.values()) - installed - KNOWN
    new = sorted(missing - previous_issues()) if missing else []
    print("Upstream counts:", {k: len(v) for k, v in sources.items()}, "New:", new)
    if not new or not notify:
        return
    lines = ["请确认是否将以下新 Skill 收录到本仓库。点击来源查看用途和调用条件。", ""]
    for name in new:
        links = [f"[{repo}](https://github.com/{repo}/tree/main/{SOURCES[repo]}/{name})"
                 for repo, names in sources.items() if name in names]
        lines.append(f"- [ ] `{name}` · " + " · ".join(links))
        lines.append(f"<!-- pstack-skill:{name} -->")
    lines.extend(["", "确认后可引入或跳过。关闭此 Issue 后，同名 Skill 不再重复提醒。"])
    title = f"[pstack] 新增 {len(new)} 个未收录 Skill · " + ", ".join(new)
    issue = api("repos/{owner}/{repo}/issues", {
        "title": title[:200], "body": "\n".join(lines), "assignees": ["dabaige53"],
    })
    print(issue["html_url"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notify", action="store_true")
    discover(parser.parse_args().notify)
