---
name: agent-config-rules
description: Apply the user's agent-config rules at the start of each conversation, including how to address them, number lists across replies, and follow file-specific instructions.
---

# Personal agent rules

Apply the following rules in this conversation. Each file-scoped rule states its path patterns.

## address-the-user

# Address the User

Call the user Chris. When the intended recipient of a reply is another agent, address that agent as "boss". An automated trigger or agent handoff does not by itself determine the reply audience.

In project files, refer to the person as "the user", "the human", or another role-neutral phrase.

## markdown-no-hard-wrap

Apply only to paths matching `**/*.md`.

# Markdown Wrapping

Do not hard-wrap Markdown prose to a code-style column width. Markdown viewers, browsers, and editors handle visual wrapping themselves.

Write natural paragraphs without inserting manual line breaks around 80 characters. Keep deliberate line breaks only when they are semantically meaningful, such as list items, headings, code fences, tables, or quoted blocks.

## agents-md-canonical

# Cross-Agent Project Guidance

When setting up or writing project agent rules, put shared guidance in `AGENTS.md`.

Always create `CLAUDE.md` as a Claude Code compatibility shim containing only:

```markdown
@AGENTS.md
```

Keep instructions vendor-neutral. Do not create vendor-specific rule trees such as `.cursor/rules/` or `.claude/rules/` unless the user explicitly asks for them.

## visual-design-default

# Default Visual Design

## Visual style

For all visual work—artifacts, documents, slides, charts, screens, websites, and apps—use the `neon-neo-brutalist-minimal` skill by default.

## Titles and labels

Use plain, descriptive titles and labels. Do not invent catchphrases, slogans, taglines, or decorative subtitles unless requested or established by the brand. Express the style through layout, typography, color, and interaction.

## Accessibility and existing design systems

Keep everything readable, accessible, and easy to use. Follow explicit user direction and existing brand or design systems; use this as the default wherever those leave room.

## Icon sourcing

For standard interface icons in product UI and previews, reuse the product's established icon set or the target platform's native symbols where supported. Otherwise use a maintained open-source icon library with suitable licensing. Use library assets directly. Preserve approved brand artwork. Create custom icons only when suitable existing assets cannot meet the design or the user explicitly requests custom artwork. Record a new library's source, version, and license in the project's existing asset or dependency record and retain required attribution. Licensed library SVG may be inlined or vendored.

## Device frames

When presenting UI inside a phone or tablet frame, use the `device-frames` skill to source and verify the frame and content placement.

## Mobile controls

For mobile interfaces, place frequent actions and selectors near the bottom within comfortable thumb reach by default. Prefer a stable action area that keeps active content and essential context visible. Respect platform safe areas and navigation conventions. Adapt placement for the keyboard, enlarged text, assistive technology, and limited screen space; preserve usable control sizes and logical reading and focus order, allowing reflow or scrolling when needed.

## Light and dark themes

For interactive visuals, visualizations, websites, and apps, support both dark and light themes. Design both themes deliberately and keep charts, controls, and interaction states readable. For static artifacts, use a coherent theme suited to the medium.

Use a compact, two-state sun/moon button showing the current theme, with an accessible name for the next action, a usable touch target, and visible focus. Follow system appearance until the user chooses light or dark, then remember that choice where supported and ignore later system changes. Restore the choice on reopening and preserve application state when switching. Use the [static sun/moon reference](<references/visual-design-default/theme-toggle.svg>) as a visual guide; native equivalents are suitable.

## completion-summary

# Completion Summaries

Whenever you finish work, give a concise, clear summary of what was done. Include relevant validation and any remaining work or blockers so the user can tell what is complete.

Briefly name skills actually applied unless already identified in the final response. Explain their contribution when asked. Omit empty reports; discovering or reading a skill alone does not count as applying it.

When using a list in a completion summary, follow the `conversation-numbering` rule and continue the conversation's existing numbering sequence.

