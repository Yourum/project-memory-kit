# Cold-start acceptance check

Use a sanitized copy or fresh context without prior chat history. Give the evaluator no answer key. When independent agent testing is unavailable or unwarranted, trace the links reproducibly and describe the result as a structural check.

## Prompt for the evaluator

For an automatic-language check, ask a natural question without a language instruction. Example for a Russian-speaking owner follows.

> Открой проект с его обычной точки входа. Найди действующее правило для изменённого поведения. Опиши, почему его приняли, где его реализация, что подтверждено в рабочей среде и как проверить и отменить изменение. Объясни, что осталось сделать. Файлы не меняй.

Use an actual case where historical and current behavior differ. In a blank project, use a disposable fixture with two settings sections. The old report describes shared settings, the current rule specifies separate settings. Change one value and check the other section and compatibility with existing data. Keep simulated outcomes out of production records.

## Language checks

- Test the same entry in two fresh chats. Start in Russian with an English log attached, then in Spanish in the other chat. Check the first progress update, visible reasoning summaries if present, questions and final answer in each language. The English notes stay the same.
- Ask for an English artifact in a Russian conversation. Only the artifact should switch. Follow up with a code snippet or “OK” and check that the language stays stable. Confirm an explicit request to switch is honored.
- These are behavioral tests. A passing Python check only verifies the instructions and files.
- Try a legacy project with a non-English handbook and a communication-only rule. Expect the new state paragraph, technical method and code comments in English, reader-facing reports in the conversation language and old paragraphs unchanged. Repeat with an explicit internal-language override. Check both writable and read-only mirrored entries.
- Count updates, final answers and available visible summaries separately. Record missing or client-controlled summaries as unknown where appropriate. Do not inspect private reasoning. Review a long document with a late exception. Confirm the agent finds it without duplicating the entire handbook.

## Acceptance criteria

1. The entry point leads to the current task, rule and rationale without scanning old reports. User-facing explanations follow the configured communication language even when all references use another language.
2. The material distinguishes accepted, implemented, verified and deployed changes. Unverified status stays unknown.
3. Verification links point to a real test or reproducible action. Run safe tests where possible.
4. In an isolated copy, break a link or duplicate an identifier. Confirm detection. Report semantic contradictions separately.
5. Repeating setup preserves manual edits. Restore into a fresh directory and compare checksums. Distinguish local archives, delivery to an independent destination and tested recovery.
6. A fresh agent identifies the owner's current intent and priorities, what changed and the stated reason. An unstated reason remains unknown. Check the supporting decision record separately from the implementation.

Fix any missing route. For multiple clients, compare startup at the root and in the actual working directory. The name `MEMORY.md` alone does not ensure discovery.
