#!/usr/bin/env python3
"""Portable project handbook. Python 3.10+, standard library, local files only."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

CONFIG = "project-memory.json"
TOOL = "tools/project_memory.py"
PATHS = {
    "entry": "AGENTS.md",
    "memory": "MEMORY.md",
    "index": "docs/index.md",
    "decisions": "docs/decisions.md",
    "changes": "CHANGELOG.md",
    "releases": "docs/releases.md",
    "research": "docs/research.md",
}
MODULES = {"releases", "research"}
HIDDEN = {
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    "venv",
    "vendor",
    "build",
    "dist",
    "__pycache__",
    ".venv",
    "target",
}
LIMIT = 32 * 1024 * 1024
LINK = re.compile(r'(?<!!)\[[^]\n]*\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+"[^"]*")?\)')
ANCHOR = re.compile(r"""<a\s+(?:id|name)=["']([\w.-]+)["']\s*>""", re.IGNORECASE)
SECRET = re.compile(
    rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|(?:sk-proj-|ghp_)[\w-]{24,}"
    rb"|\d{7,13}:[a-zA-Z0-9_-]{34,}"
)


def need(ok, why):
    if not ok:
        raise ValueError(why)


def object_pairs(items):
    result = {}
    for k, v in items:
        need(k not in result, f"Repeated key: {k}")
        result[k] = v
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=object_pairs)


def as_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def local(root, name):
    """Use normalized project paths and refuse links, including dangling ancestors."""
    need(
        isinstance(name, str) and name and not any(ord(c) < 32 for c in name),
        "Invalid file name",
    )
    rel = PurePosixPath(name)
    need(
        rel.parts
        and not rel.is_absolute()
        and not PureWindowsPath(name).drive
        and str(rel) == name
        and not set(name) & set('\\:*?"<>|')
        and not any(
            x.startswith(".") or x.casefold() in HIDDEN or x.endswith((" ", "."))
            for x in rel.parts
        ),
        f"Unsafe path: {name}",
    )
    p = root
    for part in rel.parts:
        if p != root and p.exists():
            need(
                p.is_dir() and not (p / ".git").exists(),
                f"Path crosses a file or repository: {name}",
            )
        p = p / part
        need(
            not p.is_symlink() and (not p.exists() or p.resolve() == p),
            f"Indirect path: {name}",
        )
    need(not p.exists() or p.is_file(), f"Not a regular file: {name}")
    return p


def validate_names(root, names):
    seen = set()
    for name in names:
        local(root, name)
        need(
            name.lower().endswith(".md") or name in {CONFIG, TOOL},
            f"Unexpected file type: {name}",
        )
        key = name.casefold()
        need(key not in seen, f"Overlapping roles or case collision: {name}")
        seen.add(key)
    for key in seen:
        need(
            all(str(p) not in seen for p in PurePosixPath(key).parents),
            f"File used as directory: {key}",
        )


def exclusive(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)


def audit(root):
    docs = {}
    other = []
    for base, dirs, files in os.walk(root, followlinks=False):
        here = Path(base)
        for d in dirs.copy():
            child = here / d
            if d.startswith(".") or d.casefold() in HIDDEN or child.is_symlink():
                dirs.remove(d)
            elif (child / ".git").exists():
                dirs.remove(d)
                other.append(child.relative_to(root).as_posix())
        for name in files:
            p = here / name
            if (
                name.lower().endswith(".md")
                and not name.startswith(".")
                and not p.is_symlink()
                and p.is_file()
            ):
                docs[p.relative_to(root).as_posix()] = p.stat().st_size
    return {
        "markdown_bytes": dict(sorted(docs.items())),
        "nested_repositories": sorted(other),
        "config_present": (root / CONFIG).is_file(),
        "scope": "no hidden folders, dependencies, symlinks or nested repos",
    }


def languages(cfg):
    """Version 1.0 used 'language' solely for document templates."""
    if "language" in cfg and "docs_language" in cfg:
        need(cfg["language"] == cfg["docs_language"], "Conflicting document languages")
    docs = cfg.get("docs_language", cfg.get("language", "en"))
    communication = cfg.get("communication_language", "auto")
    need(docs in ("en", "ru"), "Expected en or ru for docs_language")
    need(
        communication in ("auto", "en", "ru"),
        "Expected auto, en or ru for communication_language",
    )
    return docs, communication


