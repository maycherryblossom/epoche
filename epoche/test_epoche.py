import importlib.util, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("epoche_cli", Path(__file__).parent / "epoche.py")
epoche = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(epoche)

META = {"title": "T", "authors": ["A"], "published": "2026-01-01", "comments": "", "license": "CC BY 4.0"}


class NotePropsTest(unittest.TestCase):
    def test_relation_fields_start_empty(self):
        p = epoche.note_props("2601.00001", META, None, None, topic="", themes="", status="inbox", today="2026-01-02")
        for k in ("builds_on", "compares_with", "related", "datasets"):
            self.assertEqual(p[k], [])

    def test_relation_fields_render_as_empty_lists(self):
        p = epoche.note_props("2601.00001", META, None, None, topic="", themes="", status="inbox", today="2026-01-02")
        out = epoche.render("---\n{{frontmatter}}\n---", p, {})
        self.assertIn("datasets: []", out)
        self.assertIn("builds_on: []", out)


if __name__ == "__main__":
    unittest.main()
