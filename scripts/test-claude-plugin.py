#!/usr/bin/env python3
"""Exercise account plugin releases without touching an installed Claude account."""

import json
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
        shutil.copyfile(Path(__file__).with_name(self.script.name), self.script)
        self.bundle = self.root / "release.plugin"
        self.git("init", "-q")
        self.write("skills/skills.manifest", "one\n_collections/group/two # grouped skill\n")
        self.write("skills/one/SKILL.md", "first skill")
        self.write("skills/_collections/group/two/SKILL.md", "second skill")
        self.write("skills/_collections/group/two/scripts/tool", "helper").chmod(0o755)
        self.write("skills/unlisted/SKILL.md", "outside the catalog")
        self.write("drafts/three/SKILL.md", "pending review")
        self.write("rules/one/RULE.md", "local rule")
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
                                                      "skills/two/SKILL.md", "skills/two/scripts/tool"})
            self.assertEqual(json.loads(plugin.read(".claude-plugin/plugin.json"))["name"], "agent-config")
            self.assertEqual(plugin.read("skills/one/SKILL.md"), b"first skill")
            self.assertEqual(plugin.read("skills/two/scripts/tool"), b"helper")
            self.assertTrue(plugin.getinfo("skills/two/scripts/tool").external_attr >> 16 & 0o100)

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

    def test_invalid_catalog_creates_no_package(self):
        for manifest in ("one\n_collections/group/one", "missing", "../drafts/three"):
            with self.subTest(manifest=manifest):
                self.write("skills/skills.manifest", manifest)
                self.commit()
                self.package(success=False)
                self.assertFalse(self.bundle.exists())


if __name__ == "__main__":
    unittest.main()