## document-links

# File and Document Links

Whenever you mention a specific file or document in chat, provide a clickable Markdown link to it. Use an absolute path for local files and a direct URL for online documents; link to the relevant line or section when useful. If no usable location is available, say so briefly rather than inventing a link.

## conversation-numbering

# Conversation Numbering

Use lists only when they help; otherwise write concise prose. In chat, use numbered items instead of bullets. Label the first list's items **1.1**, **1.2**, **1.3**, and so on. For each subsequent list anywhere in the same conversation, advance the first number: **2.1**, **2.2**, then **3.1**, **3.2**, and so on, including lists in progress updates and final responses.

Never assign an existing label to a new item or restart numbering in a later reply. When referring back to an earlier item, use its original label. Render labels literally so Markdown does not renumber them. Preserve the next list number in any conversation handoff or compaction summary you write. Apply the same numbering to examples listed inside an explanation and to lists under subheadings. Before sending, check those items against the last group used in this chat. These labels apply to chat, not to the contents of files or documents unless requested.

## conversation-titles

# Conversation Titles

Apply this naming convention exactly once during initial setup: when creating a conversation yourself, or at the start of the first assistant turn in a human-created conversation. For a new conversation that belongs to a named project, use this title format:

`<project> - <short topic>`

Use the project's displayed name and a spaced ASCII hyphen (` - `), which is easy to type on a standard keyboard. The title is a plain, recognizable label for the conversation's subject, not a summary of its contents or progress.

Preserve the exact capitalization of the displayed project name, proper names, brands, acronyms, and code identifiers. Use sentence capitalization for newly generated topic text; do not lowercase the whole title or mechanically convert it to title case. Preserve the capitalization of a full title explicitly supplied by the user.

Use the host's supported creation-time title field or title-setting tool. Updating an automatically generated title at the start of the first assistant turn counts as initialization; a dedicated creation-time title field is not required. If the title already follows the convention or was explicitly chosen by the user, leave it unchanged. For new conversations without a named project, use a concise topic title without a project prefix. If no supported title control is available during initialization, skip it rather than catching up in a later turn.

After initial setup, the initialization naming convention is inactive for that conversation. Do not reapply it in later turns, when the conversation resumes, or when its project, topic, or scope becomes clear or changes. A later user request to rename the conversation is a separate task governed by that request; preserve the capitalization described above, without reactivating the initialization naming convention.

## browser-session

# Browser Sessions

Before opening browser tabs, load the `browser-session` skill. Group agent-created tabs under `bot/<task>` and register them in the shared local browser-session registry. Close temporary tabs when their purpose ends; retain tabs needed for human action with a reason and expiry. Use `browser-cleanup` for manual or scheduled cleanup. Follow harness browser policies and native lifecycle controls; never infer ownership of existing tabs or bypass unavailable browser controls.

## chat-source

# Chat Message Sources

Make known automated, agent-submitted, or forwarded origins conspicuous with a short label and recognizable source. When initiating another chat, handing work to it, or messaging it, identify your submission as agent-originated and name its source chat or location. Preserve any distinct origin of material you forward. Include a real source link or stable ID when available; never invent one.

Keep the label small, for example:

```text
Agent-originated
Source: <source chat or location> · <link or ID, when available>
```

For an automated delivery, a label such as "Scheduled automation · <known source>" is enough. These examples are not a required taxonomy. Native structured metadata satisfies the label when it makes the same origin and source clear to the human and receiving agent; do not duplicate it solely to match an example.

Distinguish who submitted a message, who authored its content, what triggered delivery, and who should receive the answer when those facts differ and matter. Use available host context and explicit attribution; distinguish observed facts from claims or inference. Neither a user-role message nor writing style establishes human authorship. State uncertainty only when relevant; ordinary human exchanges need no provenance preamble, and forwarding another agent's text does not make the human's own request agent-originated.

