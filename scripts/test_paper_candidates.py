import json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paper_candidates as pc

ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
 <entry><id>http://arxiv.org/abs/2611.38688v1</id><published>2026-11-28T10:00:00Z</published>
  <title>StreamDLM:  Streaming Video
   Understanding</title><summary> A  b </summary>
  <author><name>Zifeng Wang</name></author><author><name>Jiangtao Wu</name></author></entry>
</feed>"""


class PaperCandidates(unittest.TestCase):
    def test_parse_atom(self):
        [x] = pc.parse_atom(ATOM)
        self.assertEqual(x["arxiv"], "2611.38688")
        self.assertEqual(x["title"], "StreamDLM: Streaming Video Understanding")
        self.assertEqual(x["published"], "2026-11-28")
        self.assertEqual(x["authors"], ["Zifeng Wang", "Jiangtao Wu"])
        self.assertEqual(x["url"], "https://arxiv.org/abs/2611.38688")

    def test_known_papers_reads_site_data(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "data").mkdir()
            (pathlib.Path(d) / "data" / "papers-x.json").write_text(json.dumps(
                [{"url": "https://arxiv.org/abs/2611.40933", "t": "LiveCue: Your VLM"}, None]))
            ids, titles = pc.known_papers(pathlib.Path(d))
        self.assertIn("2611.40933", ids)
        self.assertIn("livecue your vlm", titles)

    def test_merge_drops_known_old_and_duplicates(self):
        a = {"arxiv": "1", "title": "A", "published": "2026-11-20", "abstract": "", "authors": []}
        known = {"arxiv": "2", "title": "Known", "published": "2026-11-20", "abstract": "", "authors": []}
        old = {"arxiv": "3", "title": "Old", "published": "2025-01-01", "abstract": "", "authors": []}
        out = pc.merge([("검색: q", [a, known, old]), ("기준: s", [dict(a), dict(old)])], {"2"}, set(), "2026-11-01")
        by = {x["arxiv"]: x for x in out}
        self.assertEqual(set(by), {"1", "3"})          # 기준 논문 갈래는 기간이 지나도 남긴다
        self.assertEqual(by["1"]["why"], ["검색: q", "기준: s"])
        self.assertEqual(out[0]["arxiv"], "1")          # 여러 갈래에서 잡힌 것이 먼저


if __name__ == "__main__":
    unittest.main()
