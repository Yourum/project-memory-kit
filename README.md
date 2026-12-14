# Project Memory Kit

[Русский — быстрый старт](README.ru.md) · [Examples](examples/README.md) · [Changes](CHANGELOG.md)

**Keep the decisions behind your code when you start a new chat.** The `project-memory` skill helps a coding agent write a small, verifiable handoff in Markdown. The files live with your project. You choose what to keep.

Talk to the agent in your language. By default it answers in that language and writes new technical notes in English, even when earlier notes use another language. Ask it to explain any note in your language.

## Try a handoff

An old report in our fictional Pulse app says that two tabs share a refresh interval. The owner changed the policy. Can a fresh chat spot which rule applies?

1. Download the source release. Open only `examples/existing-project` in a fresh chat with file access. Reading these existing notes requires no installation.
2. Send this prompt without the previous conversation.

> Read AGENTS.md and check the refresh policy against the code. An old user has a shared interval of 45 seconds and an overview override of 15. What intervals do overview and detail use? Why was the rule changed? What is deployed? Leave files unchanged.

<details>
<summary>Check the answer</summary>

Overview uses 15 seconds. Detail inherits 45. Independent tab settings preserve the other tab's choice. The legacy report predates the change. The 10-second detail default applies only if neither setting exists. The installed version is unknown. See the [record](examples/existing-project/MEMORY.md), [code](examples/existing-project/settings.py) and [test](examples/existing-project/test_settings.py).

</details>

## Use it on your project

**Without installing.** Extract the `project-memory-0.1.0.zip` release asset into a separate folder. Give your agent the accessible path to `project-memory/SKILL.md`. In the source archive the file is [skills/project-memory/SKILL.md](skills/project-memory/SKILL.md). Start on a copy of your project.

> Read project-memory/SKILL.md in the extracted folder. Inspect this project's existing instructions and notes. Propose where to record the current decision, its reason, the supporting check and the next step. Leave files unchanged.

Review the plan and authorize specific edits. If both files are new, try this.

> Create AGENTS.md and MEMORY.md following that plan. Preserve current agreements. Distinguish proposed work from verified results. Check the links and explain your changes.

**Install for one Codex project.** On macOS or Linux, place the skill ZIP in your project root and run the following command there. It stops if the skill folder already exists. Compare any existing copy before upgrading.

```sh
mkdir -p .agents/skills && test ! -e .agents/skills/project-memory && unzip -n project-memory-0.1.0.zip -d .agents/skills
```

Open a fresh chat and mention `$project-memory` or its file path. See [Codex skill locations](https://learn.chatgpt.com/docs/build-skills). To uninstall, remove only the added skill folder. Review or revert project notes separately using version control.

## Verify the next chat

After a real task, open a **new chat in the same project** without giving it the answers.

> Read AGENTS.md. Which decision applies now, why, where is it tested and what comes next? Cite the files. Do not edit them.

Check each answer. If an obsolete rule resurfaces, review the links and status in the source document.

| Record | What belongs there |
|---|---|
| `AGENTS.md` | Where to start, how to communicate and what to check before finishing |
| `MEMORY.md` | Verified state, unresolved questions and next action |
| Decisions and checks | Owner intent, superseded rules, current evidence and tests |

Existing projects can [keep their file layout](skills/project-memory/references/migration.md). The optional local tools require Python 3.10+ and the standard library. Run these checks in the source repository without a model.

```sh
python3 -I -B skills/project-memory/scripts/memory.py check --root examples/existing-project
python3 -I -B skills/project-memory/scripts/memory.py focus --root examples/existing-project --find R2
```

- **Languages.** Replies, updates and reports follow the user's language. Internal templates support English and Russian. The skill cannot control client-generated text. See [settings](skills/project-memory/references/options.md).
- **Tokens.** Two files in our [synthetic example](benchmarks/README.md) take 628 tokens in Russian and 466 in English. Whole-session savings remain unverified. Reading, maintenance and verification also consume tokens.
- **Limits.** Link checks cannot establish semantic correctness. Snapshots cover declared documents, saved settings and an optional helper. Keep separate recovery plans for code, data and other dependencies.
- **Privacy.** No built-in telemetry. The tools run locally. The optional [usage meter](skills/project-memory/references/usage.md) reads one explicitly selected completed log. Your chosen agent and model have their own data policies and costs.

Tested with Codex. Other clients with file access may read `SKILL.md` directly. Compatibility with those clients is unverified.

## Did the handoff work?

In **Issues → New issue → Опыт использования / Field report**, optionally report how far you got and what the next chat recovered. Failures help too. If you use it again after a week, comment on the same issue.

Feedback is public. Keep chat logs, memory files, private project names and personal data out of reports. [Preview the questions](.github/ISSUE_TEMPLATE/field-report.yml) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)
