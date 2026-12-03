---
name: deep-note
description: 논문 한 편을 Obsidian 해설 노트(절별 해설, 표, 그림, 원문 인용, 한계, 다른 노트와의 관계)로 깊게 쓸 때 쓴다.
---

# 깊게 읽기 노트 스타일 가이드 (deep-note)

`status: deep`으로 바꾼 논문을 자세한 해설 노트로 쓸 때 따르는 규칙이다. 한 화면 반 정도의 정리면 충분하면 `paper-note`를 쓴다. 내 볼트에 기준 노트가 생기면 그 경로를 여기에 적어 두고, 형식이 바뀌면 이 파일만 고친다.

## 0. 입력과 출력

- **먼저 [example.md](example.md)를 읽는다.** 실제 노트에서 원문 인용 블록만 뺀 것이다. 절 구성, 표 쓰는 정도, 문체를 이 예시에 맞춘다.
- 입력: arXiv 번호(또는 PDF), 받은함 노트(`_inbox/<arxiv>.md`)가 있으면 그 머리말
- 원문 받기: `python3 epoche/epoche.py fetch <arxiv>` → `sources/<arxiv>/`에 본문(`text.md`), 그림(`fig-NN.png`), 그림 목록(`figures.md`), PDF(`paper.pdf`)가 생긴다. 그림과 PDF는 PyMuPDF가 있어야 나온다(`python3 -m pip install pymupdf`). **`text.md`를 끝까지 읽고 쓴다.**
- 출력: `<papers>/<topic>/NN-<짧은-이름>.md` (`<papers>`는 `epoche/epoche.toml`의 `vault`/`papers_folder`)
  - `NN`은 주제 폴더 안 순번(01부터). 서베이는 `00-survey.md`
  - PDF는 `<papers>/<topic>/pdf/NN-<이름>.pdf`, 그림은 `<papers>/<topic>/figures/NN-<이름>/fig-NN.webp`
  - PDF 파일 이름은 볼트 안에서 하나뿐이어야 한다(원문 링크가 파일 이름으로 PDF를 찾는다)
- 받은함 노트가 있으면 그 노트의 `deep:`에 `[[NN-이름]]`을 넣고 `status`를 `deep`으로 둔다. 다 쓰면 둘 다 `done`

## 1. 머리말

받은함 노트와 같은 필드 이름을 쓴다. 자세한 노트에서는 아래만 둔다.

```yaml
---
type: "paper"
arxiv: "2605.24526"
title: "정식 영문 제목"
published: "2026-05-23"
venue: "arXiv"            # 확인된 경우만 학회명 (예: "UIST 2024", "IMWUT 2026")
venue_verified: false
venue_source: ""          # doi:… · openreview · openalex · CVF open access
venue_claimed: ""         # 저자 표기·외부 기록이 있으나 확인 안 된 경우
license: "CC BY 4.0"
url: "https://arxiv.org/abs/2605.24526"
topic: "주제 폴더 이름"
themes: []
builds_on: []            # 관계 필드: link-notes skill 참고
compares_with: []
related: []
datasets: []
status: "done"
rating:
tags: ["paper"]
---
```

- 학회명은 DOI, OpenReview 채택 기록, 학회 출판본(CVF 등)으로 확인된 것만 `venue`에 쓴다. arXiv Comments나 OpenAlex만 있으면 `venue_claimed`에 적는다.
- OpenReview의 "CoRR"는 arXiv(DBLP 표기)이므로 학회가 아니다.

## 2. 문서 골격

순서를 지킨다. 절 제목의 내용은 논문에 맞게 바꾼다.

```markdown
# 짧은 이름
### 무엇을 하는 시스템/모델/벤치마크인지 한 줄 (명사구)

**저자(3~7명, 많으면 "et al.") · 소속 · 학회 또는 arXiv 번호v (YYYY-MM, 분야)** ([DOI …](https://doi.org/…))
[원문 PDF](https://arxiv.org/pdf/<id>v<n>) · [arXiv](https://arxiv.org/abs/<id>) · [HTML]/[코드·데이터](…)
데이터셋: [[데이터셋 노트]] · … · [[데이터셋 목록|전체 목록]]

> [!abstract] 요약
> 4~6문장. 기존 방식의 한계 → 제안 → 핵심 수치 → 해석 한 문장.

**Key Questions**
1. …
2. …
3. …

---

## 1. 문제 정의: <한 구절>
## 2. 기여
## 3. 방법 / 구조 (§N)
## 4. 평가 / 결과 (§N)
## 5. 설계 논의 (§N)        ← 논문에 있을 때만
## N. 한계와 검토 사항
### 다른 노트와의 관계        ← 한계 절 아래 하위 절
## N+1. 관련 개념의 출처 (또는 관련 연구)
## 부록: 그림 목록
```

