"""Build a local static dependency graph from the Fable Realm Project Index."""
import argparse
import ast
import json
import posixpath
import re
from collections import Counter, defaultdict
from html.parser import HTMLParser
from importlib.util import resolve_name
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit

from .project_index import MAX_PYTHON_BYTES, build_index, source_file
from .repository import workspace_root

UI_ASSETS = "src/fable_realm/ui/assets/interface"
ANALYZED_SUFFIXES = {".py", ".html", ".css", ".js", ".svg"}
CSS_REFERENCE = re.compile(
    r'''url\(\s*(?:"([^"]+)"|'([^']+)'|([^'"\s)]+))\s*\)|@import\s+["']([^"']+)["']''',
    re.IGNORECASE,
)
JS_REFERENCE = re.compile(
    r'''(?m)(?:^\s*(?:import|export)\s+(?:[^;'"]*?\s+from\s+)?|\bimport\s*\(\s*)["'](\.\.?/[^"'\r\n]+)["']'''
)
COMMENT = re.compile(r"/\*.*?\*/|(?m:^\s*//[^\n]*)", re.DOTALL)


def module_name(path):
    parts = list(PurePosixPath(path).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def dotted_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value)
        return f"{parent}.{node.attr}" if parent else ""
    return ""


def string_value(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def component_directory(node):
    if isinstance(node, ast.Call) and dotted_name(node.func) == "str" and len(node.args) == 1:
        node = node.args[0]
    if not isinstance(node, (ast.Call, ast.BinOp)):
        return None

    def current_file(value):
        return (
            isinstance(value, ast.Call)
            and dotted_name(value.func) in {"Path", "pathlib.Path"}
            and len(value.args) == 1 and dotted_name(value.args[0]) == "__file__"
        )

    if (
        isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == "with_name" and len(node.args) == 1
        and current_file(node.func.value)
    ):
        return string_value(node.args[0])
    if (
        isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
        and isinstance(node.left, ast.Attribute) and node.left.attr == "parent"
        and current_file(node.left.value)
    ):
        return string_value(node.right)
    return None


def invoked_python(arguments, modules):
    if not isinstance(arguments, (ast.List, ast.Tuple)) or not arguments.elts:
        return None
    executable, *options = arguments.elts
    if dotted_name(executable) != "sys.executable":
        return None
    for index, option in enumerate(options):
        value = string_value(option)
        if value in {"-B", "-I", "-s", "-S", "-u"}:
            continue
        if value == "-m" and index + 1 < len(options):
            return modules.get(string_value(options[index + 1]))
        if value and not value.startswith("-") and value.endswith(".py"):
            normalized = posixpath.normpath(value)
            return modules.get(module_name(normalized))
        break
    return None


def python_references(tree, source, modules, is_test):
    name = module_name(source)
    package = name if source.endswith("/__init__.py") else name.rpartition(".")[0]
    import_kind = "test_import" if is_test else "python_import"
    source_folder = posixpath.dirname(source)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield modules.get(alias.name), import_kind, node.lineno
        elif isinstance(node, ast.ImportFrom):
            parent = node.module or ""
            if node.level:
                try:
                    parent = resolve_name("." * node.level + parent, package)
                except ImportError:
                    continue
            if node.module:
                yield modules.get(parent), import_kind, node.lineno
            for alias in node.names:
                child = modules.get(f"{parent}.{alias.name}") if parent else modules.get(alias.name)
                yield child or modules.get(parent), import_kind, node.lineno
        elif isinstance(node, ast.Call):
            qualified = dotted_name(node.func)
            function = qualified.rsplit(".", 1)[-1]
            first = string_value(node.args[0]) if node.args else None
            if function == "read_ui_asset" and first:
                target = local_reference(UI_ASSETS, first)
                yield target, "python_asset", node.lineno
            elif function == "declare_component":
                for keyword in node.keywords:
                    if keyword.arg == "path":
                        directory = component_directory(keyword.value)
                        if directory:
                            target = local_reference(source_folder, directory + "/index.html")
                            yield target, "python_component", node.lineno
            elif function in {"import_module", "__import__"} and first:
                yield modules.get(first), import_kind, node.lineno
            elif is_test and qualified in {"subprocess.run", "subprocess.check_call", "subprocess.check_output", "subprocess.Popen"} and node.args:
                yield invoked_python(node.args[0], modules), "test_execution", node.lineno
            elif is_test and first and (
                function == "patch" or qualified == "monkeypatch.setattr"
            ):
                # A dotted patch target ends in an attribute, possibly on a class.
                target = first.rpartition(".")[0]
                while target and target not in modules:
                    target = target.rpartition(".")[0]
                yield modules.get(target), "test_patch", node.lineno


def local_reference(folder, reference):
    try:
        parts = urlsplit(reference.strip())
    except ValueError:
        return None
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path)
    if not path or path.startswith("/") or "\\" in path:
        return None
    return posixpath.normpath(posixpath.join(folder, path))


def text_references(text, pattern, first_line=1):
    # Keep offsets and line numbers when removing comments.
    clean = COMMENT.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)
    line = first_line
    previous = 0
    for match in pattern.finditer(clean):
        line += clean.count("\n", previous, match.start())
        previous = match.start()
        yield next(value for value in match.groups() if value is not None), line


