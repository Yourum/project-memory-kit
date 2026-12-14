"""Run portable smoke tests in temporary projects, without network access."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPT = Path(__file__).with_name("memory.py")


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "Sample project"
        self.root.mkdir()

    def run_tool(self, command, *args, root=None, ok=True, script=SCRIPT):
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                str(script),
                command,
                "--root",
                str(root or self.root),
                *map(str, args),
            ],
            cwd=self.base,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        return json.loads(result.stdout) if result.stdout else {}

    def test_language_defaults_are_independent(self):
        preview = self.run_tool("init")
        self.assertFalse(list(self.root.iterdir()))
        self.run_tool("init", "--apply")
        entry = (self.root / "AGENTS.md").read_text()
        self.assertIn(preview["language_guidance"], entry)
        self.assertIn("language of the user's own request", entry)
        self.assertIn("user-visible reasoning summaries", entry)
        self.assertNotIn("Russian", entry)
        self.assertFalse(self.run_tool("init")["merge_guidance"])
        self.assertEqual(len(list(self.root.iterdir())), 2)

    def test_language_matrix(self):
        for docs in ("ru", "en"):
            for reply in ("auto", "ru", "en"):
                path = self.base / f"{docs}-{reply}"
                path.mkdir()
                self.run_tool(
                    "init",
                    "--project",
                    "Example",
                    "--docs-language",
                    docs,
                    "--communication-language",
                    reply,
                    "--profile",
                    "standard",
                    "--modules",
                    "research",
                    "releases",
                    "--apply",
                    root=path,
                )
                entry = (path / "AGENTS.md").read_text()
                research = (path / "docs/research.md").read_text()
                self.assertIn(
                    "Reproduce" if docs == "en" else "Как повторить", research
                )
                if docs == "en":
                    choices = {
                        "auto": "language of the user's own request",
                        "ru": "Use Russian for communication",
                        "en": "Use English for communication",
                    }
                    self.assertIn("user-visible reasoning summaries", entry)
                else:
                    choices = {
                        "auto": "язык самого запроса пользователя",
                        "ru": "на русском, если он",
                        "en": "на английском, если он",
                    }
                    self.assertIn("видимые пользователю сводки рассуждений", entry)
                self.assertEqual(
                    [key for key, text in choices.items() if text in entry], [reply]
                )
                scope = (
                    ["new entries in legacy files", "methods and research logs",
                     "Communication rules do not set", "user-facing reports", "Scan headings"]
                    if docs == "en" else
                    ["новые записи в старых файлах", "методики и журналы исследований",
                     "Правила общения не задают", "отчёты для пользователя", "найдите заголовки"]
                )
                for phrase in scope:
                    self.assertIn(phrase, " ".join(entry.split()))
                config = json.loads((path / "project-memory.json").read_text())
                self.assertEqual(config["communication_language"], reply)
                self.assertFalse(self.run_tool("check", root=path)["errors"])
                self.assertFalse(self.run_tool("init", root=path)["merge_guidance"])

            def documents(reply, docs=docs):
                project = self.base / f"{docs}-{reply}"
                return {
                    f.relative_to(project): f.read_bytes()
                    for f in project.rglob("*.md")
                    if f.name != "AGENTS.md"
                }

            for fixed in ("ru", "en"):
                self.assertEqual(documents("auto"), documents(fixed))

    def test_legacy_language_and_conflict(self):
        self.run_tool("init", "--language", "ru", "--apply")
        entry = self.root / "AGENTS.md"
        before = entry.read_bytes()
        self.assertIn("язык самого запроса пользователя", entry.read_text())
        self.run_tool("init", "--docs-language", "en", ok=False)
        config = self.root / "project-memory.json"
        config.write_text(
            json.dumps({"language": "ru", "communication_language": "en"})
        )
        self.run_tool("check", ok=False)
        self.assertTrue(self.run_tool("init", "--apply")["merge_guidance"])
        self.assertEqual(entry.read_bytes(), before)

    def test_preserved_entry_suggests_language_merge(self):
        entry = self.root / "AGENTS.md"
        entry.write_text("Local guidance")
        plan = self.run_tool("init", "--apply")
        self.assertTrue(plan["merge_guidance"])
        self.assertIn("user's own request", plan["language_guidance"])
        self.assertEqual(entry.read_text(), "Local guidance")

    def test_focus_legacy_unicode_and_continuation(self):
        page = self.root / "Journal.md"
        body = "## История\n~~~md\n## Example\n~~~\n```\n# Ignore\n```\n" + "ю" * 4900 + "\n"
        page.write_text("Preface\n" + body + "### Исключения\nOnly this one\n", encoding="utf-8")
        before = page.read_bytes()
        (self.root / "project-memory.json").write_text('{"paths":{"memory":"Journal.md"}}')
        result = self.run_tool("focus")
        self.assertEqual([row[0] for row in result["outline"]], [0, 2, 10])
        self.assertEqual(self.run_tool("focus", "--section", "0")["excerpt"], "Preface\n")
        self.assertEqual(self.run_tool("focus", "--find", "ИСТОР")["matches"], 1)
        hit = self.run_tool("focus", "--find", "only this")
        self.assertEqual(hit["outline"][0][0], 10)
        self.assertNotIn("Only this one", str(hit))
        self.assertEqual(self.run_tool("focus", "--find", "absent")["matches"], 0)
        chunks, offset = [], 0
        while offset is not None:
            part = self.run_tool("focus", "--section", "2", "--offset", str(offset))
            self.assertLessEqual(len(part["excerpt"]), 2400)
            self.assertEqual(part["sha256"], hashlib.sha256(before).hexdigest())
            chunks.append(part["excerpt"])
            offset = part["next_offset"]
        self.assertEqual("".join(chunks), body)
        self.assertEqual(page.read_bytes(), before)

    def test_focus_map_pages_and_safe_paths(self):
        name = "Long document.md"
        (self.root / name).write_text("".join(f"# Page {i}\n" for i in range(21)))
        first = self.run_tool("focus", "--page", name)
        self.assertEqual(len(first["outline"]), 16)
        second = self.run_tool("focus", "--page", name, "--offset", first["next_offset"])
        self.assertEqual(len(second["outline"]), 5)
        self.assertIsNone(second["next_offset"])
        for bad in ("../outside.md", ".git/x.md", "/tmp/bad.md", "settings.json"):
            self.run_tool("focus", "--page", bad, ok=False)
        self.run_tool("focus", "--page", name, "--section", 99, ok=False)
        self.run_tool("focus", "--page", name, "--offset", -1, ok=False)
        self.run_tool("focus", "--page", name, "--section", 1, "--find", "x", ok=False)
        outside = self.base / "outside.md"
        outside.write_text("External")
        try:
            (self.root / "link.md").symlink_to(outside)
        except OSError:
            self.skipTest("No local symlink permission")
        self.run_tool("focus", "--page", "link.md", ok=False)

    def test_old_fixed_default_requires_review_without_overwrite(self):
        entry = self.root / "AGENTS.md"
        legacy = (
            "Write internal documentation and code comments in English. "
            "Use Russian for all user communication."
        )
        original = legacy + "\n\nLocal exception. [State](MEMORY.md)\n"
        entry.write_text(original)
        plan = self.run_tool("init", "--apply")
        self.assertTrue(plan["merge_guidance"])
        self.assertEqual(original, entry.read_text())
        self.assertTrue(self.run_tool("check", ok=False)["errors"])
        entry.write_text(original.replace(legacy, plan["language_guidance"]))
        self.assertFalse(self.run_tool("check")["errors"])
        self.assertFalse(self.run_tool("init")["merge_guidance"])

    def test_auto_snapshot_is_portable(self):
        self.run_tool(
            "init", "--communication-language", "auto", "--local-check", "--apply"
        )
        archive = self.base / "auto.zip"
        self.run_tool("snapshot", "--archive", archive, "--apply")
        restored = self.base / "auto-restored"
        self.run_tool("restore", "--archive", archive, "--apply", root=restored)
        tool = restored / "tools/project_memory.py"
        self.assertFalse(self.run_tool("check", root=restored, script=tool)["errors"])
        self.assertEqual(
            (restored / "AGENTS.md").read_bytes(),
            (self.root / "AGENTS.md").read_bytes(),
        )
        config = json.loads((restored / "project-memory.json").read_text())
        self.assertEqual(config["communication_language"], "auto")

    def test_reject_invalid_language_settings_before_writing(self):
        for cfg in ({"docs_language": "auto"}, {"communication_language": "unknown"}):
            plan = self.base / "invalid.json"
            plan.write_text(json.dumps(cfg))
            self.run_tool("init", "--config", plan, "--apply", ok=False)
            self.assertFalse(list(self.root.iterdir()))

    def test_compact_preview_and_repeat(self):
        self.run_tool("init")
        self.assertEqual(list(self.root.iterdir()), [])
        self.run_tool("init", "--apply")
        self.assertEqual(
            {f.name for f in self.root.iterdir()}, {"AGENTS.md", "MEMORY.md"}
        )
        self.assertTrue(self.run_tool("check")["warnings"])
        state = self.root / "MEMORY.md"
        state.write_text("Reviewed version two. Release unknown.", encoding="utf-8")
        before = state.read_bytes()
        self.assertEqual(self.run_tool("init", "--apply")["new"], [])
        self.assertEqual(state.read_bytes(), before)
        self.assertFalse(self.run_tool("check")["warnings"])

    def test_owner_intent_in_both_decision_layouts(self):
        for language, expected in {
            "en": ("owner's product intent", "previous and new priorities",
                   "owner's stated reason", "unstated reason unknown"),
            "ru": ("замысел владельца продукта", "прежние и новые приоритеты",
                   "названную владельцем причину", "причина неизвестна"),
        }.items():
            for profile, page in (("compact", "MEMORY.md"), ("standard", "docs/decisions.md")):
                with self.subTest(language=language, profile=profile):
                    root = self.base / f"{language}-{profile}"
                    root.mkdir()
                    self.run_tool("init", "--docs-language", language, "--profile",
                                  profile, "--apply", root=root)
                    text = " ".join((root / page).read_text(encoding="utf-8").split())
                    for phrase in expected:
                        self.assertIn(phrase, text)
                    self.assertFalse(self.run_tool("check", root=root)["errors"])

    def test_adoption_and_real_entry(self):
        entry = self.root / "GUIDE.md"
        index = self.root / "PROJECT_REFERENCE.md"
        entry.write_text("Preserve my conventions.")
        index.write_text("Technical overview.")
        config = self.base / "plan.json"
        config.write_text(
            json.dumps(
                {
                    "profile": "standard",
                    "language": "en",
                    "paths": {
                        "entry": "GUIDE.md",
                        "index": "PROJECT_REFERENCE.md",
                        "memory": "Current state.md",
                    },
                    "modules": ["research", "releases"],
                    "local_check": True,
                }
            )
        )
        self.run_tool("init", "--config", config, "--apply")
        self.assertEqual(entry.read_text(), "Preserve my conventions.")
        self.assertEqual(index.read_text(), "Technical overview.")
        self.assertFalse((self.root / "docs/index.md").exists())
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertTrue(self.run_tool("check", ok=False)["errors"])
        entry.write_text(entry.read_text() + "\n[Map](PROJECT_REFERENCE.md)")
        index.write_text(
            index.read_text() + "\n[Current](Current%20state.md)\n[Log](CHANGELOG.md)\n"
            "[Studies](docs/research.md) [Versions](docs/releases.md) "
            "[Decisions](docs/decisions.md)"
        )
        result = self.run_tool("check", script=self.root / "tools/project_memory.py")
        self.assertEqual(result["pages"], 7)
        self.assertFalse(result["errors"])

    def test_compact_research_preserves_one_existing_map(self):
        plan = self.base / "study.json"
        plan.write_text(
            json.dumps(
                {
                    "profile": "compact",
                    "modules": ["research"],
                    "topics": {"Technical map": "PROJECT_REFERENCE.md"},
                }
            )
        )
        current = self.root / "PROJECT_REFERENCE.md"
        current.write_text("User-maintained reference")
        self.run_tool("init", "--config", plan, "--apply")
        self.assertEqual(current.read_text(), "User-maintained reference")
        self.assertEqual(
            {p.name for p in self.root.rglob("*.md")},
            {"AGENTS.md", "MEMORY.md", "research.md", "PROJECT_REFERENCE.md"},
        )
        self.assertFalse(self.run_tool("check")["errors"])
        current.rename(self.root / "moved.md")
        self.run_tool("check", ok=False)

    def test_limits_and_config_drift(self):
        self.run_tool("init", "--profile", "compact", "--apply")
        entry = self.root / "AGENTS.md"
        before = entry.read_bytes()
        self.run_tool("init", "--profile", "standard", "--apply", ok=False)
        self.assertEqual(entry.read_bytes(), before)
        entry.write_bytes(before + b"z" * 8192)
        self.assertTrue(self.run_tool("check", ok=False)["errors"])

    def test_rule_and_link_failure(self):
        self.run_tool("init", "--apply")
        page = self.root / "MEMORY.md"
        page.write_text(
            '<a id="scope"></a>\n## Examples\n```md\n[ignored](lost.md)\n```\n'
            '`<a id="scope"></a>`'
        )
        entry = self.root / "AGENTS.md"
        entry.write_text("[scope](MEMORY.md#scope)")
        self.assertEqual(self.run_tool("check")["rule_ids"], 1)
        entry.write_text('<a id="scope"></a>\n[bad](MEMORY.md#old)\n[missing](no.md)')
        self.assertEqual(len(self.run_tool("check", ok=False)["errors"]), 3)

    def test_paths_fail_before_writing(self):
        config = self.base / "plan.json"
        for path in (
            "../escape.md",
            "/tmp/escape.md",
            "C:/outside.md",
            ".git/note.md",
            "agents.md",
            "bad.txt",
            "bad.md/../x.md",
        ):
            with self.subTest(path=path):
                config.write_text(json.dumps({"paths": {"memory": path}}))
                self.run_tool("init", "--apply", "--config", config, ok=False)
                self.assertEqual(list(self.root.iterdir()), [])
        config.write_text('{"project":"First","project":"Second"}')
        self.run_tool("init", "--apply", "--config", config, ok=False)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_symlink_and_nested_repository(self):
        other = self.base / "other"
        other.mkdir()
        (other / "notes.md").write_text("Unrelated")
        nested = self.root / "nested"
        (nested / ".git").mkdir(parents=True)
        (nested / "hidden.md").write_text("Other repository")
        try:
            (self.root / "docs").symlink_to(other, target_is_directory=True)
        except OSError:
            self.skipTest("No local symlink permission")
        self.assertFalse(self.run_tool("audit")["markdown_bytes"])
        self.run_tool("init", "--profile", "standard", "--apply", ok=False)
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertFalse((other / "index.md").exists())
        config = self.base / "plan.json"
        config.write_text('{"paths":{"memory":"nested/notes.md"}}')
        self.run_tool("init", "--config", config, "--apply", ok=False)
        self.assertFalse((nested / "notes.md").exists())

    def test_snapshot_round_trip(self):
        self.run_tool("init", "--profile", "standard", "--local-check", "--apply")
        (self.root / "not-shared.md").write_text("Do not copy")
        archive = self.base / "snapshot.zip"
        dest = self.base / "restore"
        self.run_tool("snapshot", "--archive", archive)
        self.assertFalse(archive.exists())
        self.run_tool("snapshot", "--archive", archive, "--apply")
        self.run_tool("snapshot", "--archive", archive, "--apply", ok=False)
        self.run_tool("restore", "--archive", archive, root=dest)
        self.assertFalse(dest.exists())
        self.run_tool("restore", "--archive", archive, "--apply", root=dest)
        self.assertFalse((dest / "not-shared.md").exists())
        self.run_tool("restore", "--archive", archive, "--apply", root=dest, ok=False)
        self.assertFalse(
            self.run_tool("check", root=dest, script=dest / "tools/project_memory.py")[
                "errors"
            ]
        )
        for path in dest.rglob("*"):
            if path.is_file():
                self.assertEqual(
                    path.read_bytes(), (self.root / path.relative_to(dest)).read_bytes()
                )

    def test_bad_archives_fail_closed(self):
        for i, name in enumerate(("../escape.md", "safe.md", "hidden.py")):
            data = b"sample"
            archive = self.base / f"bad-{i}.zip"
            dest = self.base / f"target-{i}"
            digest = hashlib.sha256(data).hexdigest() if i != 1 else "0" * 64
            with ZipFile(archive, "w") as z:
                z.writestr(name, data)
                z.writestr("SHA256SUMS.json", json.dumps({name: digest}))
            self.run_tool(
                "restore", "--archive", archive, "--apply", root=dest, ok=False
            )
            self.assertFalse(dest.exists())
            self.assertFalse((self.base / "escape.md").exists())


def usage_fixture():
    events = []

    def event(kind, **fields):
        events.append({"type": "event_msg", "payload": {"type": kind, **fields}})

    def units(multiplier):
        return dict(input_tokens=100 * multiplier, cached_input_tokens=80 * multiplier,
                    output_tokens=12 * multiplier, reasoning_output_tokens=5 * multiplier,
                    total_tokens=112 * multiplier)

    for turn, span in (("PRIVATE-one", [1, 2]), ("PRIVATE-two", [3])):
        event("task_started", turn_id=turn)
        events.append({"type": "response_item", "payload": {"text": "PRIVATE-transcript"}})
        for number, row in enumerate(span, 1):
            events.append({"type": "token_usage_record", "payload": dict(
                turn_id=turn, thread_id="PRIVATE-thread", response_id=f"PRIVATE-{row}",
                usage=units(1), turn_token_usage=units(number), thread_token_usage=units(row),
            )})
            event("token_count", info=dict(last_token_usage=units(1),
                                           total_token_usage=units(row)))
        event("task_complete", turn_id=turn, duration_ms=600)
    return events


class SessionUsageTests(unittest.TestCase):
    def meter(self, events, *args, ok=True):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "PRIVATE-source.jsonl"
            raw = events if isinstance(events, str) else "\n".join(map(json.dumps, events))
            path.write_text(raw, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPT.with_name("session_usage.py")),
                 str(path), *args], text=True, capture_output=True, check=False,
            )
            self.assertEqual(path.read_text(encoding="utf-8"), raw)
            self.assertNotIn("PRIVATE", proc.stderr + proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertEqual(proc.returncode == 0, ok, proc.stderr + proc.stdout)
            if ok:
                if "--csv" in args:
                    return list(csv.DictReader(proc.stdout.splitlines()))
                return json.loads(proc.stdout)
            self.assertEqual(proc.stdout, "")

    def test_one_count_per_call_and_scoping(self):
        data = usage_fixture()
        full = self.meter(data)
        self.assertEqual(full["calls"], 3)
        self.assertEqual(full["turns"], 2)
        self.assertEqual(full["duration_ms"], 1200)
        self.assertEqual(full["input_tokens"], 300)
        self.assertEqual(full["cached_input_tokens"], 240)
        self.assertEqual(full["output_tokens"], 36)
        self.assertEqual(full["reasoning_output_tokens"], 15)
        self.assertEqual(full["total_tokens"], 336)
        self.assertEqual(full["uncached_input_plus_output"], 96)
        self.assertEqual(full["cached_pct_of_input"], 80)
        self.assertEqual(self.meter(data, "--turn", "2")["total_tokens"], 112)
        self.assertEqual(self.meter(data, "--calls", "1-2")["total_tokens"], 224)
        self.assertIsNone(self.meter(data, "--calls", "1,3")["duration_ms"])
        rows = self.meter(data, "--calls", "1,3", "--csv")
        self.assertEqual([(r["call"], r["turn"]) for r in rows], [("1", "1"), ("3", "2")])
        self.assertTrue(all(value.isdigit() or value == "" for row in rows for value in row.values()))

    def test_legacy_counters_and_unknown_cache(self):
        data = [x for x in usage_fixture() if x["type"] != "token_usage_record"]
        data.insert(3, data[2])
        report = self.meter(data)
        self.assertEqual(report["source"], "token_count")
        self.assertEqual(report["total_tokens"], 336)
        modern = [x for x in usage_fixture() if x["payload"].get("type") != "token_count"]
        modern[2]["payload"]["usage"].pop("cached_input_tokens")
        report = self.meter(modern)
        self.assertIsNone(report["cached_input_tokens"])
        self.assertIsNone(report["uncached_input_plus_output"])
        self.assertEqual(report["total_tokens"], 336)

    def test_invalid_usage_and_duplicate_ids(self):
        for field, value in (("input_tokens", True), ("cached_input_tokens", 101),
                             ("reasoning_output_tokens", 13), ("total_tokens", 99)):
            data = usage_fixture()
            data[2]["payload"]["usage"][field] = value
            self.meter(data, ok=False)
        for key, value in (("response_id", "PRIVATE-1"), ("thread_id", "PRIVATE-other")):
            data = usage_fixture()
            data[4]["payload"][key] = value
            self.meter(data, ok=False)
        data = usage_fixture()
        data[3]["payload"]["info"]["total_token_usage"]["cached_input_tokens"] = 79
        self.meter(data, ok=False)
        data = usage_fixture()
        data[4]["payload"]["thread_token_usage"]["cached_input_tokens"] -= 1
        self.meter(data, ok=False)

    def test_rejects_incomplete_log_and_overlapping_windows(self):
        for data in ([], usage_fixture()[:-1], '{"PRIVATE":', '{"PRIVATE":1,"PRIVATE":2}'):
            self.meter(data, ok=False)
        for args in (("--calls", "1-2,2"), ("--turn", "3"), ("--calls", "0"),
                     ("--calls", "4"), ("--turn", "2", "--calls", "2")):
            self.meter(usage_fixture(), *args, ok=False)


if __name__ == "__main__":
    unittest.main()
