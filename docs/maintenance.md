# Maintaining agent guidance

Keep useful instructions small, internally consistent, and tied to observed needs. Change canonical source guidance first; generated installations are separate artifacts. Personal preferences remain deliberate choices rather than targets for automatic simplification.

The user requested an instruction, workflow, and maintenance audit. Harness compatibility and installer integrity are deferred until the next harness switch. An [initial bounded seven-skill behavioral pilot](audits/evidence/2026-10-23-skill-pilot/README.md) is complete; broader longitudinal behavioral evaluation remains deferred. Findings and the action queue live in the [audit report](audits/2026-10-07-instruction-and-workflow-audit.md). The accepted instruction and workflow redesign is implemented; the report records its evidence and closeout.

A later [selected native Claude/Cursor compatibility check](audits/evidence/2026-10-23-native-compatibility/README.md) covers explicit invocation, resource reads, two owned precedence cases and isolated install/uninstall preservation. Helper execution in the tested read-only modes, complete counter coverage and the broader compatibility/installer audits remain unverified by that pass.

The [4 November design-installation check](audits/evidence/2026-11-04-design-installation.json) also verified native Codex and Cursor skill/reference reads after global installation. Its Cursor discovery gap outside the home directory was subsequently resolved by a managed global context hook; [two fresh external-workspace checks](audits/evidence/2026-11-04-cursor-global-rules.json) observed startup guidance, reference access, and correct scoped-rule selection. Claude native access was unavailable, while its installed files and generated links passed checks. These bounded results do not complete the broader compatibility audit.

The [bounded activation-signal comparison](audits/evidence/2026-10-23-batch5-activation/README.md) reuses those receipts and checks retained payloads against maintained archive adapters. It found no dedicated activation counter or payload-loss defect requiring repair. Documented native telemetry exports remain unvalidated locally; file reads and startup inventory do not establish complete usage counts. No continuous collector or longitudinal programme was started.

