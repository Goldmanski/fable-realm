"""Local read and build tools for a browser extension."""
import argparse
from collections import OrderedDict
from difflib import unified_diff
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
import base64
import json
import re
import secrets
import sqlite3
from zipfile import ZIP_DEFLATED, ZipFile

from .builder import build_package, decode_document, encode_document
from .package import MAX_FILES, MAX_PACKAGE_BYTES, exact_fields, parse_package, read_package_bytes, valid_text
from .planner import digest, plan, read_current
from .preview import diff_lines
from .repository import qualify, workspace_root
from .tool_session import ToolSessionStore, session_directory

MAX_CONTEXT_BYTES = 4 * 1024 * 1024
MAX_SNAPSHOTS = 16
MAX_PROFILES = 32
MAX_PREVIEW_LINES = 12_000
MAX_PREVIEW_BYTES = 2 * 1024 * 1024
PROFILE_NAME = re.compile(r"[a-z][a-z0-9-]{0,47}")
EXTENSION_ORIGIN = re.compile(r"chrome-extension://[a-p]{32}")


class Tools:
    def __init__(self, root, sources, creates, profile_path=None, project_context=False, session_store=None):
        self.session_store = session_store
        self.project_context = project_context
        self.proposals = OrderedDict()
        self.supplements = OrderedDict()
        self.root = root
        self.sources = set(sources)
        self.creates = set(creates)
        self.snapshots = OrderedDict()
        self.profile_path = profile_path
        for relative in self.sources | self.creates:
            qualify(root, relative)

    def load_profiles(self):
        if self.profile_path is None:
            return {}
        raw, _ = read_package_bytes(self.profile_path)
        config = decode_document(raw)
        exact_fields(config, {"profiles"})
        profiles = config["profiles"]
        if not isinstance(profiles, dict) or len(profiles) > MAX_PROFILES:
            raise ValueError("Invalid profile configuration.")
        for key, entry in profiles.items():
            if not PROFILE_NAME.fullmatch(key):
                raise ValueError("Invalid profile name.")
            exact_fields(entry, {"label", "paths"})
            label = valid_text(entry["label"])
            if not label.strip() or len(label) > 80:
                raise ValueError("Invalid profile label.")
            paths = entry["paths"]
            if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_FILES:
                raise ValueError(f"{key}: Invalid source count.")
            checked = [valid_text(relative) for relative in paths]
            if len({relative.casefold() for relative in checked}) != len(checked):
                raise ValueError(f"{key}: Duplicate source.")
            for relative in checked:
                qualify(self.root, relative)
        return profiles

    def profiles(self, request):
        exact_fields(request, set())
        return {"profiles": [
            {"id": key, **entry} for key, entry in self.load_profiles().items()
        ]}

    def suggest(self, request):
        if not self.project_context:
            raise ValueError("Uruchom serwer z opcją --project-context.")
        from .context_resolver import EXTENDED_BYTES, propose_variants

        exact_fields(request, {"task"})
        variants = propose_variants(self.root, request["task"])
        files = variants["recommended"]
        proposal_id = secrets.token_urlsafe(24)
        candidates = {item["path"] for group in variants.values() for item in group}
        self.proposals[proposal_id] = (tuple(item["path"] for item in files), candidates)
        if len(self.proposals) > MAX_SNAPSHOTS:
            self.proposals.popitem(last=False)
        return {
            "proposal_id": proposal_id, "files": files, "variants": variants,
            "search_enabled": True, "limits": {"files": MAX_FILES, "bytes": EXTENDED_BYTES},
        }

    def search(self, request):
        from .context_resolver import search_sources

        exact_fields(request, {"proposal_id", "query"})
        proposal = self.proposals.get(valid_text(request["proposal_id"]))
        if proposal is None:
            raise LookupError("Propozycja wygasła. Wygeneruj listę ponownie.")
        files = search_sources(self.root, valid_text(request["query"]))
        proposal[1].update(item["path"] for item in files)
        return {"files": files}

    def context(self, request):
        proposal_id = None
        byte_limit = MAX_CONTEXT_BYTES
        if isinstance(request, dict) and "proposal_id" in request:
            from .context_resolver import EXTENDED_BYTES

            exact_fields(request, {"proposal_id", "paths"} if "paths" in request else {"proposal_id"})
            proposal_id = valid_text(request["proposal_id"])
            proposal = self.proposals.get(proposal_id)
            if proposal is None:
                raise LookupError("Propozycja wygasła. Wygeneruj listę ponownie.")
            default_paths, candidates = proposal
            paths = request.get("paths", default_paths)
            if (
                not isinstance(paths, (tuple, list)) or not 1 <= len(paths) <= MAX_FILES
                or any(not isinstance(path, str) or path not in candidates for path in paths)
                or len(set(paths)) != len(paths)
            ):
                raise ValueError("Wybierz unikalne pliki z bieżącej propozycji.")
            byte_limit = EXTENDED_BYTES
        elif isinstance(request, dict) and "profile" in request:
            exact_fields(request, {"profile"})
            profile = self.load_profiles().get(valid_text(request["profile"]))
            if profile is None:
                raise ValueError("Unknown context profile. Refresh the profile list.")
            paths = profile["paths"]
        else:
            exact_fields(request, {"paths"})
            paths = request["paths"]
            if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_FILES:
                raise ValueError(f"Select between 1 and {MAX_FILES} sources.")
            for relative in paths:
                if valid_text(relative) not in self.sources:
                    raise ValueError("Source is outside the configured allowlist.")
        result = self.archive_context(paths, byte_limit)
        if proposal_id is not None:
            del self.proposals[proposal_id]
        return result

    def indexed_supplement(self, requested, sources):
        from .context_resolver import EXTENDED_BYTES, possible_source
        from .project_index import allowed_path, candidate_paths

        index = set(candidate_paths(self.root))
        files, skipped = [], []
        total = 0
        for relative in dict.fromkeys(requested):
            if relative in sources:
                reason = "Plik jest już w kontekście."
            elif relative not in index or not allowed_path(relative) or not possible_source(relative):
                reason = "Ścieżka jest poza dostępnym indeksem."
            else:
                try:
                    path = qualify(self.root, relative)
                    size = path.stat().st_size
                except (OSError, ValueError):
                    reason = "Plik jest niedostępny."
                else:
                    if total + size > EXTENDED_BYTES or len(sources) + len(files) >= MAX_FILES:
                        reason = "Plik przekracza limit kontekstu."
                    else:
                        files.append({"path": relative, "size_bytes": size})
                        total += size
                        continue
            skipped.append({"path": relative, "reason": reason})
        return files, skipped

    def remember_snapshot(self, context_id, snapshot):
        self.snapshots[context_id] = snapshot
        self.snapshots.move_to_end(context_id)
        if len(self.snapshots) > MAX_SNAPSHOTS:
            self.snapshots.popitem(last=False)

    def verify_saved_snapshot(self, snapshot):
        from .context_resolver import EXTENDED_BYTES, possible_source
        from .project_index import allowed_path, candidate_paths

        sources = decode_document(snapshot)["sources"]
        if not isinstance(sources, dict) or not 1 <= len(sources) <= MAX_FILES:
            raise ValueError("Invalid snapshot path count.")
        explicit = self.sources | {
            path for profile in self.load_profiles().values() for path in profile["paths"]
        }
        total = 0
        indexed = None
        for relative, expected in sources.items():
            if relative not in explicit:
                if indexed is None:
                    indexed = set(candidate_paths(self.root)) if self.project_context else set()
                if relative not in indexed or not allowed_path(relative) or not possible_source(relative):
                    raise ValueError(f"{relative!r}: Source is outside the configured allowlist.")
            path = qualify(self.root, relative)
            current = read_current(path)
            if current is None or digest(current) != expected:
                raise ValueError(f"{relative!r}: Source differs from the trusted snapshot.")
            total += len(current)
            if total > max(MAX_CONTEXT_BYTES, EXTENDED_BYTES):
                raise ValueError("Context exceeds the source byte limit.")

    def context_snapshot(self, context_id):
        snapshot = self.snapshots.get(context_id)
        if self.session_store is not None:
            saved = self.session_store.load_snapshot(context_id)
            if saved is not None and snapshot is None:
                self.verify_saved_snapshot(saved)
                self.remember_snapshot(context_id, saved)
            snapshot = saved
        if snapshot is None:
            raise LookupError("Kontekst wygasł. Przygotuj ZIP ponownie.")
        return snapshot

    def handoff_context(self, request):
        from .analytics.activity import authorize_handoff
        from .project_index import allowed_path

        exact_fields(request, {"task_id", "context_id", "source", "target", "accept"})
        if not isinstance(request["accept"], bool):
            raise ValueError("Invalid handoff confirmation.")
        task, context_id, source, target = (valid_text(request[key]) for key in
                                              ("task_id", "context_id", "source", "target"))
        raw_snapshot = self.context_snapshot(context_id)
        self.verify_saved_snapshot(raw_snapshot)
        snapshot = decode_document(raw_snapshot)
        selected = {}
        total = 0
        # The destination may be Claude: preserve its existing JSON conversion limit.
        for relative, expected in snapshot["sources"].items():
            if not allowed_path(relative):
                raise ValueError("Source is outside the permitted project scope for handoff.")
            raw = read_current(qualify(self.root, relative))
            if raw is None or digest(raw) != expected:
                raise ValueError(f"{relative!r}: Source differs from the trusted snapshot.")
            total += len(raw)
            if total > 750_000:
                raise ValueError("Handoff exceeds the 750000 byte source limit.")
            raw.decode("utf-8")
            selected[relative] = raw
        archive = BytesIO()
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for relative, raw in selected.items():
                output.writestr(relative, raw)
        encoded = base64.b64encode(archive.getvalue()).decode("ascii")
        if len(encoded) > 1_500_000:
            raise ValueError("Handoff archive exceeds the transfer limit.")
        authorize_handoff(self.root, task, context_id, source, target, request["accept"])
        return {"context_id": context_id, "snapshot": snapshot, "archive_sources": list(selected),
                "archive_source_bytes": total, "zip_base64": encoded}

    def supplement(self, request):
        if not self.project_context:
            raise ValueError("Uruchom serwer z opcją --project-context.")
        exact_fields(request, {"context_id", "paths"})
        context_id = valid_text(request["context_id"])
        paths = request["paths"]
        if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_FILES:
            raise ValueError("Oczekiwano listy od 1 do 32 ścieżek.")
        if any(not valid_text(path).strip() or len(path) > 1024 for path in paths):
            raise ValueError("Nieprawidłowa ścieżka w żądaniu kontekstu.")
        sources = decode_document(self.context_snapshot(context_id))["sources"]
        files, skipped = self.indexed_supplement(paths, sources)
        supplement_id = None
        if files:
            supplement_id = secrets.token_urlsafe(24)
            self.supplements[supplement_id] = (context_id, tuple(item["path"] for item in files))
            if len(self.supplements) > MAX_SNAPSHOTS:
                self.supplements.popitem(last=False)
        return {"supplement_id": supplement_id, "files": files, "skipped": skipped}

    def supplement_context(self, request):
        from .context_resolver import EXTENDED_BYTES

        exact_fields(request, {"context_id", "supplement_id"})
        context_id = valid_text(request["context_id"])
        supplement_id = valid_text(request["supplement_id"])
        proposal = self.supplements.get(supplement_id)
        if proposal is None or proposal[0] != context_id:
            raise LookupError("Lista dodatkowych plików wygasła. Odczytaj prośbę ponownie.")
        sources = decode_document(self.context_snapshot(context_id))["sources"]
        paths = proposal[1]
        _, skipped = self.indexed_supplement(paths, sources)
        if skipped:
            raise ValueError("Lista dostępnych plików zmieniła się. Odczytaj prośbę ponownie.")
        result = self.archive_context(paths, EXTENDED_BYTES, sources)
        del self.supplements[supplement_id]
        return result

    def archive_context(self, paths, byte_limit, previous_sources=None):
        selected = {}
        total = 0
        for relative in paths:
            if relative in selected:
                raise ValueError("Duplicate source.")
            raw = read_current(qualify(self.root, relative))
            if raw is None:
                raise ValueError(f"{relative!r}: Source is missing.")
            total += len(raw)
            if total > byte_limit:
                raise ValueError("Context exceeds the source byte limit.")
            selected[relative] = raw

        added = {relative: digest(raw) for relative, raw in selected.items()}
        snapshot = {"format": 1, "sources": {**(previous_sources or {}), **added}}
        archive = BytesIO()
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for relative, raw in selected.items():
                output.writestr(relative, raw)
        context_id = secrets.token_urlsafe(24)
        raw_snapshot = encode_document(snapshot)
        if self.session_store is not None:
            self.session_store.save_snapshot(context_id, raw_snapshot)
        self.remember_snapshot(context_id, raw_snapshot)
        return {
            "context_id": context_id,
            "snapshot": snapshot,
            "archive_sources": list(added),
            "archive_source_bytes": total,
            "zip_base64": base64.b64encode(archive.getvalue()).decode("ascii"),
        }

    def build(self, request):
        exact_fields(request, {"context_id", "draft"})
        snapshot = self.context_snapshot(valid_text(request["context_id"]))
        draft = request["draft"]
        if not isinstance(draft, dict) or not isinstance(draft.get("files"), list):
            raise ValueError("Expected a draft with a files list.")
        for target in draft["files"]:
            if isinstance(target, dict) and "create" in target:
                if valid_text(target.get("path")) not in self.creates:
                    raise ValueError("Create target is outside the configured allowlist.")
        return build_package(self.root, encode_document(draft), snapshot)


    def preview(self, request):
        package = self.build(request)
        status, rows = plan(self.root, parse_package(package)["files"])
        if status != "READY":
            details = "; ".join(f"{row.path}: {row.details}" for row in rows if row.status != "READY")
            raise ValueError(f"{status}. {details}")

        files = []
        line_count = 0
        byte_count = 0
        limit_message = "Podgląd jest za duży dla panelu Chrome. Pobierz pakiet i użyj polecenia python eidos.py preview."
        for row in rows:
            changes = []
            added = removed = 0
            before, after = row.before, row.after
            path_before = "/dev/null" if before is None else f"a/{row.path}"
            for index, line in enumerate(unified_diff(
                diff_lines(before), diff_lines(after), fromfile=path_before, tofile=f"b/{row.path}", n=3
            )):
                if index < 2:
                    continue
                kind = {"+": "add", "-": "remove", "@": "hunk"}.get(line[0], "context")
                added += kind == "add"
                removed += kind == "remove"
                line_count += 1
                body = line.removesuffix("\n")
                # Use the same printable representation as the CLI preview.
                text = "".join(char if char == "\t" or char.isprintable() else ascii(char)[1:-1] for char in body)
                byte_count += len(text.encode("utf-8"))
                if line_count > MAX_PREVIEW_LINES or byte_count > MAX_PREVIEW_BYTES:
                    raise ValueError(limit_message)
                changes.append({"kind": kind, "text": text})
                if not line.endswith("\n"):
                    changes.append({"kind": "note", "text": r"\ No newline at end of file"})
            files.append({
                "path": row.path, "operation": "create" if before is None else "modify",
                "details": row.details, "added": added, "removed": removed, "lines": changes,
            })
        return {"sha256": digest(package), "files": files}


