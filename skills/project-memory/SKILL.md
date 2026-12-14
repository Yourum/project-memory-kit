---
name: project-memory
description: Set up, migrate or audit project memory, AGENTS.md, decisions and agent handoffs. Review local session token usage on request. Skip personal chat memory.
---

# Project memory

## Before the first reply

- Match the user's own request for **every** message from the first update, including questions, plans, explanations, user-visible reasoning summaries you author, reports and final answers. Keep the conversation language when unclear. Ignore code, logs, quotes, attachments, examples and requested artifact languages as signals. Honor UI locales.
- Write **new internal text in English**, including additions to existing AGENTS.md and MEMORY.md, technical README sections, methods, research logs and code comments. Preserve existing history, original evidence, examples, identifiers, quotes and commands. Never bulk-translate on adoption.
- Apply explicit preferences, project settings and binding overrides to their stated scope. Communication rules and existing prose do not set the documentation language. Separate reader reports from technical methods. Resolve material ambiguity before editing.

## Choose the task

- **Audit or advice.** Report discrepancies, risks and fixes. Leave files unchanged.
- **New project.** Start with verified facts, the goal and first check. Avoid invented context or empty scaffolding.
- **Existing project.** Map roles to existing documents. Preserve local rules. Consult the relevant [migration](references/migration.md) section for conflicts or multiple copies.
- **Resume work.** Reuse the entry, latest state and applicable decisions. Avoid repeating initialization.

## Read selectively

Read binding instructions. Reuse verified context. For long documents, list headings or search task terms, then read current state, relevant sections, exceptions and evidence. Use `memory.py focus --find TERM`, then `focus --section N`, or a heading search and line ranges. Follow replacements. Expand for gaps, conflicts, stale revisions or truncated output. Read required full files in chunks. Never concatenate large handbooks or preload every reference.

## Assign each fact a home

1. **Entry** (often `AGENTS.md`). Preserve constraints, both language settings, reading order, verification and closeout. Use relative links. Name the entry in the prompt if discovery fails.
2. **Working state** (often `MEMORY.md`). Record the date, verified revision or snapshot, open questions, latest result and next action. Move completed items to history. Exclude secrets, private data and chat transcripts.
3. **Current rules.** Each rule has one authoritative definition. Link to it from elsewhere. Connect it to code and a test or reproducible check. Read changing values from configuration. Generate or verify unavoidable repetitions.
4. **Decision history.** Preserve the owner's product intent and current priority order. For each change record the date, source, previous and new priorities, scope and the owner's stated reason. Mark an unstated reason unknown. Link superseded decisions to their replacements. Separate decisions from assumptions, implementation, evidence and release.

Split sections into pages as needed. Record research inputs and reproduction steps, and deployment versions per component.

## Implement and verify

Use the optional [helper](scripts/memory.py) with Python 3.10+ and the standard library or work manually. See [options](references/options.md) as needed.

- Confirm the project root, effective instructions and overrides, active versions, concurrent edits and existing tests. Treat old documents as evidence. Inspect commands before running them.
- Preview new files. Preserve existing content. Merge both language settings into the effective entry when authorized. If a required mirror is read-only, keep entries intact, note both settings in authorized local state and report the pending merge. Never infer permission for deployments, transfers, global changes or other copies.
- Require closeout in the entry file. When behavior changes, update its authoritative rule and check in the same task. Record rationale, scope, result, limitations and remaining work. Avoid empty history entries.
- Verify links, unique rule identifiers and reachability from the entry point. Test a real failure mode where known. Integrate remote storage, CI, hooks and schedules only as authorized.
- Before finishing, check added prose by audience, fix drift, verify the entry route and record any unresolved override. Report verification, limits and pending work in the user's language. Distinguish structural checks from independent [handoff tests](references/handoff.md). Do not claim control of client-generated text.
- Only on an authorized usage review, analyze an explicitly selected completed log with the [offline meter](references/usage.md). Never collect chats by default or start paid runs without approval.
