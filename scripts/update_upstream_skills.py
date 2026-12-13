#!/usr/bin/env python3
"""Safely refresh whole skill directories pinned by skills-update-lock.json."""

from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from typing import Any
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen

import yaml


IGNORED_NAMES = {".DS_Store", "__pycache__"}
ELIGIBLE_MODES = {"github_yaml", "github_description"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class UpdateError(Exception):
    pass


def ignored(path: PurePosixPath) -> bool:
    return any(part in IGNORED_NAMES for part in path.parts) or path.name.endswith(".pyc")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def directory_hashes(directory: Path) -> dict[str, str]:
    if not directory.is_dir():
        return {}
    result: dict[str, str] = {}
    for path in sorted(directory.rglob("*")):
        rel = PurePosixPath(path.relative_to(directory).as_posix())
        if ignored(rel):
            continue
        if path.is_symlink():
            raise UpdateError(f"unsafe symlink in local skill: {rel}")
        if path.is_file():
            result[str(rel)] = sha256(path.read_bytes())
    return result


def safe_relative(value: str) -> PurePosixPath:
    value = value.replace("\\", "/")
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts:
        raise UpdateError(f"unsafe relative path: {value!r}")
    return path


def repo_slug(repo: str) -> str:
    value = repo.strip().removesuffix(".git")
    for prefix in ("https://github.com/", "http://github.com/", "git@github.com:"):
        if value.startswith(prefix):
            value = value[len(prefix) :]
            break
    parts = value.strip("/").split("/")
    if len(parts) != 2 or not all(parts):
        raise UpdateError(f"invalid GitHub repository: {repo!r}")
    return "/".join(parts)


class GitHubClient:
    def __init__(self, timeout: float = 20.0):
        self.timeout = timeout

    def _open(self, url: str, accept: str):
        headers = {"Accept": accept, "User-Agent": "skills-updater/1"}
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        request = Request(url, headers=headers)
        try:
            return urlopen(request, timeout=self.timeout)
        except Exception as exc:
            raise UpdateError(f"download failed: {url}: {exc}") from exc

    def fetch(self, repo: str, branch: str) -> tuple[str, Any]:
        slug = repo_slug(repo)
        api = f"https://api.github.com/repos/{slug}/commits/{quote(branch, safe='')}"
        try:
            with self._open(api, "application/vnd.github+json") as response:
                payload = response.read(2 * 1024 * 1024 + 1)
            if len(payload) > 2 * 1024 * 1024:
                raise UpdateError(f"commit response too large for {slug}@{branch}")
            commit = json.loads(payload)["sha"]
            if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
                raise UpdateError(f"invalid upstream commit SHA for {slug}@{branch}")
        except (KeyError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise UpdateError(f"invalid commit response for {slug}@{branch}") from exc
        archive = tempfile.SpooledTemporaryFile(max_size=8 * 1024 * 1024)
        try:
            with self._open(
                f"https://codeload.github.com/{slug}/tar.gz/{commit}", "application/x-gzip"
            ) as response:
                shutil.copyfileobj(response, archive, length=1024 * 1024)
            archive.seek(0)
        except Exception:
            archive.close()
            raise
        return commit, archive


def extract_skill(archive: Any, prefix: str, destination: Path) -> None:
    selected = safe_relative(prefix or ".")
    selected_parts = () if str(selected) == "." else selected.parts
    found = False
    try:
        if isinstance(archive, bytes):
            source_file = io.BytesIO(archive)
        else:
            archive.seek(0)
            source_file = archive
        tar = tarfile.open(fileobj=source_file, mode="r:gz")
    except tarfile.TarError as exc:
        raise UpdateError(f"invalid GitHub archive: {exc}") from exc
    with tar:
        for member in tar.getmembers():
            member_path = PurePosixPath(member.name)
            if member_path.is_absolute() or ".." in member_path.parts or len(member_path.parts) < 1:
                raise UpdateError(f"unsafe archive entry: {member.name}")
            repo_rel = member_path.parts[1:]
            if selected_parts and repo_rel[: len(selected_parts)] != selected_parts:
                continue
            rel_parts = repo_rel[len(selected_parts) :]
            if not rel_parts:
                found = True
                continue
            rel = PurePosixPath(*rel_parts)
            if ignored(rel):
                continue
            found = True
            if member.issym() or member.islnk():
                raise UpdateError(f"symlink rejected in upstream skill: {rel}")
            if not (member.isfile() or member.isdir()):
                raise UpdateError(f"special file rejected in upstream skill: {rel}")
            output = destination.joinpath(*rel.parts)
            output.resolve().relative_to(destination.resolve())
            if member.isdir():
                output.mkdir(parents=True, exist_ok=True)
            else:
                source = tar.extractfile(member)
                if source is None:
                    raise UpdateError(f"could not read archive entry: {rel}")
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(source.read())
                os.chmod(output, member.mode & 0o777)
    if not found:
        raise UpdateError(f"skill prefix not found in archive: {prefix}")


def split_frontmatter(data: bytes) -> tuple[dict[str, Any], bytes, bytes]:
    if data.startswith(b"\xef\xbb\xbf"):
        raise UpdateError("SKILL.md must not start with a byte-order mark")
    match = re.match(br"^---\r?\n(.*?)\r?\n---\r?\n", data, re.DOTALL)
    if not match:
        raise UpdateError("SKILL.md has no valid YAML frontmatter")
    try:
        parsed = yaml.safe_load(match.group(1).decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise UpdateError(f"invalid SKILL.md frontmatter: {exc}") from exc
    if not isinstance(parsed, dict):
        raise UpdateError("SKILL.md frontmatter must be a mapping")
    return parsed, match.group(0), data[match.end() :]


def restore_description(data: bytes, description: str) -> bytes:
    parsed, block, body = split_frontmatter(data)
    if "description" not in parsed:
        raise UpdateError("upstream SKILL.md frontmatter has no description")
    newline = b"\r\n" if b"\r\n" in block else b"\n"
    lines = block.splitlines(keepends=True)
    start = None
    end = None
    for index in range(1, len(lines) - 1):
        if re.match(br"^description\s*:", lines[index]):
            start = index
            end = index + 1
            while end < len(lines) - 1 and (lines[end].startswith((b" ", b"\t")) or not lines[end].strip()):
                end += 1
            break
    if start is None:
        raise UpdateError("description must be a top-level frontmatter field")
    dumped = yaml.safe_dump(
        description,
        allow_unicode=True,
        default_flow_style=True,
        width=10**6,
    ).strip()
    if dumped.endswith("\n..."):
        dumped = dumped[:-4]
    replacement = f"description: {dumped}".encode("utf-8") + newline
    return b"".join(lines[:start]) + replacement + b"".join(lines[end:]) + body


def set_model_invocation(data: bytes, enabled: bool) -> bytes:
    """Set the shared Claude/Pi flag without rewriting descriptions or instructions."""
    parsed, block, body = split_frontmatter(data)
    value = b"false" if enabled else b"true"
    if "disable-model-invocation" in parsed:
        matches = list(re.finditer(br"(?m)^(disable-model-invocation[ \t]*:[ \t]*)(true|false|True|False|TRUE|FALSE)([^\r\n]*)(\r?)$", block))
        if len(matches) != 1 or type(parsed["disable-model-invocation"]) is not bool:
            raise UpdateError("disable-model-invocation does not support safe scalar editing")
        match = matches[0]
        block = block[:match.start(2)] + value + block[match.end(2):]
    else:
        newline = b"\r\n" if b"\r\n" in block else b"\n"
        closing = re.search(br"(?m)^---\r?\n\Z", block)
        if closing is None:
            raise UpdateError("SKILL.md frontmatter closing delimiter is missing")
        block = block[:closing.start()] + b"disable-model-invocation: " + value + newline + block[closing.start():]
    result = block + body
    expected = dict(parsed, **{"disable-model-invocation": not enabled})
    if split_frontmatter(result)[0] != expected:
        raise UpdateError("invocation flag edit changed other frontmatter fields")
    return result


def preserve_user_invocation(data: bytes, enabled: bool) -> bytes:
    parsed, block, body = split_frontmatter(data)
    value = b"true" if enabled else b"false"
    if "user-invocable" in parsed:
        matches = list(re.finditer(br"(?m)^(user-invocable[ \t]*:[ \t]*)(true|false|True|False|TRUE|FALSE)([^\r\n]*)(\r?)$", block))
        if len(matches) != 1 or type(parsed["user-invocable"]) is not bool:
            raise UpdateError("user-invocable does not support safe scalar editing")
        match = matches[0]
        block = block[:match.start(2)] + value + block[match.end(2):]
    elif not enabled:
        newline = b"\r\n" if b"\r\n" in block else b"\n"
        closing = re.search(br"(?m)^---\r?\n\Z", block)
        if closing is None:
            raise UpdateError("SKILL.md frontmatter closing delimiter is missing")
        block = block[:closing.start()] + b"user-invocable: false" + newline + block[closing.start():]
    result = block + body
    expected = dict(parsed)
    if "user-invocable" in parsed or not enabled:
        expected["user-invocable"] = enabled
    if split_frontmatter(result)[0] != expected:
        raise UpdateError("user invocation edit changed other frontmatter fields")
    return result


def preserve_overlays(current: Path, candidate: Path, item: dict[str, Any]) -> None:
    original, _, _ = split_frontmatter((current / "SKILL.md").read_bytes())
    description = original.get("description")
    if not isinstance(description, str):
        raise UpdateError("current SKILL.md must have a description")
    for key in ("disable-model-invocation", "user-invocable"):
        if key in original and type(original[key]) is not bool:
            raise UpdateError(f"{key} must be a boolean")
    for license_file in current.glob("LICENSE*"):
        if license_file.is_file() and not (candidate / license_file.name).exists():
            shutil.copy2(license_file, candidate / license_file.name)
    source = current / "agents/openai.yaml"
    if source.is_file():
        target = candidate / "agents/openai.yaml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    name = item.get("preserved_name")
    if name is not None:
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise UpdateError("preserved_name must be a lowercase skill name")
        skill = candidate / "SKILL.md"
        parsed, block, body = split_frontmatter(skill.read_bytes())
        replaced, count = re.subn(br"(?m)^name[ \t]*:[^\r\n]*", b"name: " + name.encode(), block)
        if count != 1:
            raise UpdateError("upstream SKILL.md must have one top-level name")
        updated = replaced + body
        if split_frontmatter(updated)[0] != dict(parsed, name=name):
            raise UpdateError("preserved name changed other frontmatter fields")
        skill.write_bytes(updated)
    skill = candidate / "SKILL.md"
    if not skill.is_file():
        raise UpdateError("upstream skill has no SKILL.md")
    data = skill.read_bytes()
    if not item.get("follow_upstream_description", False):
        data = restore_description(data, description)
    auto_allowed = not original.get("disable-model-invocation", False)
    candidate_frontmatter, _, _ = split_frontmatter(data)
    if candidate_frontmatter.get("disable-model-invocation", False) != (not auto_allowed):
        data = set_model_invocation(data, auto_allowed)
    data = preserve_user_invocation(data, original.get("user-invocable", True))
    # Keep the two installation-path corrections from the local editions.
    if item.get("name") == "cli-creator":
        data = data.replace(b"$CODEX_HOME/skills/<tool-name>", b"${CODEX_HOME:-$HOME/.codex}/skills/<tool-name>")
    elif item.get("name") == "interface-bts":
        data = data.replace(
            b"node .claude/skills/interface-bts/scripts/capture.mjs",
            b'node "${SKILL_DIR:?Set SKILL_DIR to the directory containing this SKILL.md}/scripts/capture.mjs"',
        )
    skill.write_bytes(data)
    reference = candidate / "REFERENCE.md"
    if item.get("name") == "vercel-react-best-practices" and reference.is_file():
        # The compiled reference inherits sibling links from rules/*.md.
        text = reference.read_text(encoding="utf-8")
        def rule_link(match):
            filename = match.group(1)
            if not (candidate / filename).exists() and (candidate / "rules" / filename).is_file():
                return "](./rules/" + filename + ")"
            return match.group(0)
        reference.write_text(re.sub(r"\]\(\./([a-zA-Z0-9_-]+\.md)\)", rule_link, text), encoding="utf-8")


def localize_plugin_links(candidate: Path, target: Path, item: dict, entries: list[dict], root: Path) -> None:
    """Point root-level sibling Skill links at the registered repository layout."""
    skill = candidate / "SKILL.md"
    if not skill.is_file():
        return
    original = skill.read_bytes()
    data = original
    plugin_dir = PurePosixPath(item.get("prefix") or ".").parent
    for other in entries:
        name = other["name"]
        link = f"](../{name}/SKILL.md)".encode()
        if link not in data or other.get("repo") != item["repo"]:
            continue
        if (other.get("branch") or "main") != (item.get("branch") or "main"):
            continue
        if PurePosixPath(other.get("prefix") or ".") != plugin_dir / name:
            continue
        sibling = validate_target(root, safe_relative(other["path"]))
        relative = os.path.relpath(sibling / "SKILL.md", target)
        data = data.replace(link, f"]({relative})".encode())
    if data != original:
        skill.write_bytes(data)


def validate_candidate(directory: Path, installed_target: Path | None = None, skills_root: Path | None = None) -> None:
    skill = directory / "SKILL.md"
    if not skill.is_file():
        raise UpdateError("upstream skill has no SKILL.md")
    frontmatter, _, _ = split_frontmatter(skill.read_bytes())
    for key in ("name", "description"):
        if not isinstance(frontmatter.get(key), str) or not frontmatter[key].strip():
            raise UpdateError(f"SKILL.md frontmatter {key} must be a non-empty string")
    for markdown in directory.rglob("*.md"):
        try:
            text = markdown.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise UpdateError(f"invalid UTF-8 Markdown: {markdown.relative_to(directory)}") from exc
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]+`", "CODE", text)
        for match in LINK_RE.finditer(text):
            raw = match.group(1).strip()
            if not raw:
                continue
            raw = raw.split(maxsplit=1)[0].strip("<>")
            # Host-provided plugin://, skill:// and other URI schemes are not files.
            if raw.startswith(("#", "/")) or urlsplit(raw).scheme:
                continue
            target_text = unquote(urlsplit(raw).path)
            if not target_text:
                continue
            target = (markdown.parent / target_text.replace("\\", "/")).resolve()
            try:
                target.relative_to(directory.resolve())
            except ValueError as exc:
                # Some registered plugin Skills link to a registered sibling Skill.
                # Resolve those against the repository, never against arbitrary host files.
                if installed_target is None or skills_root is None:
                    raise UpdateError(f"resource escapes skill directory: {raw}") from exc
                target = (installed_target / markdown.relative_to(directory)).parent / target_text
                target = target.resolve()
                try:
                    target.relative_to(skills_root.resolve())
                except ValueError as escaped:
                    raise UpdateError(f"resource escapes repository skills: {raw}") from escaped
            if not target.exists():
                raise UpdateError(f"missing local resource referenced by {markdown.relative_to(directory)}: {raw}")
    configs = list(directory.rglob("*.yaml")) + list(directory.rglob("*.yml"))
    for config in configs:
        try:
            parsed = yaml.safe_load(config.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, yaml.YAMLError) as exc:
            raise UpdateError(f"invalid YAML {config.relative_to(directory)}: {exc}") from exc
        if isinstance(parsed, dict):
            policy = parsed.get("policy")
            if isinstance(policy, dict) and "allow_implicit_invocation" in policy:
                if not isinstance(policy["allow_implicit_invocation"], bool):
                    raise UpdateError(
                        f"policy.allow_implicit_invocation must be boolean in {config.relative_to(directory)}"
                    )
            interface = parsed.get("interface")
            if isinstance(interface, dict):
                for key in ("icon_small", "icon_large"):
                    value = interface.get(key)
                    if isinstance(value, str) and not value.startswith(("http://", "https://", "data:")):
                        if value.startswith("/"):
                            continue
                        target = (directory / value.replace("\\", "/")).resolve()
                        try:
                            target.relative_to(directory.resolve())
                        except ValueError as exc:
                            raise UpdateError(f"YAML resource escapes skill directory: {value}") from exc
                        if not target.is_file():
                            raise UpdateError(f"missing YAML resource in {config.relative_to(directory)}: {value}")


def sync_directory(candidate: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    desired = {p.relative_to(candidate) for p in candidate.rglob("*") if p.is_file()}
    for path in sorted(target.rglob("*"), reverse=True):
        rel = PurePosixPath(path.relative_to(target).as_posix())
        if ignored(rel):
            continue
        if path.is_file() and path.relative_to(target) not in desired:
            path.unlink()
        elif path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    for source in candidate.rglob("*"):
        if source.is_file():
            destination = target / source.relative_to(candidate)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(source.read_bytes())
            os.chmod(destination, stat.S_IMODE(source.stat().st_mode))


def validate_target(root: Path, relative: PurePosixPath) -> Path:
    if len(relative.parts) < 2 or relative.parts[0] != "skills":
        raise UpdateError("target path must be inside skills/")
    target = root.joinpath(*relative.parts)
    root_resolved = root.resolve()
    try:
        target.resolve().relative_to((root_resolved / "skills").resolve())
    except ValueError as exc:
        raise UpdateError("target path escapes skills/") from exc
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise UpdateError(f"target path has symlink ancestor: {cursor.relative_to(root)}")
    return target


def git_target_dirty(root: Path, relative: PurePosixPath) -> bool:
    probe = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    if probe.returncode != 0:
        return False
    status = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all", "--", str(relative)],
        capture_output=True,
        text=True,
    )
    if status.returncode != 0:
        raise UpdateError(f"git status failed for {relative}: {status.stderr.strip()}")
    return bool(status.stdout.strip())


def load_lock(root: Path) -> tuple[Path, dict[str, Any]]:
    path = root / "skills-update-lock.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UpdateError(f"cannot read {path}: {exc}") from exc
    if data.get("schema_version") != 1 or not isinstance(data.get("skills"), list):
        raise UpdateError("unsupported or invalid lock schema")
    return path, data


def run(root: Path, apply: bool, only: set[str], report_path: Path | None, client: Any) -> tuple[int, dict[str, Any]]:
    lock_path, lock = load_lock(root)
    updated_lock = copy.deepcopy(lock)
    cache: dict[tuple[str, str], tuple[str, Any] | Exception] = {}
    results: list[dict[str, Any]] = []
    changed_lock = False
    failures = 0
    names = {item.get("name") for item in lock["skills"]}
    unknown = sorted(only - names)
    if unknown:
        raise UpdateError(f"unknown --only skill(s): {', '.join(unknown)}")

    for index, item in enumerate(lock["skills"]):
        name = item.get("name", f"item-{index}")
        if only and name not in only:
            continue
        if item.get("mode") not in ELIGIBLE_MODES:
            results.append({"name": name, "status": "ineligible", "mode": item.get("mode")})
            continue
        result: dict[str, Any] = {"name": name, "path": item.get("path")}
        sync_started = False
        try:
            target_rel = safe_relative(item["path"])
            target = validate_target(root, target_rel)
            baseline = item.get("baseline", {}).get("files")
            if not isinstance(baseline, dict):
                raise UpdateError("baseline.files must be a mapping")
            current = directory_hashes(target)
            if current != baseline:
                result.update(status="blocked", error="local skill differs from authorized baseline")
                failures += 1
                results.append(result)
                continue
            if git_target_dirty(root, target_rel):
                result.update(status="blocked", error="target skill has uncommitted Git changes")
                failures += 1
                results.append(result)
                continue
            key = (item["repo"], item.get("branch") or "main")
            if key not in cache:
                try:
                    cache[key] = client.fetch(*key)
                except Exception as exc:
                    cache[key] = exc
            fetched = cache[key]
            if isinstance(fetched, Exception):
                raise fetched
            commit, archive = fetched
            result["upstream_commit"] = commit
            with tempfile.TemporaryDirectory(prefix="skill-update-") as temporary:
                candidate = Path(temporary) / "skill"
                candidate.mkdir()
                extract_skill(archive, item.get("prefix") or ".", candidate)
                preserve_overlays(target, candidate, item)
                localize_plugin_links(candidate, target, item, lock["skills"], root)
                validate_candidate(candidate, target, root / "skills")
                candidate_hashes = directory_hashes(candidate)
                if candidate_hashes == current:
                    result.update(status="no_change", upstream_commit=commit)
                    if apply:
                        new_item = updated_lock["skills"][index]
                        last_result = {
                            "status": "repository_synced",
                            "upstream_commit": commit,
                            "installation_verified": False,
                        }
                        new_baseline = {"files": candidate_hashes, "upstream_commit": commit}
                        if new_item.get("baseline") != new_baseline or new_item.get("last_result") != last_result:
                            new_item["baseline"] = new_baseline
                            new_item["last_result"] = last_result
                            changed_lock = True
                elif not apply:
                    result.update(status="update_available", upstream_commit=commit)
                else:
                    sync_started = True
                    sync_directory(candidate, target)
                    if directory_hashes(target) != candidate_hashes:
                        raise UpdateError("post-sync verification failed")
                    new_item = updated_lock["skills"][index]
                    new_item["baseline"] = {"files": candidate_hashes, "upstream_commit": commit}
                    new_item["last_result"] = {
                        "status": "repository_synced",
                        "upstream_commit": commit,
                        "installation_verified": False,
                    }
                    result.update(status="updated", upstream_commit=commit, installation_verified=False)
                    changed_lock = True
        except (KeyError, OSError, UpdateError, tarfile.TarError) as exc:
            result.update(status="partial" if sync_started else "failed", error=str(exc))
            failures += 1
        results.append(result)

    if apply and changed_lock:
        lock_path.write_text(json.dumps(updated_lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = {
        "schema_version": 1,
        "mode": "apply" if apply else "check",
        "changed": changed_lock,
        "results": results,
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    for fetched in cache.values():
        if isinstance(fetched, tuple) and hasattr(fetched[1], "close"):
            fetched[1].close()
    return (1 if failures else 0), report


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="preview and validate updates (default)")
    action.add_argument("--apply", action="store_true", help="apply validated updates")
    parser.add_argument("--only", action="append", default=[], metavar="NAME")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--timeout", type=float, default=20.0)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        code, _ = run(args.root.resolve(), args.apply, set(args.only), args.report, GitHubClient(args.timeout))
        return code
    except UpdateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
