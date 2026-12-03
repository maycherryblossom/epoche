import importlib.util, json, tempfile, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("collect_guard", Path(__file__).parent / "collect_guard.py")
cg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cg)


def z(*entries):
    return b"".join(e.encode() + b"\0" for e in entries)


class CheckTest(unittest.TestCase):
    def test_allowed_change_is_returned(self):
        changed, bad = cg.check(z(" M site/feed.json"), ["site/feed.json", "site/social.json"])
        self.assertEqual((changed, bad), (["site/feed.json"], []))

    def test_other_file_is_bad(self):
        _, bad = cg.check(z(" M site/feed.json", "?? scripts/x.py"), ["site/feed.json"])
        self.assertEqual(bad, ["scripts/x.py"])

    def test_ignored_file_is_bad(self):
        _, bad = cg.check(z("!! __pycache__/evil.pyc"), ["site/feed.json"])
        self.assertEqual(bad, ["__pycache__/evil.pyc"])

    def test_glob_like_name_is_not_treated_as_pattern(self):
        _, bad = cg.check(z("?? site/*.json"), ["site/feed.json"])
        self.assertEqual(bad, ["site/*.json"])

    def test_name_with_space_is_one_path(self):
        _, bad = cg.check(z("?? site/feed.json x"), ["site/feed.json"])
        self.assertEqual(bad, ["site/feed.json x"])

    def test_rename_counts_both_paths(self):
        _, bad = cg.check(z("R  site/feed.json", "scripts/old.py"), ["site/feed.json"])
        self.assertEqual(bad, ["scripts/old.py"])


class ValidateTest(unittest.TestCase):
    def test_duplicate_url_is_error(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td, "f.json")
            p.write_text(json.dumps([{"url": "a"}, {"url": "a"}]))
            self.assertIn("중복", cg.validate([p]))

    def test_broken_json_is_error(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td, "f.json")
            p.write_text("[{")
            self.assertTrue(cg.validate([p]))

    def test_good_file_passes(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td, "f.json")
            p.write_text(json.dumps([{"url": "a"}, {"url": "b"}]))
            self.assertIsNone(cg.validate([p]))


class VenueTest(unittest.TestCase):
    def test_new_items_get_checked_venue_old_items_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td, "papers.json")
            items = [{"url": "new1", "t": "A", "v": "CVPR 2026"}, {"url": "new2", "t": "B", "v": "arXiv"},
                     {"url": "old", "t": "C", "v": "ICLR 2025"}]
            p.write_text("[\n" + ",\n".join(json.dumps(x) for x in items) + "\n]\n")
            verify = lambda t: {"venue": "NeurIPS 2026", "source": "openreview"} if t == "B" else None
            n = cg.fix_venues(p, before_urls={"old"}, verify=verify)
            d = json.loads(p.read_text())
            self.assertEqual([x["v"] for x in d], ["arXiv", "NeurIPS 2026", "ICLR 2025"])
            self.assertEqual(n, 2)
            self.assertEqual(p.read_text().count("\n"), 5)  # 한 줄에 객체 하나 유지


if __name__ == "__main__":
    unittest.main()