class RequestHandler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(10)
        super().setup()

    def log_message(self, _format, *_args):
        # Keep draft content and local paths out of HTTP logs.
        pass

    def send_json(self, status, payload, download=False):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="update_eidos.eidos.json"')
        self.end_headers()
        self.wfile.write(payload)

    def error_json(self, status, message):
        self.send_json(status, json.dumps({"error": message}).encode("utf-8"))

    def do_POST(self):
        self.close_connection = True
        port = self.server.server_port
        if self.headers.get_all("Host") != [f"127.0.0.1:{port}"]:
            self.error_json(403, "Invalid Host.")
            return
        origins = self.headers.get_all("Origin", [])
        if origins and (len(origins) != 1 or not EXTENSION_ORIGIN.fullmatch(origins[0])):
            self.error_json(403, "Invalid Origin.")
            return
        keys = self.headers.get_all("Authorization", [])
        expected = f"Bearer {self.server.token}".encode("ascii")
        if len(keys) != 1 or not secrets.compare_digest(keys[0].encode("latin-1"), expected):
            self.error_json(401, "Invalid authorization.")
            return
        if self.headers.get_all("Transfer-Encoding") or self.headers.get_content_type() != "application/json":
            self.error_json(415, "Expected a JSON body with Content-Length.")
            return
        lengths = self.headers.get_all("Content-Length", [])
        length = lengths[0] if len(lengths) == 1 else ""
        if not re.fullmatch(r"[0-9]{1,8}", length):
            self.error_json(400, "Invalid Content-Length.")
            return
        if int(length) > MAX_PACKAGE_BYTES:
            self.error_json(413, "Request exceeds the byte limit.")
            return
        if self.path in ("/v1/analytics-event", "/v1/analytics-task") and int(length) > 4096:
            self.error_json(413, "Analytics request exceeds the byte limit.")
            return
        try:
            raw = self.rfile.read(int(length))
            if len(raw) != int(length):
                raise ValueError("Incomplete request.")
            if self.path not in (
                "/v1/context", "/v1/build", "/v1/preview", "/v1/profiles", "/v1/suggest", "/v1/search",
                "/v1/supplement", "/v1/supplement-context", "/v1/handoff-context", "/v1/analytics-event", "/v1/analytics-task",
            ):
                self.error_json(404, "Unknown endpoint.")
                return
            request = decode_document(raw)
            download = self.path == "/v1/build"
            if download:
                payload = self.server.tools.build(request)
            elif self.path == "/v1/analytics-event":
                from .analytics.activity import record_activity

                payload = json.dumps(record_activity(self.server.tools.root, request)).encode("utf-8")
            elif self.path == "/v1/analytics-task":
                from .analytics.task_statistics import task_statistics

                payload = json.dumps(task_statistics(self.server.tools.root, request)).encode("utf-8")
            else:
                handlers = {
                    "/v1/profiles": self.server.tools.profiles,
                    "/v1/context": self.server.tools.context,
                    "/v1/preview": self.server.tools.preview,
                    "/v1/suggest": self.server.tools.suggest,
                    "/v1/search": self.server.tools.search,
                    "/v1/supplement": self.server.tools.supplement,
                    "/v1/supplement-context": self.server.tools.supplement_context,
                    "/v1/handoff-context": self.server.tools.handoff_context,
                }
                handler = handlers[self.path]
                payload = json.dumps(handler(request)).encode("utf-8")
        except LookupError as error:
            self.error_json(410, str(error))
            return
        except (ValueError, RecursionError) as error:
            self.error_json(422, str(error))
            return
        except sqlite3.IntegrityError:
            self.error_json(409, "Analytics event refers to an unknown task or reply.")
            return
        except sqlite3.Error:
            self.error_json(503, "Analytics database is unavailable.")
            return
        except OSError:
            self.error_json(422, "Could not read the selected sources or request.")
            return
        self.send_json(200, payload, download=download)


