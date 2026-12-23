"""Regression checks for EIDOS context selection. No network or real project writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools.eidos import context_resolver as resolver, project_index


class ContextSelectionTest(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.paths = [
            "AGENTS.md", "AGENTS_INSTANT.md", "src/fable_realm/ui/account_usage_view.py",
            "src/fable_realm/application/ai_usage_service.py",
            "src/fable_realm/domain/ai_usage_record.py",
            "src/fable_realm/infrastructure/ai_usage_repository.py",
            "src/fable_realm/ui/assets/interface/usage.html",
            "src/fable_realm/ui/assets/interface/usage.css",
            "src/fable_realm/ui/assets/interface/usage.js",
        ]
        for relative in self.paths:
            file = self.root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("test", encoding="utf-8")
        self.index = {"files": [
            dict(path=p, size_bytes=4, kind=project_index.file_kind(p)) for p in self.paths
        ]}
        def edge(a, b, kind):
            return {"source": self.paths[a], "target": self.paths[b], "kind": kind}
        self.graph = {"edges": [edge(2, 6, "python_asset"), edge(6, 7, "frontend_reference"),
                                edge(7, 8, "frontend_reference"), edge(8, 7, "frontend_reference")]}

    def selection(self, task, **options):
        return [row["path"] for row in resolver.select_files(
            self.root, self.index, self.graph, task, **options)]

    def test_explicit_anchor_follows_assets_without_cycle(self):
        wanted = {self.paths[i] for i in (0, 1, 2, 6, 7, 8)}
        paths = self.selection("account_usage_view.py")
        self.assertEqual(set(paths), wanted)
        self.assertEqual(len(paths), len(wanted))
        self.assertEqual(len(self.selection("account_usage_view.py", max_files=3)), 3)
        self.assertEqual(len(self.selection("account_usage_view.py", max_bytes=12)), 3)

    def test_ui_task_prefers_view_and_database_task_keeps_database(self):
        paths = self.selection("Dodaj kolumne Total tokens do tabeli AI USAGE")
        self.assertIn(self.paths[2], paths)
        self.assertNotIn(self.paths[3], paths)
        self.assertIn(self.paths[5], self.selection("AI usage repository SQL"))

    def test_graph_uses_same_index(self):
        with patch.object(resolver, "build_index", return_value=self.index) as index:
            with patch.object(resolver, "build_dependency_graph", return_value=self.graph) as graph:
                resolver.propose_variants(self.root, "account_usage_view.py")
                index.assert_called_once_with(self.root)
                graph.assert_called_once_with(self.root, index=self.index)
