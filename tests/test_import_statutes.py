import tempfile
import unittest
from pathlib import Path
from scripts.import_statutes import build

class ImportTest(unittest.TestCase):
    def test_dedup_and_filter(self):
        row = dict(id="test",title="Test Act",year=2023,kind="act",jurisdiction="Central",origin="fixture",text="Section 1. Test.")
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/"Statutes"
            r=build([row,row,{**row,"id":"test-copy2"},{**row,"kind":"judgment"},{**row,"kind":"general"}],out)
            self.assertEqual(r["counts"]["documents_written"],1)
            self.assertEqual(r["counts"]["exact_duplicates"],1)
            self.assertEqual(r["counts"]["training_copies_skipped"],1)
            self.assertIn(row["text"],next((out/"central").glob("test-*.md")).read_text())
            self.assertTrue((out/"Index.md").exists())
            with self.assertRaises(ValueError):
                build([row],out)
