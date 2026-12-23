"""Propose exportable project files from a task description and static dependencies."""
from collections import Counter, defaultdict
import math
from pathlib import PurePosixPath
import re
import unicodedata

from .dependency_graph import build_dependency_graph
from .project_index import allowed_path, build_index, candidate_paths, source_file
from .repository import EXTENSIONS, ROOT_FILES, SOURCE_ROOTS, qualify

MAX_TASK_LENGTH = 4000
MAX_FILES = 12
MAX_BYTES = 400_000
EXTENDED_BYTES = 750_000
CONTEXT_LIMITS = {
    "minimal": (6, 250_000),
    "recommended": (MAX_FILES, MAX_BYTES),
    "extended": (20, EXTENDED_BYTES),
}
INSTRUCTIONS = ("AGENTS_INSTANT.md", "AGENTS.md")
STOP = set(
    "a albo aby dla do i jak na o od po pod przy sie to w we z za ze "
    "popraw napraw zmien dodaj sprawdz zrob ustaw zadanie plik pliki "
    "fix update change add improve check the of to and in this for a an is"
    .split()
)
# Map common Polish inflections to terms used in source identifiers.
ALIASES = (
    ("kolorowan", ("coloring", "book")), ("kolejk", ("queue",)),
    ("przycisk", ("button",)), ("szuflad", ("drawer",)), ("nawigac", ("navigation",)),
    ("podroz", ("journey",)), ("logowan", ("auth", "account", "login")),
    ("wylog", ("logout", "session")), ("sesj", ("session",)),
    ("rozlicz", ("usage",)), ("nalicz", ("usage",)), ("token", ("token", "usage")),
    ("zuzyc", ("usage",)), ("zapis", ("save",)), ("scen", ("scene",)),
    ("rozdzial", ("chapter",)), ("opowiad", ("story",)), ("czytnik", ("reader",)),
    ("ksiazk", ("book",)), ("wydani", ("edition",)), ("okladk", ("cover",)),
    ("postac", ("character",)), ("plan", ("blueprint",)), ("koncepc", ("concept",)),
    ("dialog", ("dialogue",)), ("ilustr", ("illustration",)), ("obraz", ("image",)),
    ("animac", ("animation",)), ("uklad", ("layout",)), ("powrot", ("return",)),
)
GENERIC = {"page", "render", "state", "test", "service", "project", "main", "aion", "fable", "realm"}
BLOCKED_STEMS = {"auth", "api_key", "api_keys", "access_token", "access_tokens", "password", "passwords"}
EDGE_PRIORITY = {
    "python_component": 7, "python_asset": 6, "frontend_reference": 7,
    "python_import": 2, "test_import": 5, "test_execution": 5, "test_patch": 4, "test_name": 1,
}


def terms(text):
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    text = unicodedata.normalize("NFKD", text.casefold().replace("ł", "l"))
    text = "".join(char for char in text if not unicodedata.combining(char))
    words = re.findall(r"[a-z0-9]+", text)
    return {word for word in words if len(word) > 1 and word not in STOP}


def task_terms(task):
    result = terms(task)
    for word in tuple(result):
        for prefix, expansions in ALIASES:
            if word.startswith(prefix):
                result.update(expansions)
    if result & {"konto", "konta", "kontem", "koncie", "kontu", "kont"}:
        result.add("account")
    return result - GENERIC


def possible_source(path):
    if path in ROOT_FILES:
        return True
    file = PurePosixPath(path)
    return (
        path.startswith(SOURCE_ROOTS)
        and file.suffix in EXTENSIONS
        and file.stem.casefold() not in BLOCKED_STEMS
        and (not path.startswith("tests/eidos/") or path.startswith("tests/eidos/fixtures/"))
    )


def mentioned_files(entries, task):
    """Prefer named files as anchors, without fuzzy substring matching."""
    literal = task.casefold().replace("\\", "/")
    result = set()
    for path in entries:
        name = PurePosixPath(path).name.casefold()
        for candidate in (path.casefold(), name):
            pattern = r"(?<![\w./-])" + re.escape(candidate) + r"(?![\w./-])"
            if re.search(pattern, literal):
                result.add(path)
    return result


