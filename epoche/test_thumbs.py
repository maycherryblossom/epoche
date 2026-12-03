import importlib.util, json, tempfile, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("thumbs", Path(__file__).parent / "thumbs.py")
th = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(th)


class ThumbsTest(unittest.TestCase):
    def test_html_image_url_relative_to_html_dir(self):
        # arXiv HTML has no <base>; src is "<id>v2/figures/x.png" relative to /html/
        self.assertEqual(th.html_img_url("2512.10942", "", "2512.10942v2/figures/a.png"),
                         "https://arxiv.org/html/2512.10942v2/figures/a.png")
        self.assertEqual(th.html_img_url("2512.10942", "", "/static/x.png"), "https://arxiv.org/static/x.png")
        self.assertEqual(th.html_img_url("2512.10942", '<base href="https://arxiv.org/html/2512.10942v1/">', "x1.png"),
                         "https://arxiv.org/html/2512.10942v1/x1.png")

    def test_html_image_url_rejects_non_arxiv_targets(self):
        self.assertIsNone(th.html_img_url("2512.10942", "", "file:///etc/passwd"))
        self.assertIsNone(th.html_img_url("2512.10942", "", "http://127.0.0.1:8080/x.png"))
        self.assertIsNone(th.html_img_url("2512.10942", '<base href="https://evil.example/">', "x1.png"))
        self.assertIsNone(th.html_img_url("2512.10942", "", "https://arxiv.org.evil.example/x.png"))

    def test_only_arxiv_items_without_thumbnail_are_filled(self):
        items = [
            {"url": "https://arxiv.org/abs/2612.01152", "t": "A"},
            {"url": "https://arxiv.org/abs/2611.00001", "t": "B", "img": True, "f": "2611.00001v1", "w": 640, "h": 300},
            {"url": "https://example.com/paper", "t": "C"},
            {"url": "https://arxiv.org/abs/2611.00002v3", "t": "D"},
        ]
        with tempfile.TemporaryDirectory() as td:
            data = Path(td, "papers.json")
            data.write_text("[\n" + ",\n".join(json.dumps(x) for x in items) + "\n]\n")
            calls = []

            def maker(aid, out):
                calls.append((aid, out.name))
                return None if aid == "2611.00002" else (640, 360)

            n = th.add_thumbs(data, Path(td, "img"), maker)
            d = json.loads(data.read_text())
            self.assertEqual(n, 1)
            self.assertEqual([c[0] for c in calls], ["2612.01152", "2611.00002"])
            self.assertEqual({k: d[0][k] for k in ("img", "f", "w", "h")},
                             {"img": True, "f": "2612.01152", "w": 640, "h": 360})
            self.assertNotIn("img", d[3])
            self.assertEqual(d[1]["f"], "2611.00001v1")
            self.assertEqual(data.read_text().count("\n"), 6)  # 대괄호 두 줄 + 객체 4줄


if __name__ == "__main__":
    unittest.main()
