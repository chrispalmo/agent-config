---
name: design-tool
description: Compare and tweak complete design options inside a running application using temporary shared design controls, then retain the selected implementation and remove experiment-owned code. Use only when the user explicitly invokes design-tool for live experimentation; structured review uses design-review and the same controls.
disable-model-invocation: true
---

# Design tool

Use this skill only when the user explicitly invokes design-tool for live experimentation.

Use only when the user explicitly invokes design-tool. Set up a bounded live experiment in the actual application. A standalone session is usually one change with several meaningful complete options; it need not create a multi-change review. Its value is experimenting with real content, routes, and interactions. If a structured review already provides that context, reuse it rather than creating a redundant live view. Floating placement by itself does not add live integration.

Read and apply the [shared design controls](../design-review/references/footer.md). They own change/option state, navigation, tweak controls, placement, feedback, approval snapshots, and export. Design-review reads that same authority directly; it does not automatically invoke this explicit-only entry point.

Mount the shared drawer into the app's existing components and visual system. Supply meaningful options and controls that visibly update the actual design. Use the shared contract for placement, navigation, feedback and persistence; do not add a second chooser alongside an existing review drawer.

Use a dedicated worktree when substantial temporary code needs isolation; a small comparison can stay in the workspace. Record experiment-owned files, routes, assets, storage keys, and identifiers as they are introduced. Keep chosen and unrelated product UI distinct from the experiment controls.

Provide a usable preview and invite selection or targeted feedback. Preserve already-authorized implementation steps; design selection does not grant publication or deployment authority.

Bake the chosen design and approved values into normal product code. Resolve required approval comments, verify important states and viewport sizes, and report remaining choices honestly. Remove experiment-owned controls, unchosen candidates, temporary assets, tuning APIs, storage keys, and debug hooks within the authorized scope, preserving the decision record and unrelated work. Search source and relevant production output for recorded identifiers and repair stale guidance.

Carry forward authorized merge, publish, deployment, or worktree cleanup once its prerequisites pass. Use the shared contract's validation cases that apply to the integration.