- 큰 절 사이에는 `---`를 넣는다.
- 절 제목 끝에 논문 절 번호를 괄호로 붙인다: `## 3. 방법: Track-Forecast-Act (§3)`, `### 4.2 주요 결과 (Table 1)`.
- 그림·표 번호가 판본마다 다르면 요약 아래에 한 줄로 기준을 밝힌다: `*그림·표 번호는 arXiv v1 PDF 기준이다.*`

## 3. 문체

- 한국어 평서문(~다 체). 한 문장에 한 가지 내용.
- 전문 용어는 영어 그대로 쓴다: plan state, input context, controlled comparison, representation collapse, selective decoding, sparse annotation → dense supervision.
- 말투가 가볍거나 AI가 쓴 티가 나는 표현을 쓰지 않는다: "골라 쓴다", "읽는 법", "주목하자", "핵심이다", "~해 보자", "살펴보자". `epoche check`가 이 목록을 검사한다.
- 문장마다 정보가 하나씩 있어야 한다. "이는 중요한 의미를 가진다", "다양한 실험을 통해" 같은 내용 없는 문장은 지운다.
- 직접 만든 비유는 쓰지 않는다. 💡 같은 강조 callout도 쓰지 않는다.
- 논문의 주장과 작성자 해석을 구분한다. 작성자 해석은 문장 끝에 `(노트 작성자 의견)`을 붙인다. 저자의 해석은 "저자들은 …라고 해석한다"로 쓴다.
- 강조(`**…**`)는 대비가 핵심인 단어에만 쓴다: "실수가 일어난 **뒤에**", "**시점**에서 나온다".
- 수치는 원문 그대로, 단위와 비교 대상을 함께 쓴다: "성공률을 15%에서 65%로 높였다".

## 4. 표

- 비교·구성 요소·조건·지표·결과·한계는 표로 쓴다.
- 열 제목은 정확한 명사로 쓴다: "예측 대상", "주요 내용", "평가 항목", "구성 요소", "방법", "출력". 질문형("무엇을 맞히나")은 쓰지 않는다.
- 결과 표는 제안 방법 행을 굵게, 지표 방향을 `↑`/`↓`로 표시한다.
- 실험 설계는 "조건" 표와 "지표 | 정의" 표를 나눠 쓴다.

## 5. 그림

```markdown
![Fig. 3 · 전체 구조](figures/01-abc/fig-03.webp)

*Fig. 3 · 그림이 보여 주는 흐름을 한두 문장으로. (A)(B) 패널은 차례로 설명. [원문 p. 4](https://arxiv.org/pdf/<id>v<n>#page=4)*
```

- 그림은 해당 내용을 설명하는 문단 바로 뒤에 둔다. 논문 순서가 아니라 노트 흐름 순서다.
- 캡션은 원문 캡션 번역이 아니라 그림을 읽는 데 필요한 내용을 다시 쓴 것이다.
- 그림은 `epoche fetch`가 잘라 둔 `sources/<arxiv>/fig-NN.png`를 쓴다. 노트에 넣을 그림을 `figures/NN-<이름>/`으로 복사한다(webp로 바꿀 수 있으면 바꾼다).
- **복사하기 전에 그림 파일을 하나씩 열어 본다.** 잘린 위치는 자동으로 정한 것이라 틀릴 수 있다(패널 하나만 잘림, 위 표가 같이 잘림). 틀렸으면 `figures.md`의 쪽 번호로 쪽 전체를 본 뒤 다시 자른다.
  ```bash
  python3 epoche/epoche.py crop sources/<arxiv>/paper.pdf 4 /tmp/p4.png --zoom 1          # 쪽 전체 보기
  python3 epoche/epoche.py crop sources/<arxiv>/paper.pdf 4 fig-03.png 0.08 0.10 0.92 0.45  # x0 y0 x1 y1 (0~1 비율)
  ```
- 그림을 볼 수 없는 에이전트는 `figures.md`의 원문 캡션으로 내용을 확인하고, 보고에 "그림 자르기 미확인"을 적는다.
- 그림이 받아지지 않았으면(PyMuPDF 없음, HTML에 그림 없음) 그림 자리를 지어내지 않는다. 그림 목록만 쓰고 보고에 적는다.
- 그림은 내 볼트에만 두고 공개 저장소에 올리지 않는다.
- 부록 "그림 목록"에는 본문에 넣지 않은 그림까지 전부 `| Fig. N (p. N) | 주요 내용 |`으로 적는다.

