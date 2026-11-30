---
name: change-impact
description: Trace a change across code, assets or operating instructions when another screen, recording, published image or runbook may reproduce the behavior being changed. Use for implementation or impact review when those consumers could drift.
---

# Change impact

Start with the behavior that changed. Search for its implementation, callers and the words a user or operator sees. Follow relevant generators to the outputs people actually use. A tutorial can draw the same control under a different name, and a recording can preserve an older version even when its player still works.

Where two consumers need the same appearance or rule, look for a shared implementation. Preserve each caller’s behavior. A tutorial can reuse a live button’s appearance and still be inert. Verify the affected paths in the states that expose the difference. For a generated guide, inspect the scene that depicts the change.

When ordinary search would repeatedly miss a relationship, leave one brief note beside the source. Name the consumer, explain what could go stale and give a concrete check. For example, a widget layout change may require comparing the final scene of its setup video with the installed widget. Reuse an existing note. Remove it once a shared source or automatic check covers that relationship.

Keep edits within the requested scope. In a review, give the evidence and the affected consumer’s next check. When evaluating this skill on comparable changes, count missed consumer updates, unnecessary checks and minutes spent maintaining notes. Keep the guidance where it catches a real omission at an acceptable upkeep cost.
