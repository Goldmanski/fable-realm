"""Browser tools for an explicitly selected non-native Git workspace."""
import secrets
import subprocess
from types import SimpleNamespace

from tools.eidos import portable
from tools.eidos.builder import decode_document, encode_document
from tools.eidos.package import MAX_FILES, exact_fields, valid_text
from tools.eidos.planner import digest, read_current
from tools.eidos.repository import portable_path, portable_scope, qualify
from tools.eidos.tool_server import MAX_SNAPSHOTS, Tools


class WorkspaceTools(Tools):
    def index(self):
        try:
            job = subprocess.run(
                ["git", "-C", str(self.root), "ls-files", "-z"],
                capture_output=True, timeout=10,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.SubprocessError as error:
            raise ValueError("Git index unavailable.") from error
        if job.returncode:
            raise ValueError("Git index unavailable.")
        return set(job.stdout.decode("utf-8").split("\0")) - {""}

    def source(self, path, index):
        if path not in index:
            raise ValueError("Source is not tracked by Git.")
        portable_path(path)
        with portable_scope(self.root, [path]):
            raw = read_current(qualify(self.root, path))
        if raw is None or len(raw) > portable.MAX_CONTEXT:
            raise ValueError("Source unavailable or too large.")
        return raw

    def profiles(self, request):
        exact_fields(request, set())
        return {"profiles": [], "workspace": self.root.name, "portable": True}

    def suggest(self, request):
        from .eidos_portable_context import propose

        exact_fields(request, {"task"})
        task = valid_text(request["task"])
        if not task.strip() or len(task) > 4000:
            raise ValueError("Enter a task of 1-4000 characters.")
        index = self.index()
        files = []
        total = 0
        for row in propose(self.root, task):
            try:
                raw = self.source(row["path"], index)
            except (ValueError, OSError):
                continue
            if len(files) >= MAX_FILES or total + len(raw) > portable.MAX_CONTEXT:
                continue
            files.append({**row, "size_bytes": len(raw)})
            total += len(raw)
        proposal_id = secrets.token_urlsafe(24)
        paths = tuple(row["path"] for row in files)
        self.proposals[proposal_id] = (paths, set(paths))
        if len(self.proposals) > MAX_SNAPSHOTS:
            self.proposals.popitem(last=False)
        return {"proposal_id": proposal_id, "files": files,
                "variants": {"recommended": files, "minimal": files, "extended": files},
                "search_enabled": True, "limits": {"files": MAX_FILES, "bytes": portable.MAX_CONTEXT}}

    def search(self, request):
        exact_fields(request, {"proposal_id", "query"})
        proposal = self.proposals.get(valid_text(request["proposal_id"]))
        if proposal is None:
            raise LookupError("Source proposal expired.")
        query = valid_text(request["query"]).strip().casefold()
        if not query or len(query) > 240:
            raise ValueError("Enter a file name or path.")
        index = self.index()
        files = []
        for path in sorted(index):
            if query not in path.casefold():
                continue
            try:
                raw = self.source(path, index)
            except (ValueError, OSError):
                continue
            files.append({"path": path, "size_bytes": len(raw), "reason": "Path match"})
            if len(files) >= MAX_FILES:
                break
        proposal[1].update(row["path"] for row in files)
        return {"files": files}

    def context(self, request):
        if isinstance(request, dict) and set(request) == {"paths"}:
            paths = request["paths"]
            if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_FILES:
                raise ValueError("Select 1-32 sources.")
            return self.archive_context(paths, portable.MAX_CONTEXT)
        return super().context(request)

    def verify_sources(self, sources):
        if not isinstance(sources, dict) or not 1 <= len(sources) <= MAX_FILES:
            raise ValueError("Invalid source count.")
        index = self.index()
        total = 0
        for path, expected in sources.items():
            raw = self.source(path, index)
            if digest(raw) != expected:
                raise ValueError(f"{path}: Source differs from the trusted snapshot.")
            total += len(raw)
        if total > portable.MAX_CONTEXT:
            raise ValueError("Context exceeds 750 KB.")
        return total

    def verify_saved_snapshot(self, snapshot):
        self.verify_sources(decode_document(snapshot)["sources"])

    def archive_context(self, paths, byte_limit, previous_sources=None):
        previous = previous_sources or {}
        paths = [valid_text(path) for path in paths]
        combined = list(previous) + paths
        if not 1 <= len(combined) <= MAX_FILES or len(set(p.casefold() for p in combined)) != len(combined):
            raise ValueError("Select 1-32 unique sources.")
        total = self.verify_sources(previous) if previous else 0
        index = self.index()
        for path in paths:
            self.source(path, index)
        with portable_scope(self.root, paths):
            return super().archive_context(paths, min(byte_limit, portable.MAX_CONTEXT - total), previous)

    def indexed_supplement(self, requested, sources):
        total = self.verify_sources(sources)
        index = self.index()
        files, skipped = [], []
        for path in dict.fromkeys(requested):
            try:
                if path in sources:
                    raise ValueError("Source already attached.")
                raw = self.source(path, index)
                if len(sources) + len(files) >= MAX_FILES or total + len(raw) > portable.MAX_CONTEXT:
                    raise ValueError("Context limit reached.")
            except (ValueError, OSError) as error:
                skipped.append({"path": path, "reason": str(error)})
            else:
                files.append({"path": path, "size_bytes": len(raw)})
                total += len(raw)
        return files, skipped

    def build(self, request):
        exact_fields(request, {"context_id", "draft", "provider"})
        snapshot = self.context_snapshot(valid_text(request["context_id"]))
        self.verify_saved_snapshot(snapshot)
        return portable.build(self.root, request["provider"], encode_document(request["draft"]), snapshot)

    def preview(self, request):
        raw = self.build(request)
        package = portable.unpack(self.root, raw)
        paths = [entry["path"] for entry in package["files"]]
        # Reuse the native diff renderer without generating a second package.
        proxy = SimpleNamespace(root=self.root, build=lambda _: encode_document(package))
        with portable_scope(self.root, paths):
            result = Tools.preview(proxy, request)
        result["sha256"] = digest(raw)
        return result