def language_rule(cfg):
    """Give the agent a durable policy without storing a detected chat language."""
    docs, communication = languages(cfg)
    if docs == "ru":
        if communication == "auto":
            choice = (
                "С первого ответа используйте язык самого запроса пользователя. "
                "Учитывайте явный выбор языка. При неясном запросе сохраняйте язык беседы. "
                "Код, логи, цитаты, вложения и язык заказанного документа не меняют язык беседы. "
            )
        else:
            reply = "русском" if communication == "ru" else "английском"
            choice = (
                f"Общайтесь с пользователем на {reply}, если он не попросит иначе. "
            )
        return (
            "Ведите внутреннюю документацию и комментарии в коде на русском. "
            "Это включает новые записи в старых файлах, методики и журналы исследований. "
            "Сохраняйте прежние записи. Правила общения не задают язык документации. "
            f"{choice}На языке общения пишите вопросы, планы, сообщения о ходе работы, "
            "пояснения, видимые пользователю сводки рассуждений, отчёты для пользователя и ответы. "
            "Соблюдайте локализацию интерфейса. Сохраняйте исходные тексты, цитаты, "
            "команды и идентификаторы дословно."
        )
    if communication == "auto":
        choice = (
            "From the first reply, match the language of the user's own request. "
            "Honor explicit language preferences. Keep the conversation language when unclear. "
            "Ignore code, logs, quotes, attachments and requested artifact languages as signals. "
        )
    else:
        reply = "Russian" if communication == "ru" else "English"
        choice = f"Use {reply} for communication unless the user requests otherwise. "
    return (
        "Write internal documentation and code comments in English. "
        "This includes new entries in legacy files, methods and research logs. "
        "Preserve earlier entries. Communication rules do not set the documentation language. "
        f"{choice}Use the conversation language for questions, plans, progress updates, "
        "explanations, user-visible reasoning summaries, user-facing reports and final answers. "
        "Respect UI locales. Preserve original text, quotes, commands and identifiers verbatim."
    )


def configuration(root, args):
    saved = local(root, CONFIG)
    src = args.config or (saved if saved.exists() else None)
    cfg = parse(src.read_text(encoding="utf-8")) if src else {}
    keys = {
        "project",
        "language",
        "docs_language",
        "communication_language",
        "profile",
        "modules",
        "paths",
        "topics",
        "entry_bytes",
        "local_check",
    }
    need(isinstance(cfg, dict) and cfg.keys() <= keys, f"Expected only {sorted(keys)}")
    for field in (
        "project",
        "profile",
        "language",
        "docs_language",
        "communication_language",
        "modules",
        "local_check",
    ):
        if getattr(args, field, None) is not None:
            cfg[field] = getattr(args, field)
    if args.command == "init" and saved.exists():
        need(
            parse(saved.read_text(encoding="utf-8")) == cfg,
            f"{CONFIG} differs. Review and merge the configuration first.",
        )
    languages(cfg)
    profile = cfg.get("profile", "compact")
    modules = cfg.get("modules", [])
    need(
        profile in ("compact", "standard"),
        "Invalid profile or language",
    )
    need(
        isinstance(modules, list)
        and all(m in MODULES for m in modules)
        and len(modules) == len(set(modules)),
        "Invalid or repeated module",
    )
    need(type(cfg.get("local_check", False)) is bool, "local_check must be boolean")
    n = cfg.get("entry_bytes", 8192)
    need(type(n) is int and n > 0, "entry_bytes must be a positive integer")
    paths = cfg.get("paths", {})
    topics = cfg.get("topics", {})
    need(
        isinstance(paths, dict)
        and paths.keys() <= PATHS.keys()
        and isinstance(topics, dict),
        "Invalid paths or topics",
    )
    roles = (
        ["entry", "memory"]
        + (["index", "decisions", "changes"] if profile == "standard" else [])
        + modules
    )
    need(
        paths.keys() <= set(roles),
        "Enable the corresponding module or profile before mapping its path",
    )
    names = {k: paths.get(k, PATHS[k]) for k in roles}
    for label in [cfg.get("project", root.name), *topics.keys()]:
        need(
            isinstance(label, str)
            and label.strip()
            and not re.search(r"[\x00-\x1f<>\[\]`]", label),
            "Use a plain, single-line project or topic name",
        )
    files = [*names.values(), *topics.values()]
    validate_names(
        root, files + [CONFIG, TOOL] if cfg.get("local_check") else files + [CONFIG]
    )
    need(
        all(name.lower().endswith(".md") for name in files),
        "Roles must reference Markdown",
    )
    for name in topics.values():
        need((root / name).is_file(), f"Create or map the real topic first: {name}")
    return cfg, names


