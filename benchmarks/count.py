"""Recount the two synthetic Pulse documents with an existing local vocabulary."""

import argparse
import hashlib
import json
import os
import runpy
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PULSE = ROOT / "examples/existing-project"
VOCAB = "fb374d419588a4632f3f557e76b4b70aebbca790"
SHA = "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"


def tokenizer(cache):
    path = cache / VOCAB
    if not path.is_file():
        raise SystemExit("No local o200k_base ranks. See benchmarks/README.md.")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise SystemExit("Unexpected vocabulary digest")
    import regex
    import tiktoken

    if (tiktoken.__version__, regex.__version__) != ("0.14.0", "2026.11.30"):
        raise SystemExit("Use tiktoken==0.14.0 and regex==2026.11.30")
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / VOCAB).write_bytes(data)
        with patch.dict(os.environ, {"TIKTOKEN_CACHE_DIR": folder}), patch(
            "tiktoken.load.read_file", side_effect=RuntimeError("Network fallback disabled")
        ):
            return tiktoken.get_encoding("o200k_base")


def normalize(text):
    return text.replace("\r\n", "\n").replace("\u00a0", " ").replace("\u202f", " ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    encoding = tokenizer(parser.parse_args().cache)
    draft = runpy.run_path(str(ROOT / "skills/project-memory/scripts/memory.py"))["draft"]
    paths = {"entry": "AGENTS.md", "memory": "MEMORY.md"}
    totals = {}
    for lang, state in (("ru", ROOT / "benchmarks/ru.md.in"), ("en", PULSE / "MEMORY.md")):
        options = {"project": "Pulse", "docs_language": lang, "communication_language": "auto"}
        entry = normalize(draft(PULSE, options, paths)["AGENTS.md"].decode())
        if lang == "en" and entry != normalize((PULSE / "AGENTS.md").read_text(encoding="utf-8")):
            raise SystemExit("Pulse entry and template have diverged")
        notes = normalize(state.read_text(encoding="utf-8"))
        counts = [len(encoding.encode_ordinary(text)) for text in (entry, notes)]
        totals[lang] = {"entry": counts[0], "state": counts[1], "total": sum(counts)}
    print(json.dumps(totals, indent=2))
    if [(r["entry"], r["state"]) for r in totals.values()] != [(323, 305), (225, 241)]:
        raise SystemExit("Counts changed. Review the text pair and reported results.")


if __name__ == "__main__":
    main()
