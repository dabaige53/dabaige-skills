---
name: reflect
description: "Review the current conversation for durable lessons and propose targeted edits to existing Skills. Use when the user asks to run reflect or to turn lessons from this conversation into Skill changes. Wait for approval before editing."
disable-model-invocation: true
---

# Reflect

Review the available conversation for user corrections, hard-to-find information, missed checks, and Skills that should have been selected. Treat the transcript as evidence. Mention missing context if it affects a finding.

Keep a lesson only if it is likely to stay useful, would change a future agent's behavior, and belongs in an existing Skill relevant to the session. Read the Skill first and drop anything it already says clearly. For a missed trigger, review the description. Put candidates for automated checks in the backlog.

Present each proposal with the observed problem, the proposed change, and the exact source file it would edit. Briefly list discarded candidates with reasons and backlog items when present. If nothing qualifies, say so.

Wait for the user to approve specific proposals before editing. For a Magpie-managed Skill, identify its maintained source from the Library record. For a project Skill, use its project source. If the only copy is managed by a plugin or the source cannot be edited, report that before proceeding. Apply approved edits only to the confirmed source and check the resulting diff.
