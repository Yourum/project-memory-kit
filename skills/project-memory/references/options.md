# Configure a project

Infer preferences from the user's request and existing conventions. A user need not know CLI flags. The helper is optional, local and uses Python 3.10+ with the standard library. It does not change Git settings, agents, services or schedules.

## Two language settings

| Setting | Default | Effect |
|---|---|---|
| `docs_language` or `--docs-language` | `en` | Internal instructions, state, logs, research, technical documentation and code comments |
| `communication_language` or `--communication-language` | `auto` | Match the user's language for all communication, including visible reasoning summaries |

The agent selects the conversation language from the user's own words before its first visible update. No language declaration or separate detection service is needed. In `auto`, follow a clear change of language. For a mixed request, use the language of the instruction. Keep the last clear choice for brief acknowledgments or code-only turns. On a first turn without language cues, use a known user preference or locale if available. Never use document language as a proxy.

An explicit request controls the reply. A request for an artifact in another language affects only that artifact. Preserve technical strings and summarize diagnostics in the conversation language. This policy covers text the agent writes for the user. It does not expose private reasoning or control client-generated UI.

Decide by audience before writing. Keep conversational text, visible summaries you author, HTML reports and reader tables in the communication language unless the owner specifies another output language. Use the documentation language for new state entries, implementation notes, technical README sections, reproducibility methods, decision records and code comments, even in another-language file. For a mixed deliverable, link the reader report to a separate technical method. In a legacy project preserve old paragraphs. A local rule about communication alone cannot override the language of new records. Honor a rule explicitly governing internal notes within its scope.

Document templates support `en` and `ru`. The legacy `language` setting and `--language` flag affect documents only. Communication supports fixed `en` and `ru` or `auto` for any language the agent can use. Keep `auto` in shared projects. Never save one person's inferred language as a project preference.

The default compact setup needs no config. Non-default preferences are saved in `project-memory.json`. Generated entry files contain both instructions. On existing projects, `merge_guidance` identifies an entry needing review. Merge the relevant part of `language_guidance` into the effective instructions and remove conflicting duplicates. Editing JSON alone cannot update an existing instruction file. Check for a higher-priority override or client-specific entry point.

## Layout

| Option | Files |
|---|---|
| `compact` (default) | `AGENTS.md` and `MEMORY.md` with separate decision and history sections |
| `standard` | Also `docs/index.md`, `docs/decisions.md` and `CHANGELOG.md` |
| `--modules research` | Reproducibility records in `docs/research.md` |
| `--modules releases` | Per-component versions and recovery in `docs/releases.md` |
| `--local-check` | Self-contained helper in `tools/project_memory.py` for agents without this skill |

## Commands

Set `S` to the absolute path of the skill's `scripts/memory.py` and `P` to the existing project root. Review the preview before adding `--apply` to an authorized setup.

```sh
python3 "$S" audit --root "$P"
python3 "$S" init --root "$P"
python3 "$S" init --root "$P" --apply
python3 "$S" check --root "$P"
```

For a larger new project, preview this alternative.

```sh
python3 "$S" init --root "$P" --profile standard --modules research releases --local-check --project "Example" --docs-language en --communication-language auto
```

Inspect `new` and `preserved`. Map existing equivalents before writing. After applying, supply facts and links, review all preserved files and complete the state page. Template detection is a reminder, not proof of completeness.

## Existing documents

Pass a JSON plan with `init --config path.json`. To keep `PROJECT_REFERENCE.md` as the only technical map and add research without extra logs, register it as an existing topic.

```json
{
  "profile": "compact",
  "modules": ["research"],
  "topics": {"Technical reference": "PROJECT_REFERENCE.md"}
}
```

Keep local instructions. Link to state and the reference from the entry page. Link to the research journal from either. Verify one command, its dependencies and the result tolerance.

To keep separate logs, assign the existing reference to `paths.index` in the standard profile. The following example assumes `docs/settings.md` exists.

```json
{
  "project": "Example",
  "profile": "standard",
  "docs_language": "en",
  "communication_language": "auto",
  "modules": ["releases"],
  "paths": {
    "entry": "AGENTS.md",
    "memory": "STATUS.md",
    "index": "PROJECT_REFERENCE.md",
    "decisions": "docs/decisions.md",
    "changes": "CHANGELOG.md",
    "releases": "docs/environments.md"
  },
  "topics": {"Settings": "docs/settings.md"},
  "entry_bytes": 8192,
  "local_check": true
}
```

