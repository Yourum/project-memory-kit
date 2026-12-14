# Contributing

Feedback in Russian or English is welcome. Use **Issues → New issue** to share a [field report](.github/ISSUE_TEMPLATE/field-report.yml) or a [bug](.github/ISSUE_TEMPLATE/bug.md). The most useful observation is what a fresh chat could verify on its own. One report per person is enough. For a follow-up, comment on your original issue.

Everything in an issue is public. Reproduce problems with fictional data. Omit transcripts, credentials, identifiable people, local paths, real project names, session logs and screenshots. Never post a raw session file, even if the meter rejects it.

## Small changes

Keep one definition per rule. Pair a behavior change with a test. Explain the failure case, what changed and what remains unverified. Keep language examples paired. Preserve the user's language for messages and use English for technical notes unless the project explicitly overrides it.

Run from the repository root with Python 3.10+.

```sh
python3 -I -B skills/project-memory/scripts/test_memory.py
python3 -I -B examples/check.py
```

These local checks need no model, network, credentials or extra packages. For an instruction change also review the [fresh-chat checklist](skills/project-memory/references/handoff.md). Report structural and agent checks separately.
