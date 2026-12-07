---
name: slide-note
description: 논문 한 편을 세미나 발표용 슬라이드(Marp 마크다운, Background / Method / Results / Analysis / Discussion, 캡션 포함 원문 그림·표)로 만들 때 쓴다.
---

# 슬라이드 노트 스타일 가이드 (slide-note)

논문 한 편을 세미나 발표용 슬라이드로 만들 때 따르는 규칙이다. 논문마다 파일 하나를 만들고, 다른 논문과 묶지 않는다. 해설을 길게 쓰려면 `deep-note`, 한 화면 정리면 `paper-note`를 쓴다.

기준은 Stanford, MIT 강의 슬라이드와 AI 학회 구두 발표 슬라이드다. 요약이 아니라 **발표자가 원문에 충실하게 발표할 수 있을 만큼 자세하고 완전한** 덱을 만든다. Method와 평가 설정·결과를 빠뜨리지 않는다.

형식은 [Marp](https://marp.app) 마크다운이다. 표준 마크다운이라 Obsidian, 노션, GitHub에서 노트로 읽히고, `marp-cli`로 PDF·HTML·PPTX를 뽑는다.

## 0. 입력과 출력

- **먼저 [example.md](example.md)를 끝까지 읽는다.** 장 순서, 제목, 한 장에 넣는 양, 불릿 문체, 그림 배치, 발표자 노트를 이 예시에 맞춘다.
- 입력: arXiv 번호(또는 PDF). 같은 논문의 `deep-note`나 `paper-note`가 있으면 먼저 읽고 수치를 맞춘다.
- 원문 받기: `python3 epoche/epoche.py fetch <arxiv>` → `sources/<arxiv>/`의 `text.md`, `fig-NN.png`, `figures.md`, `paper.pdf`. **`text.md`를 끝까지 읽고 쓴다.**
- 출력:
  - 슬라이드: `<papers>/<topic>/slides/NN-<짧은-이름>.md`
  - 그림: `<papers>/<topic>/figures/NN-<짧은-이름>/` (캡션 포함본은 `fig-NN-cap.png`, `table-NN-cap.png`)
  - 미리보기: 같은 폴더에 `NN-<짧은-이름>.pdf`
- `NN`과 이름은 같은 논문의 deep-note와 같게 쓴다. 그림 폴더도 deep-note와 같이 쓴다.

## 1. 먼저 발표 구조를 정하고 확인받는다

슬라이드를 만들기 전에, 무엇을 어떤 순서로 전달할지 정한다. 논문 절 제목을 한 장씩 옮기지 않는다.

1. 발표의 줄거리를 한 단락으로 쓴다: 무엇이 문제인가 → 무엇을 제안하는가 → 효과가 있는가 → 왜 효과가 있는가 → 무엇이 남았는가.
2. 장 목록을 쓴다: `번호 · 섹션 · 제목 · 넣을 원문 그림/표 · 전달할 메시지 한 줄`.
3. **이 목록을 사용자에게 보여 주고 확인받은 뒤에** 슬라이드를 만든다.

## 2. 머리말

[example.md](example.md)의 머리말(`marp: true`부터 `style` 끝까지)을 그대로 복사한다. 글자 크기, 여백, 색을 논문마다 바꾸지 않는다.

## 3. 장 순서와 섹션

| 섹션 | 장 | 내용 |
|---|---|---|
| (표지) | 1장 | 짧은 이름, 원제, 저자 · 소속 · arXiv 번호v (YYYY-MM), **Task** 1~2줄, **Outline** 한 줄 |
| Background | 3~4장 | 과제 정의, 평가 방식과 지표, 기존 방식이 실패하는 지점(수치) |
| Method | 구분 장 + 3~5장 | 전체 구조 한 장 → 구성 요소별 한 장 → 통제하는 것과 못 하는 것, 비용 |
| Results | 구분 장 + 2~3장 | 주 결과, 좋아지지 않은 지표 |
| Ablation / Analysis | 구분 장 + 2~4장 | 구성 요소별 효과, 메커니즘 분석, 지름길(shortcut) 점검 |
| Limitations | 1장 | 저자가 밝힌 한계 + 수치 |
| Takeaways | 1장 | 번호 목록 3줄 |
| Discussion | 구분 장 + 2~3장 | 토론 질문. 다른 논문·데이터와의 비교 |

- 과제 정의에서 proactive인지(언제 말할지 스스로 정하는지), QA인지(질문이 올 때 답하는지)를 밝힌다.
- 섹션이 바뀌는 곳에 구분 장(`<!-- _class: divider -->`)을 둔다. 구분 장 제목은 질문이나 짧은 문장으로 쓴다: `# Does it work?`, `# Why does it work?`, `# Then train on exactly those moments`.

## 4. 제목

- **섹션 이름을 제목 앞에 붙인다.** 섹션 이름만 남색이다.
  ```markdown
  ## <span class="sec">Method:</span> Paired negatives
  ## <span class="sec">Ablation:</span> Clean cuts false alarms, notdone delays confirmation
  ```
  쓰는 섹션 이름: `Background`, `Method`, `Results`, `Ablation`, `Analysis`, `Discussion`. Limitations와 Takeaways 장은 제목 그대로 쓴다.
- 섹션 이름 뒤에는 그 장의 **질문이나 주장**을 영어로 쓴다. 논문에 있는 표현을 그대로 가져온다: `A timer beats every published model`, `Does it actually look at the video?`.
- 한국어로 옮겨 뜻이 흐려지는 제목은 쓰지 않는다. 고친 예:

| 쓰지 않은 제목 | 쓴 제목 |
|---|---|
| 영상을 보지 않는 시계 | Background: A timer beats every published model |
| 시계가 점수를 얻는 이유 | Background: Why do models end up inside? |
| 공개 결과 | Results: A 2B model moves beyond the frontier on both benchmarks |
| 쌍이 통제하는 것 | Method: What the pair controls, and what it doesn't |

## 5. 본문

- 제목 아래에 **부제 줄을 두지 않는다.** 하단 요약 바("Key insight:", "Problem:" 같은 라벨 상자)도 두지 않는다. 장마다 같은 틀을 붙이면 AI가 만든 슬라이드처럼 보인다.
- 원문 그림·표 하나 + 불릿 2~5개.
- 불릿은 **원문 문장을 거의 그대로 인용하되 짧게 자른다.** 한국어로 잇고, 원문 표현은 영어 그대로 따옴표에 넣는다.
  ```markdown
  - 규칙: "25 s into every step it raises an alarm, and at 30 s it declares the step complete" → F1 **0.373** vs 공개 최고 **0.27**
  - **silence** (6,315): "every 20 s inside a step, away from any annotated event" → "NO"
  ```
- 그 장의 결론이 되는 원문 문장이 있으면 마지막 불릿으로 둔다(모든 장에 두지 않는다).
- Discussion 장은 마지막 불릿에 `**Q.**`로 토론 질문을 쓴다.
- 자세한 수치, 부록 결과, 덜 중요한 비교는 발표자 노트(`<!-- … -->`)에 쓴다.

### 문체

- "~함" 체. 한 불릿에 한 가지 내용.
- 전문 용어는 영어 그대로 쓴다: per-step protocol, anchor, time stamp, frontier, false alarm, paired negative.
- **논문의 비유어를 한국어로 직역해 주어로 쓰지 않는다.** 원문이 "the clock"이라고 써도 "시계가 점수를 얻는다"처럼 쓰지 않고, 무엇이 어떻게 작동하는지 쓴다.

| 모호한 표현 | 고친 표현 |
|---|---|
| 시계가 점수를 얻음 | 첫 확인만 ±15초 안에 들면 인정되므로, 경과 시간만 보고 말할 시점을 고르는 규칙도 점수를 받음 |
| 영상을 보지 않는 정책 | 프레임을 입력으로 쓰지 않고 "시작 25초에 경보, 30초에 완료 확인"만 하는 규칙 |
| 모델이 시계를 따라감 | time stamp만 2배·절반으로 바꿔도 실수 판별 AUROC가 0.971 → 0.79–0.80으로 떨어짐 |
| 같은 녹화·같은 경과시간 오답 예시 | YES 예시마다 같은 영상의 다른 단계에서 "단계 시작 후 경과 시간"이 같은 시점을 NO 예시로 짝지음 |
| 남길 토큰을 정함 | 메모리에 저장할 visual token을 고름 |
| 관련 있는 과거 구간만 고름 | 후보 12개 → 같은 Video-LLM이 후보마다 Yes logit − No logit → 2.2 이상 최대 4개 |

- "누가 무엇을 하는지"를 빼지 않는다.
- 처음 나오는 용어는 그 자리에서 정의한다.
- 수치는 원문 그대로, 비교 대상과 방향을 함께 쓴다: "IC-Acc 14.4 → 59.0". 점수를 쓰기 전에 그 점수가 무엇을 잰 값인지 밝힌다.
- 유의하지 않은 차이, 좋아지지 않은 지표, 늘어난 비용도 쓴다.
- 강조(`**…**`)는 핵심 수치와 용어에만 쓴다. `**91%**가`처럼 굵은 글씨 바로 뒤에 한글 조사가 붙으면 굵게 보이지 않으므로 문장을 바꾼다.
- 작성자 해석은 `(노트 작성자 의견)`을 붙인다.
- 슬라이드 제목에 `·`로 두 구절을 잇지 않는다.

## 6. 그림과 표

- **모든 내용 장에 원문 그림·표·영상 프레임을 넣는다.** 직접 만든 표나 도식은 넣지 않는다. 원문 문단을 마크다운 표로 바꿔 적는 것도 직접 만든 표다. 그럴 때는 원문 인용 불릿으로 쓴다.
- **원문 캡션을 함께 넣는다.** 그림은 캡션을 아래에, 표는 위에 둔다(논문 배치와 같게). 캡션은 다시 쓰지 않고 PDF에서 잘라 붙인다.
- 강조가 필요하면 원문 그림 위에 빨간 테두리 상자를 그린다(`fig-NN-hl.png`). 그 밖에는 원문을 고치지 않는다.
- 배치는 두 가지만 쓴다.
  - **그림 + 아래 불릿**: `![h:400](../figures/NN-이름/fig-02-cap.png)`. 높이(`h:`)로 맞춘다. 불릿 2줄이면 h:400, 3~5줄이면 h:330 안팎.
  - **오른쪽 그림 + 왼쪽 불릿**: `![bg right:38% fit](../figures/NN-이름/table-s12-cap.png)`. 세로로 긴 표, 불릿이 길 때.
- 캡션 글씨가 읽히지 않을 만큼 작아지면(그림 높이 200px 미만) 그 장은 캡션 없는 그림을 쓰고, 같은 그림의 캡션 포함본을 다른 장에 둔다.
- 이미지 경로는 표준 마크다운 상대 경로로 쓴다. Obsidian 위키링크(`![[...]]`)는 쓰지 않는다.

### 자르기

PDF에서 3배로 자른다. 좌표는 추측하지 않고 PyMuPDF로 블록 위치를 읽어 정한다.

```python
import pymupdf, re
d = pymupdf.open("sources/<arxiv>/paper.pdf")
for i, p in enumerate(d):
    for b in p.get_text("blocks"):          # (x0, y0, x1, y1, text, ...)
        if re.match(r"(Figure|Table)\s*S?\d", b[4].strip()):
            print(i, [round(v) for v in b[:4]], b[4][:60])
# 그림 영역 + 캡션 블록을 한 번에 자르거나, 따로 잘라 세로로 붙인다
p.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(x0, y0, x1, y1)).save("fig-02-cap.png")
```

- 캡션 블록 바로 아래 블록이 캡션의 이어짐인지 본문인지 확인한다.
- **자른 그림은 하나씩 열어 본다.** 표 머리 행이나 캡션 끝줄이 잘리는 경우가 많다.
- 그림은 볼트에만 두고 공개 저장소에 올리지 않는다.

## 7. 미리보기와 확인

```bash
npx -y @marp-team/marp-cli@4.1.2 "NN-이름.md" --html --allow-local-files --pdf </dev/null
```

- `--html`이 있어야 `<span class="sec">`가 보인다. `</dev/null`이 없으면 백그라운드에서 멈출 수 있다.
- PDF를 쪽마다 이미지로 열어 본다(6장씩 모은 contact sheet로 보고, 의심되는 장은 원래 크기로 연다). 넘치면 그림 높이를 줄이거나 불릿을 노트로 옮긴다.
- 보고에 장 목록(번호 · 제목 · 넣은 그림)과 넘침 확인 결과를 적는다. 확인하지 못했으면 그렇다고 적는다.

## 8. 하지 않는 것

- 여러 논문을 한 파일에 묶지 않는다. 비교가 필요하면 `topic-survey`에 쓴다.
- 원문에 없는 수치, 확인하지 않은 학회명을 쓰지 않는다.
- 장마다 같은 장식 틀(부제 줄, 하단 요약 바, 섹션 태그 상자)을 붙이지 않는다.
- 사내 자료를 넣지 않는다.
- 기존 노트를 바꿀 때는 바뀔 내용을 먼저 보여 주고, 되돌릴 수 있게 한다. 새로 만든 파일은 목록으로 알린다.
