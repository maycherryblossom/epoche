import re
import importlib.util, tempfile, unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("check_note", Path(__file__).parent / "check_note.py")
cn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cn)

SUMMARY = "가" * 500

PAPER = f"""---
hook: "클라우드 답을 기다리며 엣지에서 도구 미리 돌리기"
status: "read"
summary_by: "ai"
---
# 제목

## 한 줄
한 문장이다.

## 요약
{SUMMARY}

## 핵심 정리

| 항목 | 내용 |
|---|---|
| 문제 | 지연 |
| 입력 → 출력 | 질의 → 답 |
| 방법 | 선실행 |
| 학습 | 학습 없음 |
| 평가 | 4개 과제 |
| 주요 결과 | 평균 지연 38.8% 감소 |
| 공개 | 코드 미공개 |
| 한계 | 저자가 밝힌 한계 절 없음 |

## 데이터셋
- 자체 수집

## 관계
- 없음

## 왜 볼 만한가
P1에 닿는다.
"""


def errors(text, kind="auto", files=(), source_text=None, source_figs=None):
    with tempfile.TemporaryDirectory() as td:
        for f in files:
            Path(td, f).parent.mkdir(parents=True, exist_ok=True)
            Path(td, f).write_bytes(b"x")
        p = Path(td, "note.md")
        p.write_text(text, encoding="utf-8")
        src = Path(td, "sources")
        if source_text is not None:
            (src / "2601.00001").mkdir(parents=True)
            (src / "2601.00001" / "text.md").write_text(source_text, encoding="utf-8")
        if source_figs is not None:
            (src / "2601.00001").mkdir(parents=True, exist_ok=True)
            (src / "2601.00001" / "figures.md").write_text(source_figs, encoding="utf-8")
        res = cn.check(p, kind, sources=src)
        return [m for lvl, m in res if lvl == "ERROR"], [m for lvl, m in res if lvl == "WARN"]


class PaperNoteTest(unittest.TestCase):
    def test_good_note_passes(self):
        self.assertEqual(errors(PAPER)[0], [])

    def test_missing_section(self):
        e, _ = errors(PAPER.replace("## 관계\n- 없음\n", ""))
        self.assertTrue(any("관계" in m for m in e))

    def test_summary_too_short(self):
        e, _ = errors(PAPER.replace(SUMMARY, "가" * 100))
        self.assertTrue(any("요약" in m and "100" in m for m in e))

    def test_missing_table_row(self):
        e, _ = errors(PAPER.replace("| 공개 | 코드 미공개 |\n", ""))
        self.assertTrue(any("공개" in m for m in e))

    def test_empty_hook(self):
        e, _ = errors(PAPER.replace('hook: "클라우드 답을 기다리며 엣지에서 도구 미리 돌리기"', 'hook: ""'))
        self.assertTrue(any("hook" in m for m in e))

    def test_template_placeholder_left(self):
        e, _ = errors(PAPER.replace("P1에 닿는다.", "<site/config.json의 topics 중 어디에 닿는지>"))
        self.assertTrue(any("자리표시" in m for m in e))

    def test_banned_phrase(self):
        e, _ = errors(PAPER.replace("한 문장이다.", "본 논문은 획기적인 방법을 제안한다."))
        self.assertTrue(any("본 논문은" in m for m in e))
        self.assertTrue(any("획기적" in m for m in e))

    def test_haeyo_ending(self):
        e, _ = errors(PAPER.replace("한 문장이다.", "한 문장이에요."))
        self.assertTrue(any("해요체" in m for m in e))

    def test_quote_block_is_ignored(self):
        e, _ = errors(PAPER.replace("한 문장이다.", "한 문장이다.\n\n> [!quote]- 원문\n> 본 논문은 이라고 써도 인용이면 괜찮다"))
        self.assertEqual(e, [])

    def test_unread_body_warns(self):
        _, w = errors(PAPER.replace("P1에 닿는다.", "P1에 닿는다. (본문 미확인)"))
        self.assertTrue(any("본문 미확인" in m for m in w))

    def test_long_english_sentence_warns(self):
        eng = "We propose a novel framework that executes tools speculatively at the edge while the cloud model is still reasoning."
        _, w = errors(PAPER.replace("한 문장이다.", eng))
        self.assertTrue(any("영어" in m for m in w))

    def test_results_without_number_warns(self):
        _, w = errors(PAPER.replace("평균 지연 38.8% 감소", "지연이 줄었다"))
        self.assertTrue(any("주요 결과" in m for m in w))


DEEP = """---
status: "done"
---
# QueueSpec
### 한 줄

> [!abstract] 요약
> 요약이다.

**Key Questions**
1. 하나
2. 둘
3. 셋

---

## 1. 문제 정의
본문이다.

![Fig. 1 · 구조](figures/01-q/fig-01.png)

## 5. 한계와 검토 사항

| 한계 | 설명 |
|---|---|
| a | b |
| a | b |
| a | b |
| a | b |
| a | b |

## 부록: 그림 목록

| 그림 | 주요 내용 |
|---|---|
| Fig. 1 (p. 2) | 구조 |
"""