def draft(root, cfg, paths):
    ru = languages(cfg)[0] == "ru"

    def tr(a, b):
        return a if ru else b

    titles = {
        "entry": tr("Работа над проектом", "Working agreements"),
        "memory": tr("Текущее состояние", "Current state"),
        "index": tr("Карта проекта", "Project map"),
        "decisions": tr("Решения", "Decisions"),
        "changes": tr("История изменений", "Change history"),
        "releases": tr("Установленные версии", "Deployed versions"),
        "research": tr("Исследования", "Research"),
    }

    def links(src):
        folder = (root / paths[src]).parent
        refs = [(titles[k], v) for k, v in paths.items() if k not in (src, "entry")]
        refs += list(cfg.get("topics", {}).items())
        if src == "entry" and "index" in paths:
            refs = refs[:2]
        return " · ".join(
            f"[{k}]({quote(Path(os.path.relpath(root / v, folder)).as_posix())})"
            for k, v in refs
        )

    content = {
        "entry": language_rule(cfg)
        + "\n\n"
        + links("entry")
        + "\n\n"
        + tr(
            "Прочитайте обязательные инструкции. В длинных документах сначала найдите заголовки, затем откройте текущее состояние и нужные разделы. При пробелах расширьте поиск. Сверьте версию и открытые изменения. Ссылайтесь на одно определение правила. Различайте решение, реализацию, проверку и выпуск.\n\nПри изменении поведения обновите правило и проверку вместе. Запишите причину, область, результат и ограничения. Оставьте вопросы и следующий шаг в файле состояния. Проверьте язык новых записей и ответов по отдельности. Исключите личные данные и секреты.",
            "Read binding instructions. Scan headings in long documents, then open current state and relevant sections. Expand on gaps. Verify the revision and concurrent edits. Link to one definition per rule. Distinguish intent, implementation, verification and deployment.\n\nUpdate changed behavior, its rule and test together. Record why, scope, evidence and limits. Leave questions and the next step in the state file. Check new notes and replies for language separately. Exclude personal data and secrets.",
        ),
        "memory": tr(
            "Укажите цель, дату и последний проверенный результат со ссылкой на источник. Отделяйте гипотезы от наблюдений. Для открытых вопросов оставляйте следующий проверяемый шаг. Закрытые задачи переносите в историю.",
            "Record the goal, date and latest verified result with its source. Label hypotheses separately. Keep a testable next step for open work. Move resolved items into history.",
        ),
        "decisions": tr(
            "Запишите замысел владельца продукта и порядок приоритетов. При изменении укажите прежние и новые приоритеты, источник и названную владельцем причину. Если причина неизвестна, так и отметьте. Для каждого решения укажите дату, область, основание, подтверждённый статус, ссылку на правило и свидетельство. При замене добавьте ссылку на новую редакцию.",
            "Record the owner's product intent and priority order. On change, record previous and new priorities, the source and the owner's stated reason. Mark an unstated reason unknown. For each decision include date, scope, rationale, confirmed status, rule and evidence links. Link superseded entries to their replacements.",
        ),
        "changes": tr(
            "Фиксируйте дату, наблюдаемое изменение, версию, проверку и ограничения.",
            "Record date, visible change, version, checks and limitations.",
        ),
        "releases": tr(
            "Для каждого компонента указывайте среду, проверенную версию, дату, способ проверки и путь восстановления. Отдельно отмечайте ещё не установленные версии.",
            "Track environment, observed revision, date, verification and recovery per component. Identify pending deployments separately.",
        ),
        "research": tr(
            "Для каждого исследования запишите гипотезу, версию кода, срез данных, параметры и контрольный пример.\n\n"
            "## Как повторить\n\n"
            "Укажите рабочий каталог, точную команду запуска или порядок действий, версии зависимостей и условия среды. Если есть случайность, укажите начальное значение генератора.\n\n"
            "## Как сверить результат\n\n"
            "Назовите измеряемую величину, эталон и критерий совпадения, включая допустимое отклонение. Отдельно запишите наблюдение, ограничения и статус решения. Отмечайте, если повторный запуск ещё не проводился.",
            "For each study record the hypothesis, code revision, input snapshot, parameters and baseline.\n\n"
            "## Reproduce\n\n"
            "Give the working directory, exact command or procedure, dependency versions, environment and random seed if relevant.\n\n"
            "## Compare\n\n"
            "Name the metric, expected value and match criterion including any tolerance. Separate observations, limitations and decision status. Flag any unverified reproduction.",
        ),
    }
    if "index" in paths:
        content["index"] = links("index")
    else:
        for key in ("decisions", "changes"):
            content["memory"] += "\n\n## " + titles[key] + "\n\n" + content[key]
    if cfg.get("local_check"):
        content["entry"] += (
            "\n\n"
            + tr("Из корня выполните", "From the root run")
            + f" `python3 {TOOL} check`."
        )
    title = cfg.get("project", root.name)
    result = {
        path: f"# {title} — {titles[key]}\n\n{content[key]}\n".encode()
        for key, path in paths.items()
    }
    if cfg:
        result[CONFIG] = as_bytes(cfg)
    if cfg.get("local_check"):
        result[TOOL] = Path(__file__).read_bytes()
    return result


