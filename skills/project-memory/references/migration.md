# Preserve context during migration

## Inventory

Locate source code, active documents and deployed revisions. Check effective instructions, scope, overrides, uncommitted changes and local constraints. Do not use a higher-priority file to bypass existing instructions.

Compare each role, path, confirmation date, evidence, conflict and action. Checksums help identify divergent copies. Older branches may have valid local rules. Compare like scopes and releases. Multiple folders on one disk share a failure mode.

Before migration, preserve the original state in a clean commit or an authorized snapshot of named files. Account for untracked work separately. Exclude secrets, personal data, dumps and conversations. Record how to recover a prior version without overwriting later work.

## Reconcile conflicting claims

| Question | Evidence |
|---|---|
| What should happen? | Explicit owner decision and scope, current agreement or accepted specification |
| Which goal takes precedence and why? | Dated owner intent, prior and new priority order, stated reason and supersession link. Preserve unknowns. |
| What is implemented? | Source and configuration at a known revision, reproducible test |
| What runs now? | Verified environment version, release receipt, post-deployment check |
| Why did it change? | Decision history, authorized discussion or commit |

If intent and observed behavior differ, record both, the risk and how to check. File dates do not establish approval. Keep one-off exceptions scoped. Preserve both links and flag unresolved conflicts.

**Example.** An old note says all sections share settings. An approved change gives each section independent settings. Check the code, tests and running release separately. If deployment is unknown, mark it as implemented with deployment unconfirmed. Label the previous note historical, link to its replacement and document the reason, rollback conditions and handling of saved values.

## Migrate languages independently

- On first use in an existing project, distinguish the language of old text from a binding rule. Classify each new passage by [audience](options.md). A rule to explain work in the owner's language covers messages and user reports. Apply the internal default to new technical material unless the project explicitly overrides that scope.
- In a writable entry, merge a short durable instruction for both languages once, preserving other rules. If an entry must match another copy that cannot be updated, keep both intact and state the exact outstanding change. Use the agreed languages for the current task. Never silently rewrite the project's archives.

- Preserve explicit language preferences. For a legacy generated entry that hard-codes Russian, check whether this was an owner decision or the old default. When adopting `auto`, preview `init`, review `language_guidance` and replace the old paragraph in the effective entry. Keep existing content intact outside that paragraph. Remove conflicting preset prompts and check overrides.
- Before translating a handbook, identify the authoritative pages and operational copies. Compare headings, links, anchors, config values, executable examples, exceptions and approvals before and after. Update checks that parse prose. Keep source documents, historical evidence, quoted UI strings, URLs, identifiers and commands in their original form.
- Keep one maintained version per rule. Add a short instruction for the language of user communication in every effective entry path. Verify the full entry in a fresh context. An English handbook alone says nothing about the user's preferred language.
- Preserve compatible instructions. Where an older entry conflicts with an approved change, edit the relevant passage deliberately. Do not append a second contradictory instruction.

## Scale to the work

- In a small project, separate current rules, open work and history with headings. Split a section out when it develops an independent lifecycle.
- An existing technical reference, such as `PROJECT_REFERENCE.md`, or a maintained wiki can serve as the map. Use links to sections when one file plays several roles.
- Use evidence-backed statuses such as proposed, accepted, implemented, verified, released or withdrawn. They may differ by environment.
- For research, capture hypothesis, input snapshot, parameters, revision, exact command or procedure, dependencies, expected result and tolerance, acceptance criteria and limitations. Verify at least one example when feasible. Avoid generalizing beyond the tested data.
- For services, track code and configuration versions separately from deployments. Describe data compatibility and how to validate recovery.

## Parallel working copies

Find the authoritative revision from the established integration process or the owner. With Git, inspect `git worktree list`, `git status -sb` and `git rev-parse --verify <ref>`. Pin one commit for all related `git show <commit>:<path>` reads. Recheck it before merging updates.

Avoid automatic cross-service code merges, overrides of local guidance and global hooks. If connecting multiple checkouts is in scope, disclose the impact, preserve local instructions and make the change reversible. Skip modified files and custom overrides.
