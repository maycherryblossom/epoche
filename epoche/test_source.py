import importlib.util, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("source", Path(__file__).parent / "source.py")
src = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(src)

HTML = """<html><body><article class="ltx_document">
<h1 class="ltx_title ltx_title_document">A Paper</h1>
<div class="ltx_abstract"><h6 class="ltx_title">Abstract</h6><p class="ltx_p">We do X.</p></div>
<section id="S1" class="ltx_section"><h2 class="ltx_title ltx_title_section"><span class="ltx_tag ltx_tag_section">1 </span>Introduction</h2>
<div class="ltx_para"><p class="ltx_p">Latency is <math alttext="\\lambda_{i}"><semantics><mi>λ</mi></semantics></math> per wearer.</p></div>
<figure id="S1.F1" class="ltx_figure"><img src="x1.png" class="ltx_graphics"><figcaption class="ltx_caption"><span class="ltx_tag ltx_tag_figure">Figure 1: </span>System overview.</figcaption></figure>
<figure id="S1.F2" class="ltx_figure"><img src="" class="ltx_graphics ltx_missing ltx_missing_image"><figcaption class="ltx_caption"><span class="ltx_tag ltx_tag_figure">Figure 2: </span>Missing one.</figcaption></figure>
<figure id="S1.T1" class="ltx_table"><figcaption class="ltx_caption"><span class="ltx_tag ltx_tag_table">Table 1: </span>Results.</figcaption>
<table class="ltx_tabular"><tr><td>Method</td><td>Acc</td></tr><tr><td>Ours</td><td>59.9</td></tr></table></figure>
<ul class="ltx_itemize"><li class="ltx_item"><span class="ltx_tag ltx_tag_item">•</span><div class="ltx_para"><p class="ltx_p">First point.</p></div></li></ul>
</section>
<section id="bib" class="ltx_bibliography"><h2 class="ltx_title">References</h2><ul><li>Ref A</li></ul></section>
</article></body></html>"""


class HtmlTest(unittest.TestCase):
    def setUp(self):
        self.md, self.figs = src.html_to_markdown(HTML)

    def test_sections_become_headings(self):
        self.assertIn("## 1 Introduction", self.md)

    def test_abstract_kept(self):
        self.assertIn("We do X.", self.md)

    def test_math_uses_tex(self):
        self.assertIn("$\\lambda_{i}$ per wearer", self.md)

    def test_figure_caption_is_marked(self):
        self.assertIn("[Figure 1] System overview.", self.md)

    def test_table_rows_are_pipe_rows(self):
        self.assertIn("| Ours | 59.9 |", self.md)

    def test_list_item(self):
        self.assertIn("- First point.", self.md)
        self.assertNotIn("•", self.md)

    def test_bibliography_dropped(self):
        self.assertNotIn("Ref A", self.md)

    def test_figures_collected_with_image_or_none(self):
        self.assertEqual([(f["n"], f["img"]) for f in self.figs], [(1, "x1.png"), (2, None)])
        self.assertEqual(self.figs[0]["caption"], "System overview.")


class CaptionTest(unittest.TestCase):
    def test_caption_styles(self):
        for t in ["Figure 1: Overview", "Fig. 3. Results", "Figure 1   System model", "Figure   8   Mean", "Figure 2 (a) panel"]:
            self.assertTrue(src.CAPTION_RE.match(t), t)

    def test_body_sentence_is_not_caption(self):
        for t in ["Fig.  3  shows how", "Figure 3 compares the two"]:
            self.assertFalse(src.CAPTION_RE.match(t), t)


class RegionTest(unittest.TestCase):
    PAGE = (0, 0, 600, 800)

    def test_union_of_graphics_above_caption_below_paragraph(self):
        cap = (50, 400, 550, 420)
        graphics = [(60, 250, 300, 390), (310, 260, 540, 395), (60, 600, 540, 700)]
        paras = [(50, 100, 550, 230)]
        self.assertEqual(src.figure_region(cap, graphics, paras, self.PAGE), (60, 250, 540, 395))

    def test_graphic_above_paragraph_is_excluded(self):
        cap = (50, 400, 550, 420)
        graphics = [(60, 50, 540, 120), (60, 300, 540, 390)]
        paras = [(50, 150, 550, 280)]
        self.assertEqual(src.figure_region(cap, graphics, paras, self.PAGE), (60, 300, 540, 390))

    def test_column_caption_ignores_other_column(self):
        cap = (40, 400, 290, 420)        # left column
        graphics = [(40, 300, 290, 395), (320, 300, 560, 395)]
        self.assertEqual(src.figure_region(cap, graphics, [], self.PAGE), (40, 300, 290, 395))

    def test_full_width_boundary_stops_right_column_figure(self):
        cap = (320, 416, 547, 458)                       # right column caption
        boundary = [(67, 215, 546, 237)]                 # previous full-width caption
        graphics = [(67, 60, 546, 210), (320, 250, 547, 410)]
        self.assertEqual(src.figure_region(cap, graphics, boundary, self.PAGE), (320, 250, 547, 410))

    def test_table_graphic_below_table_caption_is_boundary(self):
        tcap = (66, 189, 410, 198)
        graphics = [(66, 200, 540, 300), (66, 330, 540, 460)]
        self.assertEqual(src.table_graphics([tcap], graphics), [(66, 200, 540, 300)])

    def test_graphic_crossing_boundary_is_clipped(self):
        cap = (66, 467, 545, 487)
        graphics = [(143, 157, 430, 456)]                # one cluster: table + chart
        bounds = [(210, 239, 402, 262)]                  # table rows
        self.assertEqual(src.figure_region(cap, graphics, bounds, self.PAGE), (143, 262, 430, 456))

    def test_table_rows_chain_below_caption(self):
        tcap = (66, 189, 410, 198)
        texts = [(272, 213, 379, 220), (210, 226, 402, 233), (210, 239, 402, 262), (290, 278, 398, 287)]
        self.assertEqual(src.table_rows([tcap], texts), texts[:3])

    def test_no_graphics_takes_band_above_caption(self):
        cap = (50, 400, 550, 420)
        paras = [(50, 100, 550, 230)]
        self.assertEqual(src.figure_region(cap, [], paras, self.PAGE), (50, 230, 550, 400))


if __name__ == "__main__":
    unittest.main()
