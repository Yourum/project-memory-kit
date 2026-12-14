"""Synthetic Pulse refresh policy. All intervals are seconds."""

import json
from pathlib import Path

DEFAULTS = json.loads(Path(__file__).with_name("defaults.json").read_text(encoding="utf-8"))


def interval(tab, saved):
    overrides = saved.get("tabs", {})
    return overrides.get(tab, saved.get("refresh_seconds", DEFAULTS[tab]))