def init(root, cfg, paths, apply):
    proposed = draft(root, cfg, paths)
    create = [k for k in proposed if not (root / k).exists()]
    keep = [k for k in proposed if k not in create]
    if cfg.get("local_check") and TOOL in keep:
        need(
            (root / TOOL).read_bytes() == proposed[TOOL],
            "Local helper differs. Compare before upgrading.",
        )
    if apply:
        for name in create:
            exclusive(local(root, name), proposed[name])
    return {
        "mode": "created" if apply else "preview",
        "new": create,
        "preserved": keep,
        "language_guidance": language_rule(cfg),
        "merge_guidance": paths["entry"] in keep
        and language_rule(cfg)
        not in (root / paths["entry"]).read_text(encoding="utf-8"),
        "next": "Merge links into preserved files and replace prompts with verified project context. Then run check.",
    }


def blocks(text):
    return re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1\s*$", "", text)


def sections(text):
    """Split at ATX headings outside backtick and tilde fences, keeping line numbers."""
    fence = None
    start, title, body = 0, "(preamble)", []
    for n, line in enumerate(text.splitlines(keepends=True), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
        elif match := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = match[1]
        elif match := re.match(r"^ {0,3}(#{1,6})[ \t]+(.+)", line):
            if body:
                yield start, title, "".join(body)
            start, title, body = n, match[2].strip(), []
        body.append(line)
    if body:
        yield start, title, "".join(body)


def focus(root, name, query, section, offset):
    """Return a bounded local map or one excerpt. No index files or recursive reads."""
    need(isinstance(name, str) and name.lower().endswith(".md"), "Choose a Markdown page")
    raw = local(root, name).read_bytes()
    parts = list(sections(raw.decode("utf-8-sig")))
    need(offset >= 0, "Invalid offset")
    out = {"page": name, "sha256": hashlib.sha256(raw).hexdigest()}
    if section is not None:
        body = next((part for num, _, part in parts if num == section), None)
        need(body is not None, "Select a section number from the outline")
        need(offset < len(body), "Offset outside section")
        chunk = body[offset:offset + 2400]
        end = offset + len(chunk)
        out.update(section=section, excerpt=chunk, next_offset=end if end < len(body) else None)
        return out
    term = query.strip().casefold() if query else ""
    rows = [
        [num, title[:96], len(body)] for num, title, body in parts
        if not term or term in body.casefold()
    ]
    need(offset == 0 or offset < len(rows), "Offset outside outline")
    end = offset + 16
    out.update(
        columns=["section", "heading", "characters"],
        matches=len(rows), outline=rows[offset:end],
        next_offset=end if end < len(rows) else None,
    )
    return out


def check(root, cfg, paths):
    files = [*paths.values(), *cfg.get("topics", {}).values()]
    errors = []
    warnings = []
    texts = {}
    tags = {}
    sections = {}
    seen = {}
    for name in files:
        p = local(root, name)
        if not p.is_file() or not p.stat().st_size:
            errors.append(f"Missing or empty file: {name}")
            continue
        raw = p.read_text(encoding="utf-8")
        if not raw.strip():
            errors.append(f"Blank file: {name}")
        text = blocks(raw)
        texts[name] = text
        ids = ANCHOR.findall(re.sub(r"`[^`\n]+`", "", text))
        for tag in ids:
            if tag in tags:
                errors.append(f"Duplicate rule #{tag}: {tags[tag]}, {name}")
            tags[tag] = name
        headings = re.findall(r"(?m)^#{1,6}\s+(.+?)\s*$", text)
        sections[name] = set(ids) | {
            re.sub(r"[^\w -]", "", h.lower()).strip().replace(" ", "-")
            for h in headings
        }
        for para in text.split("\n\n"):
            norm = " ".join(para.casefold().split())
            if len(norm) >= 140 and not norm.startswith(("#", "|")):
                if norm in seen:
                    warnings.append(f"Similar paragraph: {seen[norm]}, {name}")
                seen[norm] = name
    entry = paths["entry"]
    if entry in texts and language_rule(cfg) not in texts[entry]:
        if re.search(
            r"(?m)^(Write internal documentation and code comments in English\.|Ведите внутреннюю документацию и комментарии в коде на русском\.)",
            texts[entry],
        ):
            errors.append(
                "Generated language rule differs from the current configuration. Reconcile the entry."
            )
        else:
            warnings.append("Custom entry. Verify both language preferences manually.")
    override = root / "AGENTS.override.md"
    if entry == "AGENTS.md" and (override.exists() or override.is_symlink()):
        warnings.append(
            "AGENTS.override.md may take precedence. Verify the actual entry point."
        )
    if entry in texts and (root / entry).stat().st_size > cfg.get("entry_bytes", 8192):
        errors.append(f"Entry exceeds the configured byte budget: {entry}")
    if cfg.get("local_check") and not local(root, TOOL).is_file():
        errors.append(f"Missing portable checker: {TOOL}")
    graph = {name: set() for name in files}
    for name, text in texts.items():
        for a, b in LINK.findall(re.sub(r"`[^`\n]+`", "", text)):
            value = a or b
            url = urlsplit(value)
            if url.scheme or url.netloc:
                continue
            base = root / name
            dest = base.parent / unquote(url.path) if url.path else base
            target = dest.resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"Broken or external file link in {name}: {value}")
                continue
            rel = target.relative_to(root).as_posix()
            if rel in graph:
                graph[name].add(rel)
                if url.fragment and unquote(url.fragment) not in sections.get(
                    rel, set()
                ):
                    errors.append(f"Unknown section in {name}: {value}")
    reachable = set()
    todo = [entry]
    while todo:
        page = todo.pop()
        if page not in reachable:
            reachable.add(page)
            todo.extend(graph[page] - reachable)
    errors.extend(
        f"No route from {entry} to {name}" for name in files if name not in reachable
    )
    return {
        "entry": entry,
        "pages": len(texts),
        "rule_ids": len(tags),
        "errors": errors,
        "warnings": warnings,
    }


