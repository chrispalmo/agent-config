#!/usr/bin/env python3
"""Exercise account plugin releases without touching an installed Claude account."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


class ClaudePluginTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.script = self.root / "scripts/package-claude-plugin.py"
        self.script.parent.mkdir()
        # Include sibling modules imported by the repository's rule renderer.
        for helper in Path(__file__).resolve().parent.glob("*.py"):
            if not helper.name.startswith("test-"):
                shutil.copyfile(helper, self.script.parent / helper.name)
        self.publisher = self.script.parent / "update-claude-marketplace.py"
        self.bundle = self.root / "release.plugin"
        self.git("init", "-q")
        self.write("skills/skills.manifest", "one\n_collections/group/two # grouped skill\n")
        self.write("skills/one/SKILL.md", "first skill")
        self.write("skills/_collections/group/two/SKILL.md", "second skill")
        self.write("skills/_collections/group/two/scripts/tool", "helper").chmod(0o755)
        self.write("skills/unlisted/SKILL.md", "outside the catalog")
        self.write("drafts/three/SKILL.md", "pending review")
        self.write("rules/rules.manifest", "one\nmarkdown\n")
        self.write("rules/one/RULE.md", "---\nname: one\nalwaysApply: true\n---\nCall the human by name.")
        self.write("rules/markdown/RULE.md", '---\nname: markdown\nalwaysApply: false\nglobs: "**/*.md"\n---\n[Example](references/example.txt)')
        self.write("rules/markdown/references/example.txt", "example")
        self.write("rules/unlisted/RULE.md", "private test file")
        self.commit()

    def write(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")
        return target

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=self.root, text=True).strip()

    def commit(self):
        self.git("add", "skills", "drafts", "rules")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def package(self, *args, success=True):
        result = subprocess.run([sys.executable, self.script, self.bundle, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_catalog_and_resources_from_committed_revision(self):
        self.write("skills/one/SKILL.md", "uncommitted edit")
        self.write("skills/one/scripts/local-only", "untracked file")
        self.package("--check", success=False)
        self.assertFalse(self.bundle.exists())
        self.package()
        self.package("--check")
        with zipfile.ZipFile(self.bundle) as plugin:
            self.assertEqual(set(plugin.namelist()), {".claude-plugin/plugin.json", "skills/one/SKILL.md",
                                                      "skills/two/SKILL.md", "skills/two/scripts/tool",
                                                      "skills/agent-config-rules/SKILL.md",
                                                      "skills/agent-config-rules/references/markdown/example.txt"})
            self.assertEqual(json.loads(plugin.read(".claude-plugin/plugin.json"))["name"], "agent-config")
            self.assertEqual(plugin.read("skills/one/SKILL.md"), b"first skill")
            self.assertEqual(plugin.read("skills/two/scripts/tool"), b"helper")
            self.assertTrue(plugin.getinfo("skills/two/scripts/tool").external_attr >> 16 & 0o100)

    def test_marketplace_and_zip_offer_identical_content_and_scoped_rules(self):
        self.package()
        output = self.root / "marketplace"
        subprocess.run([sys.executable, self.script, "--marketplace", output], check=True, capture_output=True)
        index = json.loads((output / ".claude-plugin/marketplace.json").read_text())
        descriptor = index["plugins"][0]
        directory = output / descriptor["source"]
        with zipfile.ZipFile(self.bundle) as plugin:
            actual = {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob("*") if p.is_file()}
            self.assertEqual(actual, {name: plugin.read(name) for name in plugin.namelist()})
        self.assertEqual(json.loads(actual[".claude-plugin/plugin.json"])["version"], descriptor["version"])
        instructions = actual["skills/agent-config-rules/SKILL.md"].decode()
        self.assertIn("Call the human by name.", instructions)
        self.assertIn("Apply only to paths matching `**/*.md`.", instructions)
        self.assertIn("(<references/markdown/example.txt>)", instructions)
        self.assertNotIn("private test file", instructions)
        self.write("rules/one/RULE.md", "---\nname: one\nalwaysApply: true\n---\nRevised account rule.")
        self.commit()
        self.package("--check", success=False)

    def test_stale_release_preserved_and_old_revision_reproducible(self):
        original = self.git("rev-parse", "HEAD")
        self.package()
        saved = self.bundle.read_bytes()
        self.write("skills/one/SKILL.md", "revised skill")
        self.commit()
        self.package("--check", success=False)
        self.package(success=False)
        self.assertEqual(self.bundle.read_bytes(), saved)
        self.package("--check", "--revision", original)
        self.bundle.unlink()
        self.package("--revision", original)
        self.assertEqual(self.bundle.read_bytes(), saved)

    def publish(self, *args, success=True):
        result = subprocess.run([sys.executable, self.publisher, *args], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_commit_hook_releases_the_staged_change_and_skips_private_history(self):
        self.publish("--staged")
        self.git("add", "scripts")
        self.git("commit", "-qm", "initial public marketplace")
        initial = self.git("rev-parse", "HEAD")
        version_path = "dist/claude/agent-config/.claude-plugin/plugin.json"
        first = json.loads((self.root / version_path).read_text())["version"]
        self.git("update-ref", "refs/remotes/origin/main", initial)
        self.publish("--install-hook")
        hook = self.root / ".git/hooks/pre-commit"
        self.assertTrue(os.access(hook, os.X_OK))
        self.write("skills/one/SKILL.md", "staged new skill")
        self.git("add", "skills/one/SKILL.md")
        self.write("skills/one/SKILL.md", "private unstaged edit")
        remote = "remote.origin.url=https://github.com/chrispalmo/agent-config.git"
        git_with_hook = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                         "-c", "commit.gpgSign=false", "-c", f"core.hooksPath={hook.parent}"]
        direct = [*git_with_hook, "-c", remote, "commit", "-qm"]
        subprocess.run([*direct, "update a public skill"], cwd=self.root, check=True, capture_output=True)
        output = "dist/claude/agent-config/skills/one/SKILL.md"
        self.assertEqual(self.git("show", "HEAD:" + output), "staged new skill")
        self.assertEqual((self.root / "skills/one/SKILL.md").read_text(), "private unstaged edit")
        second = json.loads(self.git("show", "HEAD:" + version_path))["version"]
        self.assertGreater(int(second.split("+")[0].split(".")[2]), int(first.split("+")[0].split(".")[2]))
        self.publish("--staged")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        # Contributors can publish the same staged package from a fork that tracks the catalog.
        self.git("update-ref", "refs/remotes/upstream/main", initial)
        fork = ["-c", "remote.origin.url=https://github.com/example/agent-config",
                "-c", "remote.upstream.url=git@github.com:chrispalmo/agent-config.git"]
        self.write("skills/one/SKILL.md", "contributed change")
        self.git("add", "skills/one/SKILL.md")
        subprocess.run([*git_with_hook, *fork, "commit", "-qm", "update from a fork"], cwd=self.root, check=True, capture_output=True)
        self.assertEqual(self.git("show", "HEAD:" + output), "contributed change")
        # A split checkout shares the same hook but has no published marketplace common ancestor.
        self.git("update-ref", "refs/remotes/origin/main", initial + "^")
        self.write("skills/one/SKILL.md", "local branch edit")
        self.git("add", "skills/one/SKILL.md")
        result = subprocess.run([*direct, "private branch change"], cwd=self.root, check=True, capture_output=True, text=True)
        self.assertIn("branch based on origin/main", result.stderr)
        self.assertEqual(self.git("show", "HEAD:" + output), "contributed change")
        self.publish("--remove-hook")
        self.assertFalse(hook.exists())

    def test_retirement_and_foreign_files_are_preserved_on_failure(self):
        self.publish("--staged")
        self.git("commit", "-qm", "initial marketplace")
        self.write("skills/skills.manifest", "one\n")
        self.git("add", "skills/skills.manifest")
        output = self.root / "dist/claude/agent-config/skills/two/SKILL.md"
        output.write_text("unsaved user edit")
        before = self.git("write-tree")
        self.publish("--staged", success=False)
        self.assertEqual(self.git("write-tree"), before)
        self.assertEqual(output.read_text(), "unsaved user edit")
        self.git("restore", "--", str(output))
        foreign = output.parent / "extra.local"
        foreign.write_text("keep")
        self.publish("--staged")
        self.assertFalse(output.exists())
        self.assertEqual(foreign.read_text(), "keep")
        hook = self.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 0\n")
        self.publish("--install-hook", success=False)
        self.publish("--remove-hook")
        self.assertEqual(hook.read_text(), "#!/bin/sh\nexit 0\n")

    def test_invalid_catalog_creates_no_package(self):
        for manifest in ("one\n_collections/group/one", "missing", "../drafts/three"):
            with self.subTest(manifest=manifest):
                self.write("skills/skills.manifest", manifest)
                self.commit()
                self.package(success=False)
                self.assertFalse(self.bundle.exists())


if __name__ == "__main__":
    unittest.main()