## 6. 원문 블록

해설 문단마다, 근거가 되는 원문 문장을 접힌 인용 블록으로 단다.

```markdown
> [!quote]- 원문 [[01-abc.pdf#page=4|§3.2 · p.4]]
> We formulate this as a conditional motion forecasting problem: …
>
> 두 번째 인용 문장 … [[01-abc.pdf#page=5|↗ §3.3 · p.5]]
```

- PDF 안 위치(`selection=`)를 계산해 주는 도구가 있으면 그것으로 넣는다. 없으면 `#page=N` 링크만 달아도 된다. 어느 쪽이든 원문 문장은 PDF에서 그대로 가져오고 지어내지 않는다.
- 인용은 영어 원문 그대로 둔다. 번역하지 않는다.
- 한 블록에 1~3문장. 주장·정의·수치의 근거가 되는 문장을 고른다.
- 이미 들어간 원문 블록은 고치지 않는다.

## 7. callout

허용하는 것만 쓴다.

| callout | 용도 |
|---|---|
| `> [!abstract] 요약` | 문서 맨 위 요약 1개 |
| `> [!quote]- 원문 …` | 원문 블록(도구가 넣음) |
| `> [!warning] <제목>` | 본문·그림·표 사이 수치 불일치, 판본 차이 |
| `> [!note] <제목>` | 저자가 단 단서나 실용성 제약처럼 본문 흐름 밖의 사실 |

## 8. 한계와 검토 사항

- `| 한계 | 설명 |` 표로 쓴다. 5~8행.
- 저자가 밝힌 한계와 작성자가 찾은 한계를 함께 쓴다. 저자가 밝힌 것은 그렇다고 적고 원문 블록을 단다.
- 일반화 범위(과제, 센서, 시점), 규칙 대 학습, 데이터 규모, 보고되지 않은 수치를 확인한다.

### 다른 노트와의 관계

- 머리말 관계 필드(`builds_on`, `compares_with`, `related`)에 넣은 노트마다 여기에 한 줄씩 설명한다. 필드의 뜻은 `link-notes` skill을 따른다.
- 같은 볼트의 다른 논문 노트와 비교한다. 상대 경로 링크를 쓴다: `[XYZ](../Other%20Topic/02-xyz.md)`.
- 무엇이 같고 다른지(시간 해상도, 예측 대상, 개입 시점)를 쓰고, 결합 가능성은 `(노트 작성자 의견)`으로 표시한다.

## 9. 관련 개념의 출처

- `- **개념**: 한 줄 설명. [저자 연도](링크)` 형식. DOI나 arXiv 링크를 쓴다.

## 10. 데이터셋 링크

- 논문이 쓰거나 만든 데이터셋은 `dataset-note` skill대로 데이터셋 노트로 링크하고 목록을 갱신한다. 머리말 `datasets`에도 넣는다.
- 자체 수집 데이터는 링크 대신 규모와 공개 여부를 적는다: `데이터: 자체 수집(… 324개, 공개 여부 미기재)`.

## 11. 쓰기 순서

1. `epoche fetch`로 원문을 받는다. `paper.pdf`를 `pdf/NN-<이름>.pdf`로 복사하고, `text.md`를 끝까지 읽는다. 머리말과 머리 부분(제목~Key Questions)을 쓴다.
2. 절별 해설을 쓴다. 표와 그림 위치를 정한다.
3. 그림을 확인하고(5장) 넣는다.
4. 원문 블록을 넣고, 인용 문장이 PDF에 실제로 있는지 다시 확인한다.
5. 한계, 다른 노트와의 관계, 관련 개념 출처, 그림 목록을 쓴다.
6. `python3 epoche/epoche.py check <노트>`가 ERROR 없이 끝날 때까지 고친다.
7. 받은함 노트의 `status`·`deep`을 갱신하고, `link-notes` skill의 "함께 고치기"를 따른다.

## 12. 하지 않는 것

- 사내 자료, 회사 관점의 평가·가설을 노트에 넣지 않는다.
- 초록을 그대로 옮겨 요약으로 쓰지 않는다. 다시 쓴다.
- 기존 노트를 바꿀 때는 바뀔 내용을 먼저 보여 주고, 되돌릴 수 있게 한다.

## 내 볼트에 맞추기

- 볼트 위치와 논문 폴더는 `epoche/epoche.toml`(`vault`, `papers_folder`)에 적는다. 이 파일은 git에 올라가지 않는다.
- 노트 모양은 `epoche/templates/paper.md`를 내 형식에 맞게 고친다.
