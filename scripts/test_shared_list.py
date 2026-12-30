import importlib.util, json, tempfile, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("shared_list", Path(__file__).parent / "shared_list.py")
sl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sl)

PAPER = {"th": "F", "id": "e1", "d": "2026-12-01", "v": "arXiv", "t": "Title", "au": "A 외", "hook": "훅",
         "s": "요약", "url": "https://arxiv.org/abs/2612.00001", "ag": False, "tg": ["P1"],
         "img": True, "f": "e1", "w": 640, "h": 400, "o": 1}
NEWS = {"d": "2026-12-02", "th": "C", "ag": True, "who": "회사", "title": "제목", "pts": ["줄"],
        "src": "TechCrunch", "url": "https://example.com/a", "tg": ["P3"]}
SOCIAL = dict(NEWS, pf="Hacker News", url="https://news.ycombinator.com/item?id=1")


class StripTest(unittest.TestCase):
    def test_paper_keeps_only_metadata(self):
        out = sl.strip("papers", PAPER)
        self.assertEqual(set(out), {"d", "th", "t", "au", "v", "url", "ag"})

    def test_news_keeps_title_and_drops_points(self):
        out = sl.strip("feed", NEWS)
        self.assertEqual(out["title"], "제목")
        self.assertNotIn("pts", out)
        self.assertEqual(out["who"], "회사")

    def test_social_keeps_platform(self):
        self.assertEqual(sl.strip("social", SOCIAL)["pf"], "Hacker News")

    def test_unknown_fields_are_dropped(self):
        self.assertNotIn("secret", sl.strip("feed", dict(NEWS, secret="x")))


class TodoTest(unittest.TestCase):
    def test_skips_items_already_in_my_data(self):
        listed = [sl.strip("feed", NEWS), sl.strip("feed", dict(NEWS, url="https://example.com/b"))]
        todo = sl.todo(listed, mine=[NEWS])
        self.assertEqual([x["url"] for x in todo], ["https://example.com/b"])

    def test_startups_sharing_a_page_are_told_apart_by_name(self):
        listed = [{"url": "p", "nm": "가"}, {"url": "p", "nm": "나"}]
        self.assertEqual(sl.todo(listed, [{"url": "p", "nm": "가"}]), [{"url": "p", "nm": "나"}])

    def test_since_filter(self):
        old = dict(sl.strip("feed", NEWS), d="2026-11-01", url="https://example.com/old")
        keep = sl.strip("feed", NEWS)
        todo = sl.todo([old, keep], mine=[], since="2026-11-15")
        self.assertEqual([x["url"] for x in todo], [NEWS["url"]])

    def test_skipped_urls_do_not_come_back(self):
        listed = [{"url": "a", "d": "2026-12-01"}, {"url": "b", "d": "2026-12-01"}]
        self.assertEqual(sl.todo(listed, [], skipped={"a"}), [{"url": "b", "d": "2026-12-01"}])

    def test_skip_file_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td, "skipped.json")
            sl.add_skipped(f, ["a", "b"], "관심사 밖")
            sl.add_skipped(f, ["a"], "다시")
            self.assertEqual(sl.load_skipped(f), {"a", "b"})
            self.assertEqual(len(json.loads(f.read_text())), 2)

    def test_venue_papers_and_startups_are_shared(self):
        startup = {"th": "A", "id": "s0", "nm": "Origami", "tp": "Physical AI", "hook": "훅", "s": "요약", "t": "Origami",
                   "au": "YC W26", "d": "2026-01", "v": "W26 배치", "url": "https://yc.com/o", "img": False, "ag": False, "o": 3}
        with tempfile.TemporaryDirectory() as td:
            site = Path(td, "site")
            (site / "data").mkdir(parents=True)
            (site / "data/papers-tap.json").write_text(json.dumps([PAPER]))
            (site / "data/startups.json").write_text(json.dumps([startup]))
            sl.export(site, Path(td, "list"))
            tap = json.loads(Path(td, "list/papers-tap.json").read_text())
            st = json.loads(Path(td, "list/startups.json").read_text())
            self.assertEqual(set(tap[0]), {"d", "th", "t", "au", "v", "url", "ag"})
            self.assertEqual(st, [{"d": "2026-01", "th": "A", "nm": "Origami", "tp": "Physical AI", "t": "Origami",
                                   "au": "YC W26", "v": "W26 배치", "url": "https://yc.com/o", "ag": False}])
            self.assertFalse(Path(td, "list/papers-chi.json").exists())  # 내 사이트에 없는 목록은 만들지 않는다

    def test_topic_tags_are_not_shared(self):
        self.assertNotIn("tg", sl.strip("papers", PAPER))


class ExportTest(unittest.TestCase):
    def test_export_writes_one_object_per_line_newest_first(self):
        with tempfile.TemporaryDirectory() as td:
            site, out = Path(td, "site"), Path(td, "list")
            (site / "data").mkdir(parents=True)
            (site / "data/papers-etc.json").write_text(json.dumps([dict(PAPER, d="2026-11-01"), PAPER]))
            (site / "feed.json").write_text(json.dumps([NEWS]))
            (site / "social.json").write_text(json.dumps([SOCIAL]))
            sl.export(site, out)
            lines = (out / "papers.json").read_text().splitlines()
            self.assertEqual(lines[0], "[")
            self.assertEqual(json.loads(lines[1].rstrip(","))["d"], "2026-12-01")
            self.assertEqual(len(json.loads((out / "papers.json").read_text())), 2)
            self.assertNotIn("요약", (out / "papers.json").read_text())


if __name__ == "__main__":
    unittest.main()
