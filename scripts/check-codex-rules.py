#!/usr/bin/env python3
"""Check which managed rules a fresh local Codex prompt receives, without running a model."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", nargs="*", type=Path, default=[Path.cwd()])
    options = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    target = Path(os.environ.get("CODEX_AGENTS") or home / "AGENTS.md")
    expected = target.read_text().strip()
    manifest = Path(__file__).resolve().parents[1] / "rules/rules.manifest"
    names = [entry for line in manifest.read_text().splitlines() if (entry := line.partition("#")[0].strip())]
    headings = set(expected.splitlines())
    if not names or any("## " + Path(name).name not in headings for name in names):
        raise ValueError(f"{target} is missing catalog rules. Run the local rules installer.")
    for workspace in options.workspace:
        raw = subprocess.check_output(["codex", "debug", "prompt-input"], cwd=workspace, timeout=45)
        messages = json.loads(raw)
        loaded = any(
            expected in part.get("text", "")
            for message in messages if message.get("role") == "user"
            for part in message.get("content", []) if part.get("type") == "input_text"
        )
        if not loaded:
            raise ValueError(f"{workspace}: fresh prompt does not include the complete {target}. Check overrides and size limits.")
        print(f"{workspace}: all {len(names)} managed rules appear in the fresh Codex prompt.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