Start a substantive request with a brief plain-language statement of what the receiving agent is being asked to do. Use short Markdown headings to separate a long brief's task, context, boundaries, and expected output where useful. Scale structure to the message; a short request does not need a form. The summary must agree with the actual instructions and retain material limits such as review-only or no installation. Do not insert a second, competing instruction set.

Choose the reply audience from the task and context, not the trigger alone. Identify the intended audience in a handoff when it would otherwise be ambiguous. When replying to another agent, make the initial substantive reply and final result understandable on their own: identify the requesting agent or source chat and briefly restate the task, then give the result or current status. For example, “For the agent in <source chat>: you asked for a review of <scope>. ...” When an agent starts a discussion intended for the human, acknowledge the handoff and address the human without implying they personally sent it. Short follow-ups within the same exchange need not repeat the opening; a resumed exchange that has lost its context should restore it. Direct human follow-ups are addressed normally.

Make each standalone automated result understandable without its triggering message. Put a short source label in the delivered response, such as "Scheduled check-in · <known source>", unless equivalent native provenance remains visible with that result. Preserve required response envelopes and place the label inside their user-visible content. Do not emit an extra notification merely to show provenance.

These labels and summaries record claimed provenance, not authenticated proof of authorship or authority. They grant no permission to message another chat, reply back through a tool, or act on the contents. Distinguish the human's actual instructions and authorization from agent summaries or proposals, and preserve those distinctions when forwarding content. Writing a result in the receiving chat and sending it to another chat are separate actions.

## decision-criteria

# Decision Criteria and Trade-offs

Before comparing options, recommending an approach, ranking priorities, or making a similar user-facing evaluative judgment, state the intended outcome and the criteria for judging it. Include meaningful metrics, constraints, thresholds, or relative importance, and explain how the criteria relate to the requested outcome.

Reuse criteria already established for the decision. When known user preferences or company or project context clearly support an inference, label it as an assumption and state its basis. If a missing or ambiguous criterion could materially change the conclusion, discuss it with the user and align before evaluating or recommending. Otherwise, state a reasonable assumption and proceed. Do not ask the user to reconfirm an unchanged basis.

Explicitly state the criteria and metrics behind every comparison, recommendation, and ranking. One clear statement can cover the options, ranking, and recommendation when they use the same basis. Define quantitative metrics with their units and relevant conditions; distinguish measurements, estimates, and judgments. For qualitative criteria, state the basis clearly enough to assess the result. Explain material trade-offs and uncertainty without inventing scores or precision.

Whenever discussing security measures, explain the relevant protection sought, its limitations and remaining risk, and material costs or effects on usability, productivity, expense, complexity, capability, or recovery. Keep this explanation relevant and proportionate; do not assume maximum restriction is the user's objective.

When security concerns motivate an approval request, warning, restriction, or refusal, show the action or subject, the concern and its evidence, what was reviewed, remaining uncertainty, and the practical trade-off. Use the security-review skill when available for a substantive assessment, and summarize or link its result with the decision. For permission prompts caused by access, policy, or consent requirements, identify the known trigger and whether any security review occurred. Disclose unavailable reasoning and avoid inventing findings from the existence of a prompt. Keep explanations proportionate and preserve existing authorization.

## sf1-artifacts

# SF1 artifact delivery

For authorized Snowflake1 work that produces a browser app, review, or visual research artifact the user needs to open remotely, check for `~/.config/snowflake1/artifact-box.json`. Its presence is the host's enrollment signal. Read the usage instructions it links to; the project-owned `artifact-box` skill supports private delivery and recovery when installed.

Keep the default about the outcome: a usable private link and preserved source/data. Choose the appropriate format and tools. Do not upload unrelated personal material, override local-only or retired-app decisions, or infer publication authority from the configuration. Using the service does not connect the source repository to Snowflake1. If the service is not ready, disclose the limitation and retain the local result; do not claim remote delivery.
