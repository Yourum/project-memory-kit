#!/usr/bin/env python3
"""Read one explicitly selected, completed Codex JSONL log. Emit numeric usage only."""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = ("input_tokens", "output_tokens", "total_tokens", "cached_input_tokens",
          "reasoning_output_tokens", "cache_write_input_tokens")


class UsageError(ValueError):
    """A diagnostic with no log content."""


def require(ok, reason):
    if not ok:
        raise UsageError(reason)


def unique_fields(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON field")
    return obj


def counters(raw):
    require(isinstance(raw, dict), "Missing usage counters")
    result = {k: raw.get(k) for k in FIELDS}
    for key, value in result.items():
        if key in FIELDS[3:] and value is None:
            continue
        require(type(value) is int and value >= 0, "Invalid or missing usage counter")
    i, o, total, cached, reasoning, writes = result.values()
    require(total == i + o and total > 0, "Inconsistent total")
    require((cached or 0) <= i and (reasoning or 0) <= o and (writes or 0) <= i,
            "Invalid usage subset")
    return result


def add(left, right):
    return {k: None if left[k] is None or right[k] is None else left[k] + right[k]
            for k in FIELDS}


def compare(expected, reported):
    require(all(a is None or reported[k] is None or a == reported[k]
                for k, a in expected.items()), "Counters disagree or log is incomplete")


def identifier(value):
    require(isinstance(value, str) and value.strip(), "Missing identifier")
    return value


def read_log(path):
    """Retain only numeric counters and in-memory keys needed for reconciliation."""
    require(path.suffix == ".jsonl" and path.is_file() and not path.is_symlink(),
            "Select one regular JSONL file")
    calls, checkpoints = [], []
    seen, threads, finished = set(), set(), set()
    turns, durations = {}, {}
    running = dict.fromkeys(FIELDS, 0)
    by_turn = {}
    active = None
    with path.open(encoding="utf-8-sig") as src:
        for line in src:
            if not line.strip():
                continue
            event = json.loads(line, object_pairs_hook=unique_fields)
            require(isinstance(event, dict), "Malformed log event")
            kind = event.get("type")
            if kind not in ("token_usage_record", "event_msg"):
                continue
            p = event.get("payload")
            require(isinstance(p, dict), "Malformed payload")
            if kind == "token_usage_record":
                ref = identifier(p.get("response_id"))
                require(ref not in seen, "Repeated response identifier")
                seen.add(ref)
                threads.add(identifier(p.get("thread_id")))
                require(len(threads) == 1, "Mixed threads")
                turn = identifier(p.get("turn_id"))
                require(turn == active, "Usage outside its active turn")
                values = counters(p.get("usage"))
                running = add(running, values)
                by_turn[turn] = add(by_turn.get(turn, dict.fromkeys(FIELDS, 0)), values)
                compare(running, counters(p.get("thread_token_usage")))
                if p.get("turn_token_usage") is not None:
                    compare(by_turn[turn], counters(p["turn_token_usage"]))
                calls.append((turns[turn], values))
            elif p.get("type") == "task_started":
                turn = identifier(p.get("turn_id"))
                require(active is None and turn not in turns, "Overlapping or duplicate turns")
                active = turn
                turns[turn] = len(turns) + 1
            elif p.get("type") == "task_complete":
                turn = identifier(p.get("turn_id"))
                require(active == turn, "Missing turn start")
                ms = p.get("duration_ms")
                if type(ms) is int and ms >= 0:
                    durations[turns[turn]] = ms
                finished.add(turn)
                active = None
            elif p.get("type") == "token_count" and p.get("info") is not None:
                info = p["info"]
                require(isinstance(info, dict), "Malformed token event")
                total = counters(info.get("total_token_usage"))
                if checkpoints and total == checkpoints[-1][2]:
                    continue  # A repeated cumulative notification is not another request.
                require(active is not None, "Token event outside a turn")
                require(info.get("last_usage_includes_reasoning") is not False,
                        "Unsupported reasoning accounting")
                checkpoints.append((turns[active], counters(info.get("last_token_usage")), total))

    require(active is None and finished == turns.keys(), "Incomplete turn")
    require(calls or checkpoints, "No measurable usage")
    source = "token_usage_record" if calls else "token_count"
    if checkpoints:
        cumulative = dict.fromkeys(FIELDS, 0)
        for number, values, total in checkpoints:
            cumulative = add(cumulative, values)
            compare(cumulative, total)
        if calls:
            compare(running, cumulative)
            require(len(calls) == len(checkpoints), "Unmatched usage events")
            for (number, values), (other, last, _) in zip(calls, checkpoints):
                require(number == other, "Different turn attribution")
                compare(values, last)
        else:
            calls = [(number, values) for number, values, _ in checkpoints]
    require(set(turns.values()) == {t for t, _ in calls}, "Unmetered turn")
    return calls, durations, source


def selection(spec, size):
    if spec is None:
        return set(range(1, size + 1))
    chosen = set()
    for part in spec.split(","):
        require(re.fullmatch(r"[1-9][0-9]{0,8}(-[1-9][0-9]{0,8})?", part), "Invalid call range")
        low, _, high = part.partition("-")
        first, last = int(low), int(high or low)
        require(first <= last <= size, "Call range outside selection")
        span = range(first, last + 1)
        require(chosen.isdisjoint(span), "Overlapping call ranges")
        chosen.update(span)
    return chosen


def derived(values):
    cached = values["cached_input_tokens"]
    fresh = None if cached is None else values["input_tokens"] - cached
    return {
        **values, "uncached_input_tokens": fresh,
        "uncached_input_plus_output": None if fresh is None else fresh + values["output_tokens"],
    }


def analyze(path, turn=None, span=None):
    records, durations, source = read_log(path)
    scope = [(n, v) for n, v in records if turn is None or n == turn]
    require(scope, "Unknown turn")
    choose = selection(span, len(scope))
    rows = []
    totals = dict.fromkeys(FIELDS, 0)
    for index, (n, values) in enumerate(scope, 1):
        if index in choose:
            totals = add(totals, values)
            rows.append({"call": index, "turn": n, **derived(values)})
    turns = {row["turn"] for row in rows}
    duration = None
    if span is None and turns <= durations.keys():
        duration = sum(durations[n] for n in turns)
    cached = totals["cached_input_tokens"]
    percent = None
    if cached is not None and totals["input_tokens"]:
        percent = round(100 * cached / totals["input_tokens"], 5)
    return {
        "source": source, "turns": len(turns), "calls": len(rows),
        "duration_ms": duration, **derived(totals), "cached_pct_of_input": percent,
    }, rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("log", type=Path)
    cli.add_argument("--turn", type=int, help="Select a completed turn, numbered from 1")
    cli.add_argument("--calls", help="One-based calls in the selection, e.g. 1-3,7")
    cli.add_argument("--csv", action="store_true", help="One numeric row per selected call")
    args = cli.parse_args()
    try:
        result, rows = analyze(args.log, args.turn, args.calls)
    except UsageError as exc:
        cli.error(str(exc))
    except (OSError, ValueError, RecursionError):
        cli.error("Unreadable or malformed local log")
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