def create_server(root: Path, port: int, sources: list[str], creates: list[str],
                  profile_path=None, project_context=False, resume_session=False):
    store = ToolSessionStore(session_directory(), root, MAX_SNAPSHOTS) if resume_session else None
    tools = Tools(root, sources, creates, profile_path, project_context, store)
    token = store.token() if store is not None else secrets.token_urlsafe(32)
    server = HTTPServer(("127.0.0.1", port), RequestHandler)
    server.token = token
    server.tools = tools
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--source", action="append", default=[], help="allow one manual source path, repeatable")
    parser.add_argument("--profiles", type=Path, help="local JSON file containing context profiles")
    parser.add_argument("--create", action="append", default=[], help="allow one create target, repeatable")
    parser.add_argument("--project-context", action="store_true", help="enable task-based proposals from project sources")
    parser.add_argument("--resume-session", action="store_true",
                        help="keep pairing and recent source snapshots in the local user profile")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Choose a port between 0 and 65535.")
    if not args.source and args.profiles is None and not args.project_context:
        parser.error("Choose --project-context, --profiles or at least one --source.")
    try:
        profile_path = args.profiles.absolute() if args.profiles is not None else None
        server = create_server(workspace_root(), args.port, args.source, args.create, profile_path,
                               args.project_context, args.resume_session)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    with server:
        print(f"EIDOS tools: http://127.0.0.1:{server.server_port}", flush=True)
        if args.resume_session:
            print("Session recovery: enabled", flush=True)
        print(f"Session token: {server.token}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
