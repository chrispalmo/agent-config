#!/usr/bin/env python3
"""Build or check the account-level Claude plugin from a committed skill catalog."""

import argparse
import io
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def build_plugin(revision):
    commit = git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
    # Keep the version stable across changes outside the skill catalog.
    source, timestamp = git("log", "-1", "--format=%H %ct", commit, "--", "skills").decode().split()
    snapshot = git("archive", "--format=tar", commit, "--", "skills")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(snapshot)) as archive:
        manifest = archive.getmember("skills/skills.manifest")
        if not manifest.isfile():
            raise ValueError("skills/skills.manifest must be a regular file")
        lines = archive.extractfile(manifest).read().decode().splitlines()
        paths = [line.partition("#")[0].strip() for line in lines]
        paths = [path for path in paths if path]
        names = [path.rsplit("/", 1)[-1] for path in paths]
        if not names or len(names) != len(set(names)):
            raise ValueError("empty catalog or duplicate skill name")
        for path, name in zip(paths, names):
            if not re.fullmatch(r"(?:_collections/[a-z0-9-]+/)?[a-z0-9-]+", path):
                raise ValueError(f"invalid catalog path: {path}")
            prefix = f"skills/{path}/"
            for member in archive.getmembers():
                if member.isdir() or not member.name.startswith(prefix):
                    continue
                if not member.isfile():
                    raise ValueError(f"expected a regular catalog file: {member.name}")
                dest = f"skills/{name}/{member.name[len(prefix):]}"
                files[dest] = (archive.extractfile(member).read(), member.mode)
            if f"skills/{name}/SKILL.md" not in files:
                raise ValueError(f"missing {prefix}SKILL.md")

    version = f"1.0.{timestamp}+g{source[:12]}"
    metadata = {
        "name": "agent-config",
        "version": version,
        "description": f"{len(names)} personal agent skills from the agent-config catalog.",
    }
    files[".claude-plugin/plugin.json"] = ((json.dumps(metadata, indent=2) + "\n").encode(), 0o644)
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as plugin:
        for path, (data, mode) in sorted(files.items()):
            entry = zipfile.ZipInfo(path)
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | (0o755 if mode & 0o111 else 0o644)) << 16
            plugin.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    return result.getvalue(), version, len(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="path to the .plugin ZIP file")
    parser.add_argument("--revision", default="HEAD", help="Git revision to package (default: HEAD)")
    parser.add_argument("--check", action="store_true", help="compare an existing package without writing")
    args = parser.parse_args()
    payload, version, count = build_plugin(args.revision)
    if not args.check:
        # Publish only complete files, and preserve any existing non-matching output.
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
        raise ValueError(f"{args.output} differs from the selected catalog. Use a new output path to rebuild.")
    print(f"{args.output} | agent-config {version} | {count} skills")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as error:
        sys.exit(f"Claude plugin package: {error}")