class MarkupReferences(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.references = []
        self.inline = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        keys = {
            "script": ("src",), "link": ("href",), "img": ("src",),
            "source": ("src",), "video": ("src", "poster"), "audio": ("src",),
            "iframe": ("src",), "image": ("href", "xlink:href"), "use": ("href", "xlink:href"),
        }
        line, _ = self.getpos()
        for key in keys.get(tag, ()):
            if values.get(key):
                self.references.append((values[key], line))
        if tag in {"style", "script"}:
            self.inline = tag
        if values.get("style"):
            self.references.extend(text_references(values["style"], CSS_REFERENCE, line))

    def handle_endtag(self, tag):
        if self.inline == tag:
            self.inline = None

    def handle_data(self, data):
        if self.inline:
            pattern = CSS_REFERENCE if self.inline == "style" else JS_REFERENCE
            self.references.extend(text_references(data, pattern, self.getpos()[0]))


def frontend_references(data, source, suffix):
    text = data.decode("utf-8-sig")
    if suffix in {".html", ".svg"}:
        markup = MarkupReferences()
        markup.feed(text)
        markup.close()
        references = markup.references
    else:
        references = text_references(text, CSS_REFERENCE if suffix == ".css" else JS_REFERENCE)
    folder = posixpath.dirname(source)
    for reference, line in references:
        yield local_reference(folder, reference), "frontend_reference", line


def build_dependency_graph(start=None, *, index=None):
    """Return file nodes and directed, evidenced references from the local tree."""
    root = workspace_root(start)
    if index is None:
        index = build_index(root)
    nodes = [{"path": entry["path"], "kind": entry["kind"]} for entry in index["files"]]
    paths = {node["path"] for node in nodes}
    modules = {}
    module_stems = defaultdict(list)
    for node in nodes:
        path = node["path"]
        if path.endswith(".py"):
            name = module_name(path)
            modules[name] = path
            if name.startswith("src.fable_realm"):
                modules[name.removeprefix("src.")] = path
            if node["kind"] == "python" and not path.endswith("/__init__.py"):
                module_stems[PurePosixPath(path).stem].append(path)

    links = defaultdict(set)
    analysis_skipped = {}
    for node in nodes:
        source = node["path"]
        suffix = PurePosixPath(source).suffix
        if suffix not in ANALYZED_SUFFIXES:
            continue
        try:
            file = source_file(root, source)
            if file is None:
                analysis_skipped[source] = "missing_or_unsafe"
                continue
            path, size = file
            if size > MAX_PYTHON_BYTES:
                analysis_skipped[source] = "size_limit"
                continue
            with path.open("rb") as stream:
                data = stream.read(MAX_PYTHON_BYTES + 1)
            if len(data) > MAX_PYTHON_BYTES:
                analysis_skipped[source] = "size_limit"
                continue
        except (OSError, ValueError):
            analysis_skipped[source] = "unreadable_or_unsafe"
            continue

        is_test = node["kind"] == "test"
        try:
            if suffix == ".py":
                references = list(python_references(ast.parse(data), source, modules, is_test))
            else:
                references = list(frontend_references(data, source, suffix))
        except (ValueError, SyntaxError, RecursionError):
            analysis_skipped[source] = "parse_error"
            continue

        for target, kind, line in references:
            if target in paths and target != source:
                links[source, target, kind].add(line)

        stem = PurePosixPath(source).stem
        matches = module_stems.get(stem.removeprefix("test_"), [])
        if (
            is_test and suffix == ".py" and stem.startswith("test_") and len(matches) == 1
            and not any(target == matches[0] and kind.startswith("test_") for target, kind, _ in references)
        ):
            links[source, matches[0], "test_name"]

    edges = [
        {"source": source, "target": target, "kind": kind, "lines": sorted(lines)}
        for (source, target, kind), lines in sorted(links.items())
    ]
    return {
        "version": 1,
        "index_version": index["version"],
        "summary": {
            "nodes": len(nodes),
            "edges": len(edges),
            "by_kind": dict(sorted(Counter(edge["kind"] for edge in edges).items())),
            "analysis_skipped": dict(sorted(Counter(analysis_skipped.values()).items())),
        },
        "nodes": nodes,
        "edges": edges,
        "analysis_skipped": analysis_skipped,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary", action="store_true", help="Print statistics only.")
    mode.add_argument("--file", metavar="PATH", help="Print direct links to and from an indexed path.")
    args = parser.parse_args()
    try:
        graph = build_dependency_graph()
    except (OSError, ValueError) as error:
        parser.exit(2, f"Dependency Graph: {error}\n")
    if args.summary:
        graph = graph["summary"]
    elif args.file:
        path = args.file.replace("\\", "/").removeprefix("./")
        if not any(node["path"] == path for node in graph["nodes"]):
            parser.exit(2, "Dependency Graph: file is absent from Project Index.\n")
        graph = {
            "path": path,
            "outgoing": [edge for edge in graph["edges"] if edge["source"] == path],
            "incoming": [edge for edge in graph["edges"] if edge["target"] == path],
        }
    print(json.dumps(graph, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

