---
marp: true
size: 16:9
paginate: true
style: |
  section { font-size: 21px; padding: 36px 52px; line-height: 1.45; justify-content: flex-start; }
  h1 { font-size: 40px; color: #1f3b5c; }
  h2 { font-size: 30px; color: #1f3b5c; margin-bottom: 10px; }
  h3 { font-size: 23px; color: #555; margin: 4px 0; }
  table { font-size: 17px; }
  li { margin: 1px 0; }
  img { display: block; margin: 4px auto; }
  section.title { justify-content: center; }
  .src { font-size: 15px; color: #888; }
  header { font-size: 15px; color: #1f3b5c; top: 18px; }
---

<!-- _class: title -->
<!-- _paginate: false -->

# Dreamcatcher

### Remembering What Surprises a World Model in Video Streams

Jinxi He, Ce Zhang, Wenhe Liu, Jianshu Zhang, Katia P. Sycara, Yaqi Xie · CMU, Northwestern, UIUC · arXiv 2611.31765v1 (2026-11)

**과제**: 스트리밍 비디오 QA
- 영상이 들어오는 중 아무 시점에 질문이 오면, 그때까지 본 영상만으로 답함
- 언제 말할지 스스로 정하는 proactive 과제는 아님

---

## Problem

![w:1000](../figures/06-dreamcatcher/fig-01.png)

- Video-LLM은 영상을 2초 블록 단위로 읽고, 블록마다 visual token을 수백 개 만듦 → 긴 스트림에서는 질문이 오기 전에 일부만 메모리에 저장해야 함
- 기존 방법은 이전 프레임과 얼마나 다른지로 저장할 visual token을 고름 → 변화는 크지만 예상 가능한 장면(카메라 이동 등)과, 변화는 작지만 예상 밖인 세부를 구분하지 못함

<span class="src">Fig. 1</span>

---

## 해결 방식

![w:1000](../figures/06-dreamcatcher/fig-02.png)

추가 학습 없이, 고정된 V-JEPA 2의 예측 오차로 메모리에 저장할 visual token을 고르고, 답할 때는 근거가 되는 과거 구간만 골라 씀

<span class="src">Fig. 2</span>

---

<!-- _header: 해결 방식 -->

## surprisal score와 메모리 저장

- **surprisal score**: V-JEPA 2가 직전 14초 영상으로 다음 2초 블록의 패치(16×16 격자)별 feature를 예측하고, 실제 feature와의 정규화된 차이를 계산함
  - **블록**: 영상을 2초씩 자른 단위. Video-LLM은 1 fps로 읽으므로 블록 하나는 프레임 2장
  - **패치**: V-JEPA 2가 프레임 중앙 256×256을 나눈 16×16 = 256개 공간 단위

| 점수 | 계산 | 용도 |
|---|---|---|
| 블록 점수 | 블록 안 모든 패치의 평균 → 2초마다 숫자 1개 | 언제 예상 밖이었는지 → 구간을 자를 때 씀 |
| 패치 점수 | 16×16 지도를 Video-LLM의 visual token 격자로 옮김 → token마다 숫자 1개 | 화면 어디가 예상 밖이었는지 → 저장할 token을 고를 때 씀 |

- **메모리 저장**
  - 블록 점수가 튀는 지점에서 영상을 구간으로 자름 (구간 길이 4–16초)
  - 구간마다 visual token 일부만 저장하고 나머지는 버림. 화면을 고르게 대표하는 visual token과, 패치 점수가 높은 위치의 visual token을 저장함
  - 오래된 구간일수록 적게 저장함. 최근 구간은 거의 전부, 오래된 구간은 최소 30%

---

<!-- _header: 해결 방식 -->

## 답변 시점 (Evidence Gate)

질문이 오면 과거 구간을 골라 **anchor**(최근 4–7초 영상, visual token 전부)와 함께 Video-LLM에 넣음

- **① 후보 추리기**
  - 구간마다 저장해 둔 프레임 embedding 평균(PE-Core)과 질문의 cosine similarity를 계산함. 객관식이면 선택지와의 유사도도 0.25 가중치로 더함
  - 여기에 최근 구간일수록 높은 가산점(60초 시간상수로 감소)을 더함 → 합산 점수 상위 12개 구간을 후보로 남김
- **② 근거 판정**
  - 답을 내기 전에, 같은 Video-LLM에 후보 구간마다 "anchor + 후보 구간 + 질문"을 따로 넣음
  - "anchor에 없는 근거를 더해 주는가?"를 묻고, 텍스트를 생성하지 않고 Yes logit − No logit을 점수로 씀
  - anchor는 한 번만 처리해 캐시로 공유함
- **③ 채택**: 점수 2.2 이상인 후보 중 상위 최대 4개만 넣고 답을 생성함. 넘는 후보가 없으면 anchor만으로 답함

---

<!-- _header: Result -->

## OVO-Bench

![w:760](../figures/06-dreamcatcher/table-01.png)

- **OVO-Bench Overall (%)**: 질문 시점까지의 영상만 보고 푸는 객관식 1,468문항. Real-Time Perception 6과제 평균과 Backward Tracing 3과제 평균을 다시 평균함 (Forward Active Responding은 평가하지 않음)

<span class="src">Table 1</span>

---

## Result

![bg right:45% fit](../figures/06-dreamcatcher/fig-07.png)

- **Qwen3.8-27B**: Overall **78.9%** (↑)
  - 같은 모델에 지금까지의 영상을 1 fps로 전부 넣으면 73.2%
  - 학습 없는 메모리 방법 중 최고. Video-LLM 4종 모두에서 최고
- **Evidence Gate 효과 (Qwen3.8-27B)**

| 넣은 영상 | Overall ↑ | 응답 시간 ↓ |
|---|---|---|
| anchor만 | 76.1 | 0.49초 |
| 후보 상위 4개를 판정 없이 | 77.0 | 1.02초 |
| ①+②+③ 적용 | 78.9 | 3.20초 |

- **비용**: 답변 생성 시 입력 visual token 수(질문당 평균)를 1 fps로 전부 넣는 경우보다 **80% 넘게** 줄임 (Qwen 계열 3종). 대신 판정 단계 때문에 질문당 응답 시간은 늘어남

<span class="src">Fig. 7</span>

---

## 요약

- **Problem**: 긴 스트림에서는 질문 전에 visual token 일부만 저장해야 하는데, 이전 프레임과의 차이로 고르면 예상 가능한 큰 변화와 예상 밖의 작은 세부를 구분하지 못함
- **해결 방식**: 고정된 V-JEPA 2의 예측 오차(surprisal score)로 구간을 자르고 저장할 visual token을 고름. 답할 때는 같은 Video-LLM이 후보 구간마다 근거를 판정해 최대 4개만 넣음
- **Result**: OVO-Bench Overall 78.9% (Qwen3.8-27B, 1 fps 전체 입력 73.2%), 답변 입력 visual token 80% 넘게 감소. 질문당 응답 시간은 0.49초 → 3.20초