- `paths` maps enabled roles. Use `research` with its module. `topics` adds existing subject pages to the checks. Each path has one role. For combined roles use sections and a compact layout.
- Edit saved config deliberately, review the diff and rerun `init` without overrides. Migrate existing text, file paths and links manually. Compare existing local helpers before upgrading.
- Use relative Markdown paths with `/` beneath the project root. For hidden paths, symbolic links, other repositories, wikis and non-Markdown files, verify separately. Do not replace the originals to accommodate the helper.
- For another client, set its actual entry path. Where multiple clients coexist, link to one authoritative source. Test startup from the real working directory.

## Checks

`audit` reports Markdown paths and byte sizes, lists nested Git repositories and skips hidden folders, dependencies and symlinks. Check monorepo scope manually.

`check` reads declared pages. It checks presence, entry size, reachability via standard inline Markdown links, local targets and explicit rule identifiers. Use `<a id="settings-scope"></a>` and link to `docs/settings.md#settings-scope`. Stable anchors are safer than generated heading slugs. Long duplicate paragraphs trigger warnings. Errors return a nonzero exit code.

The entry budget is adjustable. The checker does not simulate all client context limits, infer language from free prose, fetch external links or parse every Markdown extension. Review semantic drift and actual behavior separately.

For approved CI integration after `--local-check`, run `python3 tools/project_memory.py check` from the root. Verify that existing checks still run. Add a behavior test tied to the actual configuration, such as report frequency or settings scope.

## Selective reading

Reuse context already available at the same revision. Read mandatory rules, current state and any applicable exceptions. For a large page use a heading map or a literal search before requesting prose.

```sh
python3 "$S" focus --root "$P"
python3 "$S" focus --root "$P" --page docs/decisions.md --find settings
python3 "$S" focus --root "$P" --page docs/decisions.md --section 12
```

Use the actual heading line number returned by the map. Section 0 denotes a preamble when present. Without `--page` the helper reads the configured state page. Explicit pages may be other safe project-relative Markdown paths. No files are changed. Search is case-insensitive across heading and body. The map returns at most 16 headings per page. Excerpts end at the next ATX heading of any level or 2,400 characters. Follow relevant children separately. Fenced examples do not split a section.

Repeat the same command with `--offset` set to the returned `next_offset` until it is null or the needed evidence is complete. A changed SHA-256 invalidates old offsets and line numbers. A search miss proves nothing about synonyms, other languages or unseen pages. Widen the search, follow source links and complete mandatory reading in chunks. With no helper, use `rg -n '^#{1,6} |TERM' MEMORY.md` and selected line ranges. Do not dump entire long documents twice.

## Local snapshots

Optional. Choose a new ZIP path `A` outside the source tree and a nonexistent directory `R` with an existing parent. Confirm each selected file is appropriate. Restore only trusted archives, using the matching helper version.

```sh
python3 "$S" snapshot --root "$P" --archive "$A"
python3 "$S" snapshot --root "$P" --archive "$A" --apply
python3 "$S" restore --root "$R" --archive "$A"
python3 "$S" restore --root "$R" --archive "$A" --apply
```

Only declared documents, saved config and the selected helper are included. SHA-256 checksums detect corruption but cannot authenticate authors. The limits are 512 files and 32 MiB. Automated secret detection is limited. Review confidential material and authorization before archiving.

Before relying on a snapshot, compare the preview with the documents' dependencies. Include references in prose and commands as well as links. Follow dependencies through source code, tests, configuration, data and images. For each item record the path, the referring document and how to recover the matching version. Register approved Markdown topics explicitly. Other formats require a separately authorized copy or a pinned source. Mark missing dependencies and verify them after restore. A successful ZIP check alone cannot establish that the project can be resumed.

Compare restored files to originals. Check source links in a copy of the matching release. For independent storage agree on destination, access, history protection, schedule, retention and recovery testing. Local checks do not transfer documents.

## Test the skill

Run `python3 -I -B scripts/test_memory.py` from the skill folder after changing or moving it. These tests use synthetic projects and local archives. Test the project's actual rules separately.
