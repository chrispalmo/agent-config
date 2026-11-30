#!/usr/bin/env python3
"""Refresh Claude's Git marketplace from the staged catalog or install its local commit hook."""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ".claude-plugin/marketplace.json"
PLUGIN = "dist/claude/agent-config"
INPUTS = ["skills", "rules", "scripts/package-claude-plugin.py", "scripts/rule-references.py"]
HOOK = b"""#!/bin/sh
# managed-by: chrispalmo/agent-config/claude-marketplace
script=scripts/update-claude-marketplace.py
if test -f "$script"; then exec python3 "$script" --from-hook; fi
"""


def git(*args, data=None, env=None, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, input=data, stdout=subprocess.PIPE, check=check, env=env)


def hook_path():
    return Path(os.fsdecode(git("rev-parse", "--path-format=absolute", "--git-path", "hooks/pre-commit").stdout.strip()))


def remove_hook():
    if git("config", "--get", "core.hooksPath", check=False).returncode == 0:
        return
    path = hook_path()
    if not path.is_symlink() and path.is_file() and path.read_bytes() == HOOK:
        path.unlink()
        print(f"Removed the managed Claude marketplace hook at {path}")


def install_hook():
    if git("config", "--get", "core.hooksPath", check=False).returncode == 0:
        raise ValueError("core.hooksPath is configured. Call scripts/update-claude-marketplace.py --from-hook from the existing pre-commit hook.")
    path = hook_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != HOOK)):
        raise ValueError(f"existing hook preserved: {path}. Call scripts/update-claude-marketplace.py --from-hook from that hook.")
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=path.parent) as staged:
            staged.write(HOOK)
            staged.flush()
            os.chmod(staged.name, 0o755)
            os.link(staged.name, path)
    if not os.access(path, os.X_OK):
        raise ValueError(f"hook is not executable: {path}")
    print(f"Claude marketplace commit hook installed at {path}")


def catalog_remote():
    urls = ("https://github.com/chrispalmo/agent-config", "git@github.com:chrispalmo/agent-config",
            "ssh://git@github.com/chrispalmo/agent-config")
    for remote in ("origin", "upstream"):
        result = git("config", "--get", f"remote.{remote}.url", check=False)
        if result.returncode == 0 and result.stdout.decode().strip().removesuffix(".git") in urls:
            return remote
    return None


def public_catalog_branch(remote):
    # The Split worktree and public marketplace share a Git directory. Only a
    # branch descended from the published marketplace should refresh that catalog.
    base = git("merge-base", "HEAD", f"refs/remotes/{remote}/main", check=False)
    if base.returncode:
        return False
    return bool(git("ls-tree", base.stdout.strip().decode(), "--", INDEX).stdout)


def refresh():
    for script in INPUTS[2:] + ["scripts/update-claude-marketplace.py"]:
        if git("diff", "--quiet", "--", script, check=False).returncode:
            raise ValueError(f"stage the intended builder version before generating the catalog: {script}")
    tree = git("write-tree").stdout.decode().strip()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        built = work / "release"
        subprocess.run([sys.executable, ROOT / "scripts/package-claude-plugin.py", "--revision", tree,
                        "--marketplace", built], check=True, stdout=subprocess.DEVNULL)
        isolated = dict(os.environ, GIT_INDEX_FILE=str(work / "index"))
        git("read-tree", tree, env=isolated)
        old = git("ls-files", "-z", "--", INDEX, PLUGIN, env=isolated).stdout
        git("update-index", "--force-remove", "-z", "--stdin", data=old, env=isolated)
        entries = []
        for file in sorted(built.rglob("*")):
            if file.is_file():
                mode = b"100755" if file.stat().st_mode & 0o111 else b"100644"
                blob = git("hash-object", "-w", "--stdin", data=file.read_bytes()).stdout.strip()
                entries.append(mode + b" " + blob + b"\t" + os.fsencode(file.relative_to(built)) + b"\0")
        git("update-index", "-z", "--index-info", data=b"".join(entries), env=isolated)
        diff = git("diff", "--cached", "--binary", "--no-renames", "--no-ext-diff", "--no-textconv",
                   tree, "--", INDEX, PLUGIN, env=isolated).stdout
        if diff:
            git("apply", "--index", "--binary", "--whitespace=nowarn", "-", data=diff)
            print("Staged the Claude marketplace with this catalog change.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--install-hook", action="store_true", help="enable automatic catalog updates in this clone")
    mode.add_argument("--remove-hook", action="store_true", help="remove this clone’s managed publisher hook")
    mode.add_argument("--setup-for-clone", action="store_true", help="enroll a published catalog checkout during full setup")
    mode.add_argument("--from-hook", action="store_true", help="update only eligible commits on marketplace branches")
    mode.add_argument("--staged", action="store_true", help="generate and stage the marketplace from the Git index")
    args = parser.parse_args()
    if args.install_hook:
        install_hook()
    elif args.remove_hook:
        remove_hook()
    elif args.staged:
        refresh()
    elif args.setup_for_clone:
        if (ROOT / ".git").exists() and catalog_remote():
            try:
                install_hook()
            except ValueError as error:
                print(f"Claude marketplace hook skipped: {error}", file=sys.stderr)
    else:
        remote = catalog_remote()
        if remote and git("diff", "--cached", "--quiet", "--", *INPUTS, check=False).returncode:
            if public_catalog_branch(remote):
                refresh()
            else:
                print(f"Claude marketplace skipped this branch. To sync these edits, fetch {remote} and submit "
                      f"the selected catalog changes on a branch based on {remote}/main.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Claude marketplace: {error}")
