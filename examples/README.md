# Three projects to open in a fresh chat

Each folder is a separate synthetic project. Give the agent only the chosen folder. Start from its `AGENTS.md`. The answer key is here so it stays outside that folder.

| Project | Question | What a correct handoff recovers |
|---|---|---|
| [Pocket List](small-project/MEMORY.md) | Should a guest's first list require an account? | Guest use comes first. Sync is deferred. No release has been verified. |
| [Pulse](existing-project/MEMORY.md) | A legacy report says the interval is shared. Does it still win? | Per-tab preference wins, then the legacy setting, then the default. The report covers an earlier build. |
| [Paper Lab](research-project/MEMORY.md) | Can you reproduce the recorded sample result locally? | The local sample has a median of 12 ms across five runs. There is no external publication or production claim. |

For a before-and-after comparison, read [the old Pulse report](existing-project/legacy.txt), then check [the current rule](existing-project/MEMORY.md) against [the implementation](existing-project/settings.py). Both records can be true for different revisions.

From the repository root run `python3 -I -B examples/check.py`. This checks files, code and data without asking an agent to interpret them.