def snapshot(root, cfg, paths, archive, apply):
    need(
        archive and not archive.exists() and not archive.is_symlink(),
        "Choose a fresh --archive path",
    )
    need(
        not archive.resolve().is_relative_to(root),
        "Keep the snapshot outside the source tree",
    )
    selected = [*paths.values(), *cfg.get("topics", {}).values()]
    if (root / CONFIG).is_file():
        need(
            parse((root / CONFIG).read_text(encoding="utf-8")) == cfg,
            "Snapshot requires the saved config",
        )
        selected.append(CONFIG)
    elif cfg:
        raise ValueError(
            "Save the reviewed configuration in the project before making a snapshot"
        )
    if cfg.get("local_check"):
        selected.append(TOOL)
    paths_by_name = {name: local(root, name) for name in selected}
    need(
        len(selected) <= 512
        and sum(p.stat().st_size for p in paths_by_name.values()) <= LIMIT,
        "Keep snapshots within 512 files and 32 MiB",
    )
    data = {}
    for name, path in paths_by_name.items():
        raw = path.read_bytes()
        need(not SECRET.search(raw), f"Possible secret in {name}. Review the selection")
        need(
            name != TOOL or raw == Path(__file__).read_bytes(),
            "Unexpected helper content",
        )
        data[name] = raw
    if apply:
        digest = {name: hashlib.sha256(raw).hexdigest() for name, raw in data.items()}
        with archive.open("xb") as handle, ZipFile(handle, "w", ZIP_DEFLATED) as z:
            for name, raw in data.items():
                z.writestr(name, raw)
            z.writestr("SHA256SUMS.json", as_bytes(digest))
    return {"mode": "snapshot" if apply else "preview", "files": selected}


