# Offline session usage

Run [session_usage.py](../scripts/session_usage.py) only on a particular completed local Codex JSONL log selected for an authorized review. Use a trusted standard-library Python 3.10+ environment. The script reads one regular file, does not search for sessions, makes no network requests and writes only to stdout. Keep the raw log outside the project. It can contain private conversations and credentials.

Set `U` to the script path and `L` to the selected log. The default is a numeric JSON summary. CSV contains only numeric columns and a header.

```sh
python3 -I -B "$U" "$L"
python3 -I -B "$U" "$L" --turn 2
python3 -I -B "$U" "$L" --turn 2 --calls 1-3,6
python3 -I -B "$U" "$L" --csv
```

Turns start at 1 in start order. Calls start at 1 within the selected turn, or across the entire session if no turn is selected. Ranges include both ends and must be disjoint. Classify phases using observed workflow boundaries. Never reuse ranges from another run. Attribution describes the work within a window, including surrounding context and tool activity. Only a matched control can establish incremental cost. Do not run the meter on its own active chat.

## Validation and limits

- Supported logs have sequential `task_started` and `task_complete` events with turn identifiers. Each `token_usage_record` needs thread, turn and unique response identifiers, per-call usage and a running thread total. If present, running turn totals and `token_count` notifications must agree. The two streams represent the same usage and are never added together.
- In a log with notifications only, use `last_token_usage` once per changing `total_token_usage`. Skip identical cumulative notifications. Require matching running totals. Partial, overlapping, mixed, inconsistent or unsupported logs can fail validation. Do not fill gaps with estimates. Missing telemetry outside the log cannot be detected.
- `total_tokens` is input plus output. Cached input is part of input. Reasoning is part of output. Cache writes are reported separately when present. `uncached_input_plus_output` excludes cached input and is a diagnostic count, not a bill, unique context size or subscription usage. Missing optional breakdowns remain null or blank. Duration sums completed turn durations, excludes idle time between turns and is unavailable for call subsets.
- Compare similar tasks at equivalent quality, model, client, limits and cache conditions. Separate startup, research, maintenance and handoff. Keep document text counts separate. Do not include the log, ledger or real examples in a portable skill or public benchmark.
