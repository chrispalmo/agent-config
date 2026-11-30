#!/usr/bin/env python3
"""Build the Claude account plugin or Git marketplace from committed catalogs."""
import argparse
import hashlib
import io
import json
import os
import re
import runpy
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RULE_SKILL = "agent-config-rules"
PLUGIN_DIR = "dist/claude/agent-config"


def encoded_json(obj):
    return (json.dumps(obj, indent=2) + "\n").encode()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def regular_bytes(archive, path):
    member = archive.getmember(path)
    if not member.isfile():
        raise ValueError(f"expected a regular catalog file: {path}")
    return archive.extractfile(member).read()


def catalog(archive, kind):
    lines = regular_bytes(archive, f"{kind}/{kind}.manifest").decode().splitlines()
    paths = [value for line in lines if (value := line.partition("#")[0].strip())]
    names = {path.rsplit("/", 1)[-1] for path in paths}
    if not paths or len(paths) != len(names):
        raise ValueError(f"empty {kind} catalog or duplicate name")
    for path in paths:
        if not re.fullmatch(r"(?:_collections/[a-z0-9-]+/)?[a-z0-9-]+", path):
            raise ValueError(f"invalid catalog path: {path}")
    return paths


def copy_tree(archive, prefix, dest, files):
    for member in archive.getmembers():
        if member.name.startswith(prefix) and not member.isdir():
            name = dest + member.name[len(prefix):]
            files[name] = (regular_bytes(archive, member.name), member.mode)


def account_rules(archive, files):
    # Render the same relative reference links as the filesystem installer, inside the skill.
    render = runpy.run_path(str(ROOT / "scripts/rule-references.py"))["render"]
    sections = [
        "---", f"name: {RULE_SKILL}",
        "description: Apply the user's agent-config rules at the start of each conversation, including how to address them, number lists across replies, and follow file-specific instructions.",
        "---", "", "# Personal agent rules", "",
        "Apply the following rules in this conversation. Each file-scoped rule states its path patterns.", "",
    ]
    rules = catalog(archive, "rules")
    for path in rules:
        source = regular_bytes(archive, f"rules/{path}/RULE.md").decode()
        match = re.fullmatch(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", source, re.S)
        if not match:
            raise ValueError(f"invalid rule frontmatter: {path}")
        fields = {}
        for line in match[1].splitlines():
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip("\"'")
        name = path.rsplit("/", 1)[-1]
        sections.extend([f"## {name}", ""])
        if fields.get("alwaysApply", "").lower() not in ("true", "yes"):
            if not fields.get("globs"):
                raise ValueError(f"file-scoped rule has no patterns: {path}")
            sections.extend([f"Apply only to paths matching `{fields['globs']}`.", ""])
        refs = Path("references") / name
        body = render(match[2], refs).strip()
        sections.extend([body, ""])
        copy_tree(archive, f"rules/{path}/references/", f"skills/{RULE_SKILL}/{refs}/", files)
    files[f"skills/{RULE_SKILL}/SKILL.md"] = ("\n".join(sections).encode(), 0o644)
    return len(rules)


def release_version(tree, files, metadata):
    # The counter advances once per changed published payload. A staged tree and
    # the resulting commit produce the same version, including after a retry.
    digest = hashlib.sha256(encoded_json(metadata))
    for name, (data, mode) in sorted(files.items()):
        digest.update(encoded_json([name, bool(mode & 0o111), hashlib.sha256(data).hexdigest()]))
    suffix = "sha" + digest.hexdigest()[:16]
    path = PLUGIN_DIR + "/.claude-plugin/plugin.json"
    previous = 0
    if git("ls-tree", tree, "--", path):
        installed = json.loads(git("show", tree + ":" + path))
        match = re.fullmatch(r"2\.([01])\.(\d+)\+(g[0-9a-f]+|sha[0-9a-f]+)", installed["version"])
        if installed["name"] != "agent-config" or not match:
            raise ValueError("unexpected previous marketplace version")
        if match[1] == "1":
            if match[3] == suffix:
                return installed["version"]
            previous = int(match[2])
    return f"2.1.{previous + 1}+{suffix}"


def plugin_files(revision):
    tree = git("rev-parse", "--verify", "--end-of-options", revision + "^{tree}").decode().strip()
    snapshot = git("archive", "--format=tar", tree, "--", "skills", "rules")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(snapshot)) as archive:
        skills = catalog(archive, "skills")
        for path in skills:
            name = path.rsplit("/", 1)[-1]
            if name == RULE_SKILL:
                raise ValueError(f"{name} is reserved for account rules")
            copy_tree(archive, f"skills/{path}/", f"skills/{name}/", files)
            if f"skills/{name}/SKILL.md" not in files:
                raise ValueError(f"missing skills/{path}/SKILL.md")
        rules = account_rules(archive, files)
    metadata = {
        "name": "agent-config", "author": {"name": "chrispalmo"},
        "description": f"{len(skills)} catalog skills and {rules} personal rules from agent-config.",
    }
    metadata["version"] = release_version(tree, files, metadata)
    files[".claude-plugin/plugin.json"] = (encoded_json(metadata), 0o644)
    return files, metadata


def zipped(files):
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as plugin:
        for name, (data, mode) in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | (0o755 if mode & 0o111 else 0o644)) << 16
            plugin.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    return result.getvalue()


def marketplace(output, files, metadata):
    if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
        raise ValueError(f"marketplace output must be a new or empty directory: {output}")
    output.mkdir(parents=True, exist_ok=True)
    index = {
        "name": "agent-config-catalog", "owner": {"name": "chrispalmo"},
        "description": "Catalog skills and personal rules maintained in agent-config.",
        "plugins": [{**metadata, "source": "./" + PLUGIN_DIR}],
    }
    index_path = output / ".claude-plugin/marketplace.json"
    index_path.parent.mkdir()
    index_path.write_bytes(encoded_json(index))
    for path, (data, mode) in files.items():
        target = output / PLUGIN_DIR / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(0o755 if mode & 0o111 else 0o644)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="a .plugin ZIP, or an empty directory with --marketplace")
    parser.add_argument("--revision", default="HEAD", help="Git revision to export (default: HEAD)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare an existing ZIP without writing")
    mode.add_argument("--marketplace", action="store_true", help="write the Git marketplace files")
    args = parser.parse_args()
    files, metadata = plugin_files(args.revision)
    if args.marketplace:
        marketplace(args.output, files, metadata)
    else:
        payload = zipped(files)
        if not args.check:
            with tempfile.NamedTemporaryFile(dir=args.output.parent) as staged:
                staged.write(payload)
                staged.flush()
                try:
                    os.link(staged.name, args.output)
                except FileExistsError:
                    pass
        if args.output.is_symlink() or not args.output.is_file():
            raise ValueError(f"expected a regular plugin archive at {args.output}")
        if args.output.read_bytes() != payload:
            raise ValueError(f"archive differs from the selected catalog: {args.output}")
    print(f"{args.output} | agent-config {metadata['version']} | {metadata['description']}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as error:
        sys.exit(f"Claude plugin package: {error}")
