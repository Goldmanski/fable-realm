"""Static inspection of the exact results prepared by the EIDOS planner.

Never load, import or execute the proposed source files.
"""
import ast
import importlib.util
import json
from pathlib import PurePosixPath

from tools.eidos.project_index import allowed_path, candidate_paths, source_file


LOCAL_PREFIXES = ("src.fable_realm", "fable_realm", "tools.eidos", "tests")


def module_names(path):
    parts = PurePosixPath(path).with_suffix("").parts
    if parts[-1] == "__init__":
        parts = parts[:-1]
    names = {".".join(parts[:index]) for index in range(1, len(parts) + 1)}
    names.update(name[4:] for name in tuple(names) if name.startswith("src.fable_realm"))
    return names


def local_imports(tree, path):
    parts = PurePosixPath(path).parts[:-1]
    package = ".".join(parts)
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            name = node.module or ""
            if node.level:
                try:
                    name = importlib.util.resolve_name("." * node.level + name, package)
                except (ImportError, ValueError):
                    continue
            # Imported attributes may be functions or submodules; check only the base.
            found.add(name)
    return {name for name in found if any(
        name == prefix or name.startswith(prefix + ".") for prefix in LOCAL_PREFIXES
    )}


def inventory(root, rows):
    paths = {path for path in candidate_paths(root)
             if path.endswith(".py") and allowed_path(path) and source_file(root, path)}
    before = set(paths)
    for row in rows:
        if row.path.endswith(".py"):
            if row.after is None:
                paths.discard(row.path)
            else:
                paths.add(row.path)
    return before, paths


def modules(paths):
    return set().union(*(module_names(path) for path in paths))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def quality_report(root, rows):
    """Return blocking errors and a human-readable report for a READY plan."""
    errors, warnings, hints = [], [], set()
    python_count = json_count = 0
    try:
        before_paths, after_paths = inventory(root, rows)
        before_modules, after_modules = modules(before_paths), modules(after_paths)
    except (OSError, ValueError, RuntimeError) as error:
        before_paths = after_paths = None
        warnings.append(f"Local import and test inventory UNVERIFIED: {error}")
    for row in rows:
        if row.after is None:
            continue
        path = row.path
        if path.endswith(".json"):
            json_count += 1
            try:
                json.loads(row.after, object_pairs_hook=unique_object)
            except (ValueError, UnicodeError, RecursionError):
                errors.append(f"{path}: invalid or duplicate-key JSON")
        if not path.endswith(".py"):
            continue
        python_count += 1
        try:
            compile(row.after, path, "exec", dont_inherit=True)
            tree = ast.parse(row.after, filename=path)
        except (ValueError, SyntaxError, RecursionError) as error:
            errors.append(f"{path}: Python compilation failed ({type(error).__name__})")
            continue
        if after_paths is not None:
            previous = set()
            if row.before is not None:
                try:
                    previous = local_imports(ast.parse(row.before), path) - before_modules
                except (SyntaxError, ValueError, RecursionError):
                    pass
            for name in sorted(local_imports(tree, path) - after_modules - previous):
                errors.append(f"{path}: new unresolved local import: {name}")
            stem = PurePosixPath(path).stem
            for test in after_paths:
                if not test.startswith("tests/"):
                    continue
                test_stem = PurePosixPath(test).stem
                if test == path or (test_stem.startswith("test_") and
                    (test_stem[5:] == stem or stem.startswith(test_stem[5:] + "_")
                     or test_stem[5:].startswith(stem + "_"))):
                    hints.add(test)
        if any(isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
               and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"
               and any(isinstance(value, ast.Constant) and value.value == "__main__"
                       for value in node.test.comparators) for node in tree.body):
            hints.add(path + " (manual entry point; review before running)")
    lines = ["QUALITY · " + ("FAIL" if errors else "WARN" if warnings else "PASS"),
             f"Static checks: {python_count} Python, {json_count} JSON result files.",
             "Functional tests: NOT RUN. No proposed code was executed."]
    if not python_count and not json_count:
        lines.append("No Python or JSON result files; structural checks not applicable.")
    lines.extend(errors)
    lines.extend(warnings)
    lines.append("Suggested tests (name matching; review before running):")
    lines.extend(sorted(hints) or ["No matching test found. Choose a manual check for the change."])
    return errors, lines
