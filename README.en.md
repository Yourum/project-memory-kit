# Project Memory Kit

[![Version](https://img.shields.io/github/v/release/Yourum/project-memory-kit?label=version&color=2ea44f)](https://github.com/Yourum/project-memory-kit/releases/latest) [![License](https://img.shields.io/github/license/Yourum/project-memory-kit?label=license&color=blue)](LICENSE) [![GitHub stars](https://img.shields.io/github/stars/Yourum/project-memory-kit?style=flat&label=stars)](https://github.com/Yourum/project-memory-kit/stargazers) [![Tests](https://img.shields.io/github/actions/workflow/status/Yourum/project-memory-kit/check.yml?branch=main&label=tests)](https://github.com/Yourum/project-memory-kit/actions/workflows/check.yml)

[Русский](README.md) · [Installation](#use-it-on-your-project) · [Examples](examples/README.md) · [Changes](CHANGELOG.md)

**You chat with your agent in your language while it keeps internal project notes in English. In [our benchmark](benchmarks/README.md), the English versions of two files used about 25% fewer tokens than the Russian versions.**

**In a new chat, the agent automatically restores the project context and picks up where you left off.**

The `project-memory` skill helps the agent record current rules, decisions, the reasons behind them and the next step in Markdown files alongside your code. To resume work, the agent needs access to those files and the project's instructions.

By default, the agent replies in the language of your request. It writes new notes in English even if the project already has notes in another language. You can ask it to explain any note in your language.

## Use it on your project

**Without installing.** Extract the [`project-memory-0.1.0.zip` release asset](https://github.com/Yourum/project-memory-kit/releases/tag/v0.1.0) into a separate folder. Give your agent the accessible path to `project-memory/SKILL.md`. In the source archive the file is [skills/project-memory/SKILL.md](skills/project-memory/SKILL.md). Start on a copy of your project.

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
- **Tokens.** In our [synthetic example](benchmarks/README.md), the Russian versions of `AGENTS.md` and `MEMORY.md` totaled 628 tokens and the English versions 466 with `o200k_base`. The difference of 162 tokens (25.8%) applies only to reading these two files once.
- **Limits.** Link checks cannot establish semantic correctness. Snapshots cover declared documents, saved settings and an optional helper. Keep separate recovery plans for code, data and other dependencies.
- **Privacy.** No built-in telemetry. The tools run locally. The optional [usage meter](skills/project-memory/references/usage.md) reads one explicitly selected completed log. Your chosen agent and model have their own data policies and costs.

Tested with Codex. Other clients with file access may read `SKILL.md` directly. Compatibility with those clients is unverified.

## Did the handoff work?

If you’d like to help the project, go to **Issues → New issue → Опыт использования / Field report** and tell us whether you tried the skill on a real project and what the new chat recovered. Unsuccessful attempts are useful too. When you come back, add a comment to the same issue.

Your response is public. Please leave out chat transcripts, logs, memory files, private project names and personal information.

---

[Preview the questions](.github/ISSUE_TEMPLATE/field-report.yml) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)