def rank_matches(entries, task):
    query = task_terms(task)
    literal = task.casefold().replace("\\", "/")
    matches = {}
    frequency = Counter()
    for path, entry in entries.items():
        name = PurePosixPath(path)
        basename = query & terms(name.stem)
        location = query & terms(str(name.parent))
        symbols = set()
        for symbol in entry.get("symbols", []):
            symbols.update(query & terms(symbol["name"]))
        matched = basename | location | symbols
        explicit = re.search(r"(?<![\w./-])" + re.escape(path.casefold()) + r"(?![\w./-])", literal)
        filename = re.search(r"(?<![\w./-])" + re.escape(name.name.casefold()) + r"(?![\w./-])", literal)
        if matched or explicit or filename:
            matches[path] = basename, location, symbols, matched, explicit, filename
            frequency.update(matched)

    scores = {}
    named_matches = set()
    ui_task = bool(re.search(r"\b(?:widok\w*|ekran\w*|kolumn\w*|tabel\w*|przycisk\w*|view|screen|column|button|table|dashboard)\b",
                             " ".join(task_terms(task))))
    database_task = bool(terms(task) & {"sql", "ddl", "migration", "database", "repository", "baza", "bazie", "postgresql", "backend"})
    for path, (basename, location, symbols, matched, explicit, filename) in matches.items():
        weight = {term: 1 + math.log((len(entries) + 1) / (frequency[term] + 1)) for term in matched}
        score = sum(
            weight[term] * (5 if term in basename else 2 if term in symbols else 0.6)
            for term in matched
        )
        score += 12 * len(basename) * max(0, len(basename) - 1) / 2
        if ui_task and not database_task and path.startswith("src/fable_realm/ui/") and basename:
            score *= 1.8
        if entries[path]["kind"] == "documentation":
            score *= 0.65
        if entries[path]["kind"] == "test":
            score *= 0.7
        if explicit or filename:
            score += 200 if explicit else 100
        if explicit or filename or basename:
            named_matches.add(path)
        if explicit or filename or basename or symbols:
            scores[path] = score
    return scores, named_matches


def related_files(graph, seeds, entries, scores, named_matches):
    incoming = Counter(edge["target"] for edge in graph["edges"] if edge["kind"] == "python_import")
    adjacent = defaultdict(list)
    for edge in graph["edges"]:
        source, target, kind = edge["source"], edge["target"], edge["kind"]
        if kind in EDGE_PRIORITY:
            adjacent[source].append((target, kind, True))
            adjacent[target].append((source, kind, False))

    order = {}
    for seed_rank, seed in enumerate(seeds):
        for relative, kind, outgoing in adjacent[seed]:
            if relative not in entries or relative in seeds:
                continue
            if kind == "python_import" and not outgoing and incoming[seed] > 4 and relative not in named_matches:
                continue
            if kind.startswith("test_") and outgoing:
                continue
            score = EDGE_PRIORITY[kind] * 4 + min(scores.get(relative, 0), 30) / 2 - seed_rank * 2
            if kind == "python_import":
                score -= min(incoming[relative], 15)
                if not outgoing:
                    score -= 2
            record = (score, kind, seed)
            if relative not in order or record > order[relative]:
                order[relative] = record
            if kind == "python_component" and outgoing:
                for asset, asset_kind, asset_outgoing in adjacent[relative]:
                    if asset_outgoing and asset_kind == "frontend_reference" and asset in entries:
                        nested = (score - 1, asset_kind, relative)
                        if asset not in order or nested > order[asset]:
                            order[asset] = nested
    return sorted(order.items(), key=lambda item: (-item[1][0], item[0]))