def restore(root, archive, apply):
    need(
        not root.exists() and root.parent.is_dir(),
        "Restore only to a new directory with an existing parent",
    )
    need(archive and archive.is_file(), "Specify an existing --archive")
    with ZipFile(archive) as z:
        infos = z.infolist()
        need(
            len(infos) <= 513
            and sum(i.file_size for i in infos) <= LIMIT + 1024 * 1024,
            "Archive too large",
        )
        need(
            all(not stat.S_ISLNK(i.external_attr >> 16) for i in infos),
            "Symlink in archive",
        )
        names = z.namelist()
        need(
            len(names) == len(set(names)) and "SHA256SUMS.json" in names,
            "Invalid archive directory",
        )
        proofs = parse(z.read("SHA256SUMS.json"))
        need(
            isinstance(proofs, dict)
            and proofs
            and set(proofs) == set(names) - {"SHA256SUMS.json"},
            "Snapshot file list mismatch",
        )
        validate_names(root, proofs)
        data = {}
        for name, sha in proofs.items():
            payload = z.read(name)
            need(
                hashlib.sha256(payload).hexdigest() == sha, f"Checksum mismatch: {name}"
            )
            need(
                name != TOOL or payload == Path(__file__).read_bytes(),
                "Restore with the matching helper version",
            )
            data[name] = payload
    if apply:
        root.mkdir(mode=0o700)
        for name, payload in data.items():
            exclusive(local(root, name), payload)
    return {"mode": "restored" if apply else "verified", "files": len(data)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    for verb in ("audit", "init", "check", "focus", "snapshot", "restore"):
        p = commands.add_parser(verb)
        p.add_argument("--root", type=Path, default=Path.cwd())
        if verb in ("init", "check"):
            p.add_argument("--config", type=Path)
        if verb == "focus":
            p.set_defaults(config=None)
            p.add_argument("--page", help="Project-relative Markdown path, default state page")
            choice = p.add_mutually_exclusive_group()
            choice.add_argument("--find", help="Filter headings by literal text anywhere in a section")
            choice.add_argument("--section", type=int, help="Heading line number or 0 for preamble")
            p.add_argument("--offset", type=int, default=0, help="Resume from next_offset")
        if verb == "init":
            p.add_argument(
                "--language", choices=["ru", "en"], help="Legacy document language only"
            )
            p.add_argument(
                "--docs-language",
                choices=["ru", "en"],
                help="Internal documents (default en)",
            )
            p.add_argument(
                "--communication-language",
                choices=["auto", "ru", "en"],
                help="User communication (default auto, match the user's language)",
            )
            p.add_argument("--project")
            p.add_argument("--profile", choices=["compact", "standard"])
            p.add_argument("--modules", nargs="+", choices=sorted(MODULES))
            p.add_argument("--local-check", action="store_true", default=None)
        if verb in ("init", "snapshot", "restore"):
            p.add_argument(
                "--apply", action="store_true", help="Write the previewed new files"
            )
        if verb in ("snapshot", "restore"):
            p.add_argument("--archive", type=Path, required=True)
    args = cli.parse_args()
    os.umask(0o077)
    root = args.root.resolve()
    if args.command == "restore":
        need(not args.root.is_symlink(), "Refusing a symlink as the restore target")
        out = restore(root, args.archive, args.apply)
    else:
        need(root.is_dir(), "Choose an existing project directory")
        if args.command == "focus":
            page = args.page if args.page is not None else configuration(root, args)[1]["memory"]
            out = focus(root, page, args.find, args.section, args.offset)
        elif args.command == "audit":
            out = audit(root)
        else:
            if args.command == "snapshot":
                args.config = None
            cfg, paths = configuration(root, args)
            if args.command == "init":
                out = init(root, cfg, paths, args.apply)
            elif args.command == "snapshot":
                out = snapshot(root, cfg, paths, args.archive, args.apply)
            else:
                out = check(root, cfg, paths)
                first = draft(root, cfg, paths)[paths["memory"]]
                state = root / paths["memory"]
                if state.is_file() and state.read_bytes() == first:
                    out["warnings"].append(
                        "State is still a template. Add verified context and next steps."
                    )
    if args.command == "focus":
        print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    else:
        sys.stdout.write(as_bytes(out).decode())
    return int(bool(out.get("errors")))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, RuntimeError, BadZipFile) as exc:
        sys.exit(f"project-memory: {exc}")
