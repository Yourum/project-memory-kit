# Pulse

## Goal and priorities

2026-03-05. The owner wants users to configure tabs independently. Seeing changes quickly currently takes priority over saving battery power.

## Current rules

2026-03-06. Rule R2 supersedes R1. For each tab use the value in `tabs`, then the legacy shared value `refresh_seconds`, then the default. Reading leaves saved data unchanged.

[defaults.json](defaults.json) defines the defaults. For `overview` the interval is 30 seconds and for `detail` it is 10 seconds.

## Implementation and verification

The `interval` function in [settings.py](settings.py) implements R2. Run the local check in [test_settings.py](test_settings.py) with `python3 -I -B test_settings.py`. The production version is unknown.

## Decisions and history

2026-03-01. The [old report](legacy.txt) describes rule R1 with one setting for both tabs. The owner replaced it with R2 so changing one tab would preserve the choice for the other.

## Next step

Check compatibility with legacy settings and find out which version users have. Publication has no approval.