def select_files(root, index, graph, task, *, max_files=MAX_FILES, max_bytes=MAX_BYTES):
    entries = {
        file["path"]: file for file in index["files"]
        if allowed_path(file["path"]) and possible_source(file["path"]) and file["path"] not in INSTRUCTIONS
    }
    scores, named_matches = rank_matches(entries, task)
    explicit = mentioned_files(entries, task)
    candidates = explicit or named_matches or scores
    ranked = sorted(candidates, key=lambda path: (-scores[path], path))
    if not explicit:
        # Empty package initializers and test files should not crowd out source anchors.
        primary = [path for path in ranked if not path.endswith("/__init__.py")
                   and entries[path]["kind"] not in {"test", "documentation"}]
        if primary:
            ranked = primary
        query = terms(task)
        ui_task = any(word.startswith(("widok", "ekran", "kolumn", "tabel", "przycisk"))
                      or word in {"view", "screen", "column", "button", "dashboard", "table"} for word in query)
        database_task = query & {"sql", "ddl", "migration", "database", "repository", "baza", "bazie", "postgresql", "backend"}
        if ui_task and not database_task:
            semantic = task_terms(task) - {"view", "screen", "column", "dashboard", "table", "ui"}
            ui_sources = [path for path in ranked if path.startswith("src/fable_realm/ui/")
                          and terms(PurePosixPath(path).stem) & semantic]
            if ui_sources:
                ranked = ui_sources
    if not ranked:
        return []

    selected = {}
    total = 0

    def add(path, entry, reason, related_to=None):
        nonlocal total
        size = entry["size_bytes"]
        if path in selected or len(selected) >= max_files or total + size > max_bytes:
            return False
        try:
            qualified = qualify(root, path)
            # Metadata alone cannot prove that the file can be exported.
            with qualified.open("rb") as stream:
                stream.read(1)
        except (ValueError, OSError):
            return False
        selected[path] = {"path": path, "size_bytes": size, "reason": reason}
        if related_to:
            selected[path]["related_to"] = related_to
        total += size
        return True

    for entry in index["files"]:
        if entry["path"] in INSTRUCTIONS:
            add(entry["path"], entry, "instructions")

    seeds = []
    for path in ranked:
        if not explicit and (len(seeds) == 4 or scores[path] < scores[ranked[0]] * 0.40):
            break
        if add(path, entries[path], "task_match"):
            seeds.append(path)
    if not seeds:
        return []

    frontend = defaultdict(list)
    for edge in graph["edges"]:
        if edge["kind"] == "frontend_reference" and edge["target"] in entries:
            frontend[edge["source"]].append(edge["target"])

    def follow_assets(path, depth=2):
        # Only follow outgoing references of already selected files.
        # A depth limit and the selected-set check also stop import cycles.
        if depth <= 0:
            return
        for target in sorted(set(frontend[path])):
            if add(target, entries[target], "frontend_reference", path):
                follow_assets(target, depth - 1)

    for path in seeds:
        follow_assets(path)

    for path, (_, reason, related_to) in related_files(graph, seeds, entries, scores, named_matches):
        if reason == "frontend_reference" and related_to not in selected:
            continue
        if path.endswith("/__init__.py") and path not in explicit and path not in named_matches:
            continue
        if add(path, entries[path], reason, related_to):
            follow_assets(path)
    return list(selected.values())


def propose_variants(root, task):
    """Read the repository locally and return the exact list for review."""
    if not isinstance(task, str) or not task.strip() or len(task) > MAX_TASK_LENGTH:
        raise ValueError(f"Enter a task of 1 to {MAX_TASK_LENGTH} characters.")
    index = build_index(root)
    graph = build_dependency_graph(root, index=index)
    return {
        variant: select_files(root, index, graph, task, max_files=count, max_bytes=size)
        for variant, (count, size) in CONTEXT_LIMITS.items()
    }


def propose_files(root, task):
    return propose_variants(root, task)["recommended"]



def search_sources(root, query):
    """Find exportable entries in the same path inventory as Project Index."""
    query = query.strip().replace("\\", "/").removeprefix("./").casefold()
    if not 2 <= len(query) <= 240:
        raise ValueError("Wpisz od 2 do 240 znaków nazwy lub ścieżki.")
    matches = []
    for path in candidate_paths(root):
        if not allowed_path(path) or not possible_source(path):
            continue
        normalized = path.casefold()
        if query not in normalized:
            continue
        name = PurePosixPath(normalized).name
        rank = (query != normalized, query != name, not name.startswith(query), len(path), path)
        matches.append((rank, path))

    files = []
    for _, path in sorted(matches):
        try:
            qualify(root, path)
            source = source_file(root, path)
        except (OSError, ValueError):
            continue
        if source is not None and source[1] <= EXTENDED_BYTES:
            files.append({"path": path, "size_bytes": source[1], "reason": "index_search"})
            if len(files) == 12:
                break
    return files