On 28 November 2026 the local Claude Code file check passed for all 24 catalog skills. The signed-in Claude Desktop chat showed only bundled skills. After the [account plugin installation](../README.md#claude-chat-and-cowork), Claude listed all 24 and offered `/project-audit` in a fresh chat and `/decision-criteria` in the original chat. These observations establish account discovery. Helper execution depends on the tools available in each session.

On 29 November 2026, five fresh local Codex prompts included the complete installed guidance, including the addressing and conversation-numbering rules. A retained chat had received both and used ordinary bullets in its final reply. The installer separately omitted file-scoped Codex rules and resolved a custom Codex profile to the default profile’s rules file. The installer tests cover both repairs. Use the [native Codex prompt check](../scripts/check-codex-rules.py) in the affected workspace when a reply suggests missing guidance.

On 30 November 2026, a signed-in Claude Pro account enrolled in the public Git marketplace with **Sync automatically** enabled. After release 2.1.2 reached GitHub, a normal Claude app reload exposed the revised rules skill description in a fresh command picker. No manual update or repeat upload was needed. Release 2.1.3 reconciled the local and published catalogs at 26 skills and 12 rules. After checking for updates in Claude and disabling the superseded uploads, a fresh chat offered one command each for `/change-impact`, `/security-review`, `/project-audit` and `/agent-config-rules`, all from the Git plugin. Disable an old upload after verifying its skills are available from the repository.

## Authority

| Subject | Canonical source |
| --- | --- |
| Available skills and rules | [Skill catalog](../skills/skills.manifest), [rule catalog](../rules/rules.manifest) |
| Package membership | [Package catalog](../skills/packages.manifest) |
| Shared operating guidance | [Repository agent guide](../AGENTS.md) |
| Instruction and workflow findings | [Audit report](audits/2026-10-07-instruction-and-workflow-audit.md) |
| Installation behavior | [Installer](../scripts/install.sh) |
| Cloud setup | [Cloud guide](../scripts/cloud/README.md) |

Do not add a second task ledger for the audit. Update the report's action queue when implementation or deferred work changes. A future project-management backend decision may replace that queue; migrate it once rather than maintaining both.

## Scope and completion

Treat a requested maintenance change as an outcome across its affected dependencies. Trace the changed name, path, behavior, or ownership through canonical sources, catalogs/packages, active documentation, references/templates, relevant checks, and authorized installed copies. Use the existing layout and the collection rules in [AGENTS.md](../AGENTS.md). Remove resulting obsolete wrappers and empty source directories in the same change; inspect the local filesystem because Git does not track empty directories. Keep intentional fixtures and unrelated work.

When the request depends on prior work or several plausible source versions, resolve the accepted decision and the relevant current artifact before editing. Distinguish an approved design from its implemented or installed version when they differ. Use relevant retained chat evidence when needed, without making history search a prerequisite for ordinary edits. Update active pointers; preserve dated evidence and use a verified historical reference for a retired artifact where a historical link must remain usable.

Inspect existing changes and reconcile shared records before writing. Carry forward authority already given in the current task, including installation or synchronization, without asking the user to repeat it. Use the narrowest supported installation that completes the requested change. Package and single-skill installs preserve other skills, including retired members; remove authorized retired copies through the ownership-aware helper in [scripts/common.sh](../scripts/common.sh), or use a full install when the entire source state is authorized. Do not install unrelated pending edits merely to prune one retired skill.

## Checks for source changes

Use a Python virtual environment for validation dependencies: `python3 -m venv .venv`, activate it with `. .venv/bin/activate`, then run `python3 -m pip install -r requirements-dev.txt`. Run these checks after changing a skill, rule, catalog, or package:

```bash
python3 scripts/check-content.py
python3 scripts/test-content.py
python3 scripts/test-rule-references.py
python3 scripts/test-cursor-rule-context.py
python3 scripts/test-external-skills.py
python3 scripts/test-claude-plugin.py
./scripts/test-install.sh
git diff --check
```

For Claude Chat and Cowork, verify the [published Git marketplace and account enrollment](../README.md#claude-chat-and-cowork). The package test covers the catalogs, supporting files and path-scoped instructions. Compare the generated files with the published default branch. Check the version and command suggestions in Claude to verify account delivery.

For design-review runtime, release or updater changes, also run `python3 scripts/test-design-review-template.py`. It checks immutable release/source agreement, consumer-file preservation, dry runs, conflicts, rollback and interruption recovery. Follow the [template release procedure](../skills/_collections/design/design-review/references/template-updates.md) when runtime assets change; skill prose and authoring-helper edits do not themselves require a new template release.

The [content check](../scripts/check-content.py) validates registered and unregistered source artifacts, duplicate paths and basenames, YAML syntax and duplicate keys, metadata identity and boolean types, paired cross-harness invocation controls, draft separation, scoped-rule metadata, collection/package agreement, collections with at least two members, empty source folders, and canonical compatibility shims. It checks that explicit-only descriptions state activation, but cannot establish full prose semantics, every prose link, external facts, harness discovery, or agent behavior. Installed resource copies and managed retirement are covered by the installer tests. The [rule-reference suite](../scripts/test-rule-references.py) also checks generated link paths, target selection, refresh/retirement, uninstall, and foreign-file boundaries using temporary roots. The [Cursor context suite](../scripts/test-cursor-rule-context.py) checks fallback context, scoped-rule routing, ancestor deduplication, hook preservation, destination overrides, ownership clashes, and uninstall. The existing installer tests remain a regression baseline; running them does not complete the deferred installer audit.

Read the affected skill together with its related rules and templates. Check that descriptions and body triggers agree, existing authorization carries forward, explicit user intent wins, and concrete completion conditions are stated. Ask whether each added step prevents an observed failure or merely prescribes ceremony. Keep uncertainty and proposed decisions visible; do not claim behavioral gains from a static review.

When changing a workflow repeated in templates or reference documents, update every applicable copy in the same change. Prefer one procedural authority with small pointers elsewhere. Preserve established user preferences unless the user asks to change them.

## Review triggers

| Trigger | Work to perform |
| --- | --- |
| A recurring unnecessary stop, missed instruction, duplicated document, or false completion | Capture the prompt context, conflicting instruction, and consequence; make the smallest justified correction. |
| Skill or rule change | Run source checks and review affected rules, reference documents, and templates together. |
| Workflow or backend change | Choose one authority for tasks, handoff, decisions, and evidence; document migration and reversal before adoption. |
| Next harness switch | Resume the deferred compatibility and installer audits, including resource resolution, metadata semantics, built-in collisions, scoped rules, cloud setup, and install/uninstall lifecycle. |
| Behavioral evaluation explicitly resumed | Compare representative tasks with existing, minimal, and revised guidance; use repetitions for ambiguous differences. |

For continued maintenance, review instruction usefulness after roughly three months of active use or sooner when repeated friction appears. This is a suggested review cadence, not a scheduled automation or a requirement to interrupt unrelated work.

## External assumptions

Record evidence at the time it is checked. A supported claim needs a source, version or environment, verification method, and review trigger. Documentation supports documented behavior; runtime checks support observed behavior. Neither proves effectiveness by itself.

| Assumption | Evidence status | Next review |
| --- | --- | --- |
| Cross-harness discovery paths, precedence, and metadata semantics | Selected native Claude/Cursor invocation/resource cases checked; full counter coverage, Codex/cloud and broader precedence remain unverified | Observed mismatch, relevant harness change or next harness switch |
| Broad local/cloud installation and upgrade integrity | Selected isolated lifecycle/resource/foreign-preservation cases checked; broader local/cloud integrity remains deferred | Next harness switch |
| Instruction revisions improve agent outcomes | Hypotheses from static inspection | When behavioral evaluations resume |

Keep this small table until a compatibility review warrants a detailed support matrix. Do not turn dates into unconditional instructions to research or edit files before unrelated work. The existing bundled-name inventory and cloud guidance will be refreshed with the deferred harness review.

## Completion of a maintenance change

Record the concrete problem, changed instruction, checks run, and remaining limitations in the existing authoritative record. Show the source diff and inspect the final affected tree and references. If installation was authorized, compare the affected installed entrypoints, resources, and ownership paths with source and verify retirements. If publication was authorized, verify the intended changes reached the remote and report any relevant work still local. Name the actual scope of completion: source saved, installed, committed, or pushed. A passing suite or matching branch tips does not prove that uncommitted or untracked work is published.

Installing globally, adopting a new backend, and publishing still require authority from the user's request and applicable repository rules; existing authority carries forward. Report a concrete unmet prerequisite instead of stopping at an unqualified completion claim. No extra approval is needed for routine consistency repairs within an authorized change.

Skills owned by another repository use the opt-in [external-source flow](external-skills.md). Keep their content and validation in the owning repository, and local source configurations outside this repository. Use its focused lifecycle suite for external installer changes alongside the existing catalog/rule regressions. Do not treat a default install or matching Git tips as evidence that an external skill was refreshed.
