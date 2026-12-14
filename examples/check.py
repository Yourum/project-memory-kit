"""Run synthetic handoff checks without a model, network or extra packages."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/project-memory/scripts/memory.py"


def run(*args):
    result = subprocess.run(
        [sys.executable, "-I", "-B", *args],
        cwd=ROOT,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    )
    return result.stdout.strip()


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def main():
    for name in ("small-project", "existing-project", "research-project"):
        folder = ROOT / "examples" / name
        check = json.loads(run(SCRIPT, "check", "--root", folder))
        require(check["pages"] == 2 and not check["errors"] and not check["warnings"], check)
        print(f"{name}: two linked pages checked")

    pulse = ROOT / "examples/existing-project"
    result = json.loads(run(SCRIPT, "focus", "--root", pulse, "--find", "R2"))
    hits = [n for n, title, _ in result["outline"] if title == "Current rules"]
    require(len(hits) == 1, "Pulse needs a current rule")
    section = json.loads(run(SCRIPT, "focus", "--root", pulse, "--section", str(hits[0])))
    require(result["sha256"] == section["sha256"], "Pulse changed during the check")
    require("R2 supersedes R1" in section["excerpt"], "Old rule must be marked superseded")
    run(pulse / "test_settings.py")
    lab = ROOT / "examples/research-project"
    require(run(lab / "summarize.py") == "n=5 median_ms=12", "Unexpected sample result")
    print("Pulse settings and Paper Lab result checked")


if __name__ == "__main__":
    main()
