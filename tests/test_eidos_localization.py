from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from string import Formatter
import os

from src.fable_realm.ui import eidos_text as text
from src.fable_realm.ui.eidos_locale_pl import MESSAGES
from src.fable_realm.ui.eidos_guide_content import guide_topics, matching_topics
from src.fable_realm.ui.eidos_desktop_window import PERIODS, date_range
from datetime import date

class LocalizationTest(TestCase):
    def tearDown(self):
        text.set_language("en")

    def test_explicit_setting_and_persistence(self):
        with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": temp}):
            self.assertEqual(text.load_language(), "en")
            self.assertFalse(text.preference_path().exists())
            text.save_language("pl")
            self.assertEqual(text.language(), "en")
            self.assertEqual(text.load_language(), "pl")
            self.assertEqual(text.tr("Analytics"), "Analityka")
            text.save_language("en")
            self.assertEqual(text.load_language(), "en")

    def test_invalid_preference_is_not_overwritten(self):
        with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": temp}):
            path = text.preference_path()
            path.parent.mkdir()
            path.write_bytes(b"invalid")
            self.assertEqual(text.load_language(), "en")
            with self.assertRaises(ValueError):
                text.save_language("pl")
            self.assertEqual(path.read_bytes(), b"invalid")

    def test_catalog_keeps_placeholders(self):
        format_fields = lambda s: sorted((name, spec, conv) for _,name,spec,conv in Formatter().parse(s) if name is not None)
        for key, value in MESSAGES.items():
            self.assertEqual(format_fields(key), format_fields(value), key)

    def test_guide_and_filters(self):
        text.set_language("en")
        english = guide_topics()
        text.set_language("pl")
        polish = guide_topics()
        self.assertEqual([x[0] for x in english],[x[0] for x in polish])
        self.assertEqual(polish[0][1], "Pierwsze kroki")
        self.assertIn("analytics", [x[0] for x in matching_topics(polish,"oszczędności")])
        self.assertEqual([s for _,_,_,blocks in english for tag,s in blocks if tag=="code" and s.startswith("python")],
                         [s for _,_,_,blocks in polish for tag,s in blocks if tag=="code" and s.startswith("python")])
        keys = {text.tr(k):k for k in PERIODS}
        self.assertEqual(date_range(keys["7 dni"], "", "", date(2026,12,24)),(date(2026,12,18),date(2026,12,24)))
        self.assertEqual(text.tr("READY"),"READY")
        self.assertEqual(text.tr("file.py"),"file.py")