class DeepNoteTest(unittest.TestCase):
    def test_good_deep_note_passes(self):
        self.assertEqual(errors(DEEP, files=["figures/01-q/fig-01.png"])[0], [])

    def test_missing_image_file(self):
        e, _ = errors(DEEP)
        self.assertTrue(any("fig-01.png" in m for m in e))

    def test_no_figures_is_error(self):
        e, _ = errors(DEEP.replace("![Fig. 1 · 구조](figures/01-q/fig-01.png)", ""))
        self.assertTrue(any("그림" in m for m in e))

    def test_too_few_key_questions(self):
        e, _ = errors(DEEP.replace("3. 셋\n", ""), files=["figures/01-q/fig-01.png"])
        self.assertTrue(any("Key Questions" in m for m in e))

    def test_vague_cell_warns(self):
        t = DEEP.replace("## 5. 한계", "| 방법 | 결과 |\n|---|---|\n| A | 향상 |\n| B | 우수 |\n\n## 5. 한계")
        _, w = errors(t, files=["figures/01-q/fig-01.png"])
        self.assertTrue(any("향상" in m for m in w))

    def test_numeric_table_without_direction_warns(self):
        t = DEEP.replace("## 5. 한계", "| 모델 | 정확도 | F1 |\n|---|---:|---:|\n| A | 57.0 | 0.41 |\n| **B** | **63.9** | **0.52** |\n\n## 5. 한계")
        _, w = errors(t, files=["figures/01-q/fig-01.png"])
        self.assertTrue(any("↑" in m for m in w))

    def test_numeric_table_with_direction_passes(self):
        t = DEEP.replace("## 5. 한계", "| 모델 | 정확도 ↑ | 지연 (ms) ↓ |\n|---|---:|---:|\n| A | 57.0 | 41 |\n| **B** | **63.9** | **32** |\n\n## 5. 한계")
        _, w = errors(t, files=["figures/01-q/fig-01.png"])
        self.assertFalse(any("↑" in m for m in w))

    def test_source_table_missing_from_note_warns(self):
        t = DEEP.replace('status: "done"', 'arxiv: "2601.00001"\nstatus: "done"').replace("본문이다.", "본문이다. Table 1과 Tables 2–3을 옮겼다.")
        _, w = errors(t, files=["figures/01-q/fig-01.png"], source_text="See Table 1. Table 2: x. Table 3: y. Table 4: z. Table 7 in appendix.")
        hit = [m for m in w if "원문 Table" in m]
        self.assertTrue(hit)
        self.assertIn("4", hit[0])
        self.assertIn("7", hit[0])
        self.assertNotIn("Table 2", hit[0])

    def test_all_source_tables_mentioned_passes(self):
        t = DEEP.replace('status: "done"', 'arxiv: "2601.00001"\nstatus: "done"').replace("본문이다.", "본문이다. Table 1, Table 2.")
        _, w = errors(t, files=["figures/01-q/fig-01.png"], source_text="Table 1: a. Table 2: b.")
        self.assertFalse(any("원문 Table" in m for m in w))

    def test_figure_and_table_list_heading_accepted(self):
        e, _ = errors(DEEP.replace("## 부록: 그림 목록", "## 부록: 그림·표 목록"), files=["figures/01-q/fig-01.png"])
        self.assertEqual(e, [])

    def test_no_figure_but_listed_figures_is_error(self):
        t = re.sub(r"^!\[.*$", "", DEEP, flags=re.M) + "\n그림 없음\n\n| Fig. 1 (p. 2) | 구조 |\n"
        e, _ = errors(t)
        self.assertTrue(any("Fig." in m and "본문에 그림" in m for m in e))

    def test_listed_figure_not_shown_is_error(self):
        t = DEEP + "\n| Fig. 2 (p. 3) | 예 |\n| Fig. 4–5 (p. 6) | 예 |\n"
        e, _ = errors(t, files=["figures/01-q/fig-01.png"])
        hit = [m for m in e if "넣지 않은 그림" in m]
        self.assertTrue(hit)
        self.assertIn("2, 4, 5", hit[0])

    def test_figure_in_source_but_not_in_note_is_error(self):
        t = DEEP.replace('status: "done"', 'arxiv: "2601.00001"\nstatus: "done"')
        figs = "| 번호 | 쪽 | 파일 | 원문 캡션 |\n|---|---|---|---|\n| Fig. 1 | 2 | fig-01.png | a |\n| Fig. 2 | 3 | fig-02.png | b |\n"
        e, _ = errors(t, files=["figures/01-q/fig-01.png"], source_figs=figs)
        self.assertTrue(any("원문에 있는데" in m and "Fig. 2" in m for m in e))

    def test_grouped_figs_row_is_read(self):
        t = DEEP + "\n| Figs. 2–3 (p. 4) | 예 |\n"
        e, _ = errors(t, files=["figures/01-q/fig-01.png"])
        self.assertTrue(any("넣지 않은 그림: Fig. 2, 3" in m for m in e))

    def test_dotted_appendix_range_is_read(self):
        t = DEEP + "\n| Fig. C.1–C.3 (pp. 20–21) | 예 |\n"
        e, _ = errors(t, files=["figures/01-q/fig-01.png"])
        self.assertTrue(any("넣지 않은 그림: Fig. C.1, C.2, C.3" in m for m in e))

    def test_auto_detects_deep(self):
        self.assertEqual(cn.detect_kind(DEEP), "deep")
        self.assertEqual(cn.detect_kind(PAPER), "paper")


if __name__ == "__main__":
    unittest.main()
