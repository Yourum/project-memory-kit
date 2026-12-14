# One document pair, counted offline

How much text does an agent start with? We held the synthetic Pulse task fixed and changed the language of two Markdown files. Each file is counted once, independently. Nothing is sent to a model.

| Internal notes | Entry | State | Total |
|---|---:|---:|---:|
| Russian | 323 | 305 | 628 |
| English | 225 | 241 | 466 |

The English version is 162 tokens shorter (25.8% relative to Russian) **for this pair only**. Neither column measures a session, a subscription limit or a price. Wording and tokenization matter. A session can include repeated context, tools, document maintenance and checks. Test equivalent results before comparing usage.

## Repeat locally

Use Python 3.12, `tiktoken==0.14.0` and `regex==2026.11.30` in an isolated environment with an existing `o200k_base` vocabulary cache. These are optional dependencies for this counter only. Pass the cache directory, not a file, from the repository root.

```sh
python3 -I -B benchmarks/count.py --cache "$TIKTOKEN_CACHE_DIR"
```

The program verifies the expected vocabulary digest and disables the download fallback. A missing cache or mismatched version stops the check. It builds the two entry pages using the included [template generator](../skills/project-memory/scripts/memory.py) with automatic conversation language. It checks the English entry against the [example](../examples/existing-project/AGENTS.md), pairs the [Russian notes](ru.md.in) with the [English notes](../examples/existing-project/MEMORY.md) and normalizes line endings and nonbreaking spaces before counting. The Russian file is a text fixture. Its relative links use the same Pulse working directory. Inspect both versions to judge equivalence.
