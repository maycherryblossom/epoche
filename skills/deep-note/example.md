---
type: "paper"
arxiv: "2512.10942"
title: "VL-JEPA: Joint Embedding Predictive Architecture for Vision-language"
published: "2025-12-11"
venue: "arXiv"
venue_verified: false
license: "CC BY 4.0"
url: "https://arxiv.org/abs/2512.10942"
topic: "Proactive Video Assistant"
themes: []
status: "done"
rating:
tags: ["paper"]
---
<!-- 예시 노트: 원문 인용(> [!quote]) 블록은 저작권 때문에 뺐다. 실제 노트에는 해설 문단마다 들어간다(6장). 그림 파일은 저장소에 없다. -->

# VL-JEPA
### 정답 텍스트를 토큰 단위로 생성하지 않고 임베딩으로 예측하는 vision–language 모델

**Delong Chen et al. · arXiv 2512.10942v2 (2026-02)**
[원문 PDF](https://arxiv.org/pdf/2512.10942v2) · [HTML](https://arxiv.org/html/2512.10942v2)
데이터셋: [[Action100M]] · [[EgoExo4D]] · [[EPIC-KITCHENS-100]] · [[COIN]] · [[CrossTask]] · [[YouCook2]] · [[데이터셋 목록|전체 목록]]

> [!abstract] 요약
> 일반적인 VLM은 영상과 질문을 입력받아 정답 문장을 토큰 단위로 생성하도록 학습한다. VL-JEPA는 정답 문장을 텍스트 인코더로 임베딩한 뒤, 영상과 질문으로부터 그 임베딩을 한 번의 forward pass로 예측하도록 학습한다. 텍스트가 필요할 때만 별도의 경량 디코더로 임베딩을 문장으로 변환한다. 같은 조건에서 비교하면 토큰 예측보다 학습 효율이 높고, 영상 스트림을 처리하면서 의미가 바뀐 시점에만 텍스트를 생성하는 selective decoding이 가능하다.

**Key Questions**
1. 토큰 대신 임베딩을 예측하면 학습이 쉬워지는 이유는 무엇인가?
2. 하나의 모델로 분류, 검색, VQA, 캡션을 어떻게 모두 수행하는가?
3. Selective decoding은 무엇을 절감하며, 아직 검증되지 않은 부분은 무엇인가?

---

## 1. 문제 정의: 토큰 생성형 VLM의 두 가지 비효율

### 1.1 의미가 같은 다양한 표현을 모두 학습해야 함

"이 스위치를 내리면 어떻게 돼?"라는 질문에 다음 두 답은 모두 정답이다.

- "the lamp is turned off" (등이 꺼진다)
- "room will go dark" (방이 어두워진다)

토큰 생성 모델에게 두 답은 겹치는 토큰이 없는 서로 다른 정답이며, one-hot 토큰 공간에서 거의 직교한다. 모델은 의미뿐 아니라 단어 선택, 문체, 표현 방식처럼 정답 여부와 무관한 표면적 차이까지 확률 분포로 모델링해야 하고, 학습 연산의 상당 부분이 여기에 쓰인다.

```mermaid
flowchart LR
    subgraph TOK ["토큰 공간: 두 정답 간 거리가 멀다"]
        direction TB
        T1["the · lamp · is · turned · off"]
        T2["room · will · go · dark"]
    end
    subgraph EMB ["임베딩 공간: 두 정답 간 거리가 가깝다"]
        direction TB
        E1(("등이 꺼짐"))
        E2(("방이 어두워짐"))
        E1 --- E2
    end
    TOK -- "텍스트 인코더로 변환" --> EMB
```

임베딩 공간에서는 두 정답이 가까운 위치에 놓인다. 모델은 여러 개로 흩어진 정답 모드(mode) 대신 하나로 모인 정답 영역을 예측하면 된다. 저자들은 이를 타깃 분포가 단순해진다고 표현한다.

이는 설계 동기이자 가설이다. "왼쪽 나사"와 "오른쪽 나사"처럼 미세하지만 중요한 차이가 임베딩 공간에서 지나치게 가까워지면 오히려 불리할 수 있으며, 이는 실험으로 확인해야 할 문제다.

### 1.2 스트리밍 입력에서 매 시점 문장을 끝까지 생성해야 함

스마트글라스 비서처럼 실시간 영상을 다루려면 새로운 사건이 발생했을 때만 출력하는 sparse하고 selective한 출력이 필요하다. 그러나 토큰 생성 모델은 문장을 끝까지 생성해야 그 의미를 알 수 있다. 현재 장면이 1초 전과 같은 의미인지 판단하려면 먼저 문장을 생성해야 한다.

VL-JEPA는 매 시점 의미 임베딩을 한 번의 forward pass로 출력한다. 임베딩이 크게 바뀐 시점에만 디코더를 실행하면 된다.

### 1.3 관련 접근과의 비교

| 접근 | 학습 신호 | 한계 |
|---|---|---|
| CLIP 계열 | 이미지와 캡션의 전역 벡터 간 contrastive learning | 질문에 따라 답이 달라지는 VQA나 문장 생성에는 추가 구조가 필요 |
| 토큰 생성 VLM (LLaVA 등) | next-token cross-entropy | §1.1–1.2의 두 가지 비효율 |
| I-JEPA / V-JEPA | 보이는 영역으로 가려진 영역의 시각 표현 예측 | 언어와의 정렬은 다루지 않음 |
| **VL-JEPA** | 영상 + 질문으로 정답 텍스트의 임베딩 예측 | 이 노트의 주제 |

---

## 2. 구조

학습 데이터는 $(X_V, X_Q, Y)$ 삼중쌍이다. $X_V$는 이미지 또는 영상, $X_Q$는 질문(프롬프트), $Y$는 정답 텍스트다.

$$
\underbrace{S_V = E_X(X_V)}_{\text{영상 → 시각 토큰}}
\qquad
\underbrace{\hat S_Y = P(S_V, X_Q)}_{\text{영상+질문 → 정답 임베딩 예측}}
\qquad
\underbrace{S_Y = E_Y(Y)}_{\text{정답 텍스트 → 정답 임베딩}}
\qquad
\underbrace{\hat Y = D_Y(\hat S_Y)}_{\text{필요 시 텍스트로 디코딩}}
$$

![Fig. 2 · VL-JEPA 구조와 활용](figures/03-vl-jepa/fig-02.webp)

*Fig. 2 · 왼쪽: 학습 구조. 손실은 예측 임베딩 $\hat S_Y$와 정답 임베딩 $S_Y$ 사이에서만 계산된다. 오른쪽: 같은 모델로 생성(selective decoding), 분류·VQA(후보 비교), 검색을 수행하는 방법. [원문 p. 3](https://arxiv.org/pdf/2512.10942v2#page=3)*

| 구성 요소 | 역할 | 구현 |
|---|---|---|
| **X-Encoder** $E_X$ | 영상을 시각 토큰 시퀀스로 압축 | V-JEPA 2 ViT-L (304M), 256×256, 프레임 균등 샘플링. 기본 설정에서 frozen. 이미지는 프레임을 복제해 영상 형태로 입력 |
| **Predictor** $P$ | 시각 토큰과 질문 토큰을 함께 입력받아 정답 임베딩 예측 | Llama-3.2-1B의 마지막 8개 층으로 초기화 (학습 파라미터 490M). causal mask를 제거해 bidirectional attention 사용. 질문 최대 512토큰. PAD가 아닌 출력 토큰을 평균한 뒤 projection |
| **Y-Encoder** $E_Y$ | 정답 텍스트를 임베딩으로 변환 | EmbeddingGemma-300M으로 초기화, 최대 512토큰. learning rate를 0.05배로 낮춤 |
| **Y-Decoder** $D_Y$ | 예측 임베딩을 텍스트로 변환 | 메인 학습에 참여하지 않으며, 추론 시 필요할 때만 사용 |

Predictor와 Y-Encoder의 출력은 각각 linear head를 거쳐 1,536차원 공통 임베딩 공간으로 투영되며, 손실은 이 공간에서 계산한다.

**Y-Encoder의 learning rate를 0.05배로 낮추는 이유.** 학습 초기에는 Predictor의 예측 정확도가 낮다. 이때 Y-Encoder가 크게 갱신되면 사전학습된 텍스트 임베딩 공간이 부정확한 예측 쪽으로 끌려가 품질이 떨어진다. 0.05배로 낮추면 텍스트 임베딩 공간을 대체로 유지하면서 점진적으로 정렬할 수 있다. 반대로 learning rate를 0으로 두어 완전히 고정하면 분류/검색이 27.3/30.2에서 20.0/25.9로 떨어진다 (Table 7b). 즉 Y-Encoder도 어느 정도는 학습되어야 한다.

---

## 3. 손실 함수

### 3.1 Representation collapse

가장 단순한 손실은 $\lVert \hat S_Y - S_Y \rVert^2$를 최소화하는 것이다. 그러나 Predictor와 Y-Encoder를 모두 학습하면, 두 모듈이 모든 입력을 같은 벡터 하나로 보내 손실을 0으로 만드는 자명해(trivial solution)가 존재한다. 이 경우 표현은 입력을 구별하지 못한다.

따라서 JEPA 계열은 다음 두 요소를 함께 사용한다.
1. 임베딩 공간에서의 예측 오차
2. collapse 방지 장치 (정규화 항, EMA로 갱신하는 타깃 인코더, 또는 고정된 타깃 인코더)

V-JEPA 2는 EMA와 stop-gradient로 collapse를 방지한다. VL-JEPA는 vision–language 분야에서 검증된 InfoNCE를 사용한다.

### 3.2 Bidirectional InfoNCE

배치 크기 $B$, 정규화된 예측 임베딩 $\hat z_i$와 정답 임베딩 $z_i$, 온도 $\tau$에 대해 $l_{ij} = \hat z_i^\top z_j / \tau$라 하면

$$
\mathcal L = -\frac{1}{2B}\sum_{i=1}^{B}\left[
\underbrace{\log\frac{e^{l_{ii}}}{\sum_j e^{l_{ij}}}}_{\text{예측 } i \text{가 배치 내 정답 중 자신의 짝을 찾는 항}}
+
\underbrace{\log\frac{e^{l_{ii}}}{\sum_j e^{l_{ji}}}}_{\text{정답 } i \text{가 배치 내 예측 중 자신의 짝을 찾는 항}}
\right]
$$

원문에는 이 식이 명시되어 있지 않고 bidirectional InfoNCE를 사용한다고만 기술되어 있다. 위 식은 CLIP 방식의 표준형으로 옮긴 것이다.

배치 안에서 $B \times B$ 유사도 행렬을 만들고, 대각 원소(짝이 맞는 쌍)는 크게, 나머지 원소는 작게 만든다. Wang & Isola(2020)에 따르면 이 손실은 두 항으로 분해된다.
- **Alignment**: 짝이 맞는 쌍을 가깝게 만든다. 예측 오차를 줄이는 역할이다.
- **Uniformity**: 배치 안의 임베딩을 서로 멀리 분산시킨다. collapse를 방지하는 역할이다.

모든 입력을 한 점으로 보내면 대각 원소와 나머지 원소가 구별되지 않아 InfoNCE 값이 커진다. 따라서 별도 장치 없이 collapse가 방지된다.

실험에서도 차이가 크다. 텍스트 인코더를 고정한 조건에서 InfoNCE 대신 cosine distance, L1, L2를 사용하면 분류/검색 성능이 크게 떨어진다 (InfoNCE 23.3/30.3 → cosine 16.5/20.2, L2 13.5/11.7). 다만 VQA는 cosine이 더 높아(46.6 vs 44.3), 모든 과제에서 InfoNCE가 우세한 것은 아니다 (Table 7c).

---

## 4. 하나의 모델로 네 가지 과제 수행

같은 예측 임베딩 $\hat S_Y$를 어떻게 사용하느냐에 따라 수행하는 과제가 달라진다.

```mermaid
flowchart TD
    V["영상"] --> X["X-Encoder<br/>V-JEPA 2"]
    X --> P["Predictor"]
    Q["질문 / 프롬프트"] --> P
    P --> S["예측 임베딩 Ŝ_Y"]

    S --> C1{"과제"}
    C1 -- "분류 / 선택형 VQA" --> A1["후보 라벨·답을 Y-Encoder로 임베딩<br/>→ Ŝ_Y와 가장 가까운 후보 선택"]
    C1 -- "텍스트→영상 검색" --> A2["후보 영상마다 Ŝ_Y 계산<br/>→ 검색 문장 임베딩과의 유사도 순으로 정렬"]
    C1 -- "캡션 / 자유 답변" --> A3["Y-Decoder로 문장 생성"]
    C1 -- "실시간 스트림" --> A4["임베딩을 연속 계산하고<br/>의미가 바뀐 시점에만 디코딩"]
```

분류, 검색, 선택형 VQA는 디코더 없이 임베딩 비교만으로 수행된다. CLIP은 텍스트를 생성할 수 없고 토큰 생성 VLM은 검색에 직접 쓰기 어려운 반면, VL-JEPA는 하나의 구조로 두 가지를 모두 지원한다 (Table 8).

---

## 5. 학습 절차

| 단계 | 목적 | 데이터 | 설정 | 결과 모델 |
|---|---|---|---|---|
| **① 사전학습 (질문 없음)** | 영상–언어 정렬 | 이미지: DataComp, YFCC-100M (1프레임, 배치 24K, 100K 스텝 → 20억 샘플, ImageNet zero-shot 61.6%) <br/> 영상: [Action100M](02-action100m.md) (8프레임 60K 스텝 → 32프레임 10K 스텝) | 고정 lr 5e-5. H200 8장 × 24노드, 약 4주 | **VL-JEPA BASE** |
| **② SFT (질문 포함)** | VQA 능력 추가, 정렬 유지 | PLM 데이터 혼합: VQA 2,500만, 캡션 280만, 분류 180만 + catastrophic forgetting 방지를 위한 사전학습 데이터 일부 | 배치 3,072, 83K 스텝 (약 2.5일), cosine lr | **VL-JEPA SFT** |

- 사전학습의 단계별 세부 설정(32프레임 단계에서 인코더 학습을 시작하고 lr을 1e-5로 낮추는 것 등)은 Action100M 논문 Table 2에 정리되어 있다.
- SFT 데이터에는 평가 벤치마크와 같은 도메인의 사람 라벨이 다수 포함되어 있다. 따라서 SFT 모델의 결과는 zero-shot이 아니며, zero-shot 비교에는 BASE 결과만 사용해야 한다.
- Table 1의 누적 학습 샘플 수는 BASE 33억, SFT 36억이다.

---

## 6. 결과

### 6.1 분류와 검색 (Table 1)

| 모델 | 학습 샘플 | 분류 평균 (8개) ↑ | 검색 평균 (8개) ↑ |
|---|---:|---:|---:|
| CLIP ViT-L | 128억 | 30.7 | 35.3 |
| SigLIP2 ViT-g | 400억 | 39.8 | 47.5 |
| PE-Core ViT-G | 860억 | 44.7 | 58.1 |
| **VL-JEPA BASE** (zero-shot) | 33억 | **52.5** | **63.7** |
| VL-JEPA SFT (in-domain 데이터 포함) | 36억 | 75.4 | 63.8 |
| 이전 SoTA (전문 모델 포함) | – | 77.5 | 62.8 |

생략: 데이터셋별 분류 8열·검색 8열 (원문 Table 1). 데이터셋별 경향은 아래 문단에 적었다.

- BASE는 훨씬 적은 학습 샘플로 zero-shot 평균에서 앞선다. 데이터셋별 경향(움직임·단계 인식에서 강하고 Kinetics-400 같은 장면 분류에서는 PE가 강함)은 [Action100M 노트 §7.3](02-action100m.md)과 같다.
- SFT는 단일 범용 모델로 데이터셋별 전문 모델의 SoTA(77.5)에 근접한다.

### 6.2 VQA (Table 2, SFT 모델)

후보 답을 Y-Encoder로 임베딩하고 가장 가까운 것을 선택하는 선택형 VQA다. 지식이나 추론보다 시각 인식 능력을 평가하는 벤치마크로 구성했다.

| 벤치마크 | 평가 능력 | VL-JEPA SFT (1.6B) 정확도 ↑ | 비교 모델 |
|---|---|---:|---|
| GQA | compositional visual reasoning | 61.5 | Qwen-VL-7B 59.3, LLaVA-1.5-7B 62.0 |
| TallyQA | 복잡한 개수 세기 | 69.9 | InstructBLIP-13B 68.0, PaliGemma-3B 76.8 |
| POPE | 물체 hallucination | 85.7 | LLaVA-1.5-7B 85.9 |
| POPEv2 | 물체 hallucination | 86.3 | Qwen2-VL-7B 87.0 |

훨씬 작고 단순한 구조로 기존 VLM과 비슷한 수준의 성능을 보이지만, 최고 성능은 아니다.

### 6.3 상태 변화 이해: WorldPrediction-WM (Table 3)

시작 상태와 종료 상태 이미지 두 장이 주어졌을 때, 그 사이에 일어난 행동을 설명하는 영상 4개 중 하나를 선택하는 과제다.

| 모델 | 정확도 ↑ |
|---|---:|
| Qwen2.5-VL-72B | 57.0 |
| GPT-4o / Claude-3.5 / Gemini-2 (72B 모델의 캡션을 입력받는 방식) | 52.0 / 53.3 / 55.6 |
| **VL-JEPA BASE / SFT (1.6B)** | **63.9 / 65.7** |

두 상태가 주어졌을 때 원인이 된 행동을 찾는 inverse dynamics 문제다. 행동이 주어졌을 때 다음 상태를 예측하는 forward dynamics와는 다르다 ([V-JEPA 2 노트](04-v-jepa-2.md)의 V-JEPA 2-AC가 forward dynamics에 해당한다).

### 6.4 행동 예측 (Tables 4–5, fine-tuning)

**[[EPIC-KITCHENS-100]] action anticipation** (Recall@5, $t$초 후에 시작될 행동 예측)

| 모델 | 1초 ↑ | 2초 ↑ | 4초 ↑ | 10초 ↑ |
|---|---:|---:|---:|---:|
| V-JEPA 2 ViT-g/384 | **39.7** | **28.6** | 19.3 | 8.2 |
| V-JEPA 2 ViT-L/256 | 32.7 | 23.4 | 15.9 | 7.1 |
| VL-JEPA ViT-L/256 | 34.2 | 26.0 | **19.4** | **11.7** |

같은 크기의 인코더(ViT-L/256)끼리 비교하면 모든 예측 간격에서 VL-JEPA가 높고, 예측 간격이 길수록 차이가 커진다 (10초: 7.1 → 11.7). 정답을 행동 텍스트의 의미 임베딩으로 학습했기 때문에, 불확실성이 큰 먼 미래에서 정확한 라벨 대신 의미가 비슷한 행동을 맞히는 데 유리했을 가능성이 있다.

**[[COIN]] next-step 예측:** VL-JEPA 56.2 > ProVideLLM 53.6 > VideoLLM-MoD 49.7 > VideoLLM-online 49.1. 비교 모델은 모두 8B 이상의 생성 모델이다.

---

## 7. Controlled comparison: 토큰 예측 vs 임베딩 예측 (§4.5, Fig. 3)

앞의 결과들은 모델 크기와 데이터가 서로 다른 비교이므로, 임베딩 예측이 토큰 예측보다 낫다는 주장의 직접적 근거가 되지 못한다. 이 실험은 다른 조건을 고정하고 학습 목표만 바꿔 이 주장을 검증한다.

### 7.1 실험 조건

| 공통 조건 | 값 |
|---|---|
| 시각 인코더 | Perception Encoder ViT-L/14 (frozen), 336px, 타일링 없음, 16프레임 |
| 데이터·배치·스케줄 | 동일 (배치 128) |

| 차이 | VLM | VL-JEPA |
|---|---|---|
| 학습 목표 | next-token cross-entropy | 정답 임베딩 예측 |
| 언어 모듈 | Llama-3.2-1B 전체 (16층) | Llama-3.2-1B의 8–16층 (0.5B) |

이 실험의 시각 인코더는 본 모델의 V-JEPA 2가 아니라 Perception Encoder이며, 두 방법이 같은 인코더를 사용한다.

평가 항목은 두 가지다.
- **캡션** ([[YouCook2]], MSR-VTT, PVD-Bench 평균 CIDEr): VL-JEPA는 예측 임베딩을 디코딩하고, VLM은 직접 생성한다.
- **분류** ([[CrossTask]]-Step, CrossTask-Task, [[EgoExo4D]] 평균 Top-5): VL-JEPA는 cosine distance, VLM은 perplexity가 가장 낮은 후보를 선택한다.

### 7.2 결과

![Fig. 3 · 임베딩 예측 vs 토큰 예측](figures/03-vl-jepa/fig-03.webp)

*Fig. 3 · 왼쪽 두 그래프: 학습 샘플 수에 따른 zero-shot 캡션(CIDEr)과 분류(Top-5) 성능. 오른쪽: 학습 파라미터 수와 추론 시간. [원문 p. 7](https://arxiv.org/pdf/2512.10942v2#page=7)*

| 학습 샘플 | 캡션 CIDEr ↑ (VL-JEPA / VLM) | 분류 Top-5 ↑ (VL-JEPA / VLM) |
|---|---|---|
| 50만 | 1.23 / 1.35 | 14.9 / 14.0 |
| 500만 | 14.7 / – | 35.3 / – |
| 1,500만 | **14.8 / 7.1** (본문 수치) | **41.0 / 27.2** |

- 초기 성능은 비슷하지만 VL-JEPA의 성능이 더 빠르게 상승하며, 학습 파라미터 수는 절반이다.
- 분류에서는 차이가 끝까지 유지된다 (41.0 vs 27.2).

> [!warning] 본문과 그림의 수치 불일치
> 본문은 1,500만 샘플에서 캡션 CIDEr를 14.8 / 7.1로 기재하지만, Fig. 3에서 15M 지점은 VL-JEPA 약 19, VLM 약 9로 읽힌다. 본문의 14.8은 그래프의 5M 지점 값과 비슷하다. 어느 쪽이든 VL-JEPA가 약 2배 앞선다는 결론은 같지만, 수치를 인용할 때는 출처를 구분해야 한다.

### 7.3 추론 시간: 디코딩 생략 가능성

Fig. 3 오른쪽 그래프의 측정 조건은 64프레임을 미리 메모리에 올리고 같은 프롬프트로 100회 디코딩한 평균이다.

| 구간 (지연 ↓) | VLM | VL-JEPA |
|---|---:|---:|
| 질문 임베딩 | – | 16 ms |
| 인코더 + (LLM 또는 Predictor) | 330 ms | 126 ms |
| 텍스트 디코딩 | (위에 포함) | 203 ms |
| **문장까지 생성할 때 합계** | **330 ms** | **약 345 ms** |
| **임베딩만 필요할 때 (분류·검색·변화 감지)** | 불가능 | **약 142 ms** |

문장까지 생성하는 경우 두 모델의 지연 시간은 비슷하다. VL-JEPA의 이점은 디코딩 속도가 아니라, 디코딩이 필요 없는 호출을 분리할 수 있다는 데 있다. 이 성질이 다음 절의 selective decoding으로 이어진다.

---

## 8. Selective decoding (§4.6, Fig. 4)

### 8.1 방법

영상 스트림의 매 시점에서 예측 임베딩을 계산하면 임베딩 시퀀스(embedding stream)가 만들어진다. 같은 행동이 이어지는 동안 임베딩은 비슷하게 유지되고, 행동이 바뀌면 임베딩도 바뀐다. 따라서 의미가 일정한 구간마다 한 번씩만 디코딩하면 된다.

```mermaid
flowchart LR
    S["영상 스트림"] --> E["매 시점 예측 임베딩<br/>(디코딩 없이 연속 계산)"]
    E --> W["시간상 인접 구간만 병합하는 Ward 군집<br/>→ 의미가 일정한 N개 구간"]
    W --> M["각 구간의 중앙 시점 선택<br/>(해당 시점 임베딩 또는 구간 평균 임베딩)"]
    M --> D["Y-Decoder로 N회만 문장 생성"]
```

여기서 사용하는 Ward 군집은 [Action100M](02-action100m.md)에서 영상 구간을 분할할 때 사용한 방법과 같다. 차이는 군집 대상이 시각 특징이 아니라 예측된 정답 임베딩이라는 점이다.

### 8.2 평가 방법

- **데이터:** [[EgoExo4D]] 절차 활동 validation set 218개 영상 (평균 6분, 영상당 약 143개 atomic action 주석)
- **채점:** 정답 주석 $(t_i, y_i)$마다 시간상 가장 가까운 디코딩 결과 $(\hat t_j, \hat y_j)$를 짝지어 CIDEr를 계산하고 평균한다.

$$
j^\star(i) = \arg\min_j |t_i - \hat t_j|, \qquad
\text{Score} = \frac{1}{T}\sum_{i=1}^{T}\text{CIDEr}\big(y_i,\ \hat y_{j^\star(i)}\big)
$$

- **비교 대상:** 일정 간격으로 디코딩하는 uniform decoding (일반 스트리밍 VLM의 방식)
- 평균 디코딩 빈도를 2.0Hz(0.5초 간격)부터 0.01Hz(100초 간격)까지 바꿔 가며 비교한다.

### 8.3 결과

![Fig. 4 · Selective decoding](figures/03-vl-jepa/fig-04.webp)

*Fig. 4 · 왼쪽: 임베딩 시퀀스에서 선택한 시점(D)에서만 디코딩하고, 각 정답 주석을 시간상 가장 가까운 디코딩 결과와 짝짓는다. 오른쪽: 디코딩 간격(가로축)에 따른 평균 CIDEr. 파란 선(selective)이 빨간 선(uniform)보다 항상 위에 있다. [원문 p. 8](https://arxiv.org/pdf/2512.10942v2#page=8)*

- 모든 디코딩 빈도에서 selective decoding이 uniform decoding보다 성능이 높다 (Pareto 우위).
- selective decoding 0.35Hz(약 2.85초 간격)가 uniform decoding 1Hz와 같은 성능을 보인다. 즉 디코딩 횟수가 약 2.85배 줄어든다.
- 구간 평균 임베딩을 디코딩하면 두 방식 모두 점수가 오른다. 임베딩의 노이즈가 평균으로 줄어들기 때문이다.

### 8.4 검증 범위

| 검증된 내용 | 검증되지 않은 내용 |
|---|---|
| 같은 품질을 더 적은 디코딩 횟수로 얻을 수 있다 | 실시간(causal) 조건에서 의미 변화 시점을 감지할 수 있는지. 이 실험은 영상 전체의 임베딩 시퀀스를 본 뒤 군집하므로 미래 정보를 사용한다. |
| | 정답과 짝지어진 디코딩 결과가 정답 시점 이후일 수 있으며, 감지 지연은 측정되지 않았다. |
| | 실제 기기에서의 end-to-end 지연 시간 |
| | 개입 여부 판단의 정확도. 의미가 바뀌었다고 해서 항상 개입이 필요한 것은 아니다. |

**PWR과의 관계.** [PWR](01-plan-watch-recover.md)은 사용자의 목표, 현재 단계, 완료 cue를 기준으로 개입 시점을 판단하는 반면, VL-JEPA의 selective decoding은 의미 변화 여부만 본다. 두 방법을 결합한다면 VL-JEPA 임베딩의 변화를 저비용 1차 트리거로 사용하고, 변화가 감지된 시점에만 PWR 방식의 plan state 기반 판단을 실행하는 구조를 고려할 수 있다. 이 경우 놓친 개입, 불필요한 개입, 감지 지연, 디코더 호출 수를 각각 측정해야 한다. (원문에 없는 노트 작성자의 제안이다.)

---

## 9. 추가 분석

### 9.1 텍스트 인코더의 품질 (Table 6)

텍스트만 입력해, 의미가 같은 문장(positive)이 미세하게 다른 문장(hard negative)보다 더 가깝게 임베딩되는지 평가한다. 속성, 물체, 관계를 바꾸거나 맞바꾼 문장을 구별해야 한다.

| 모델 | SugarCrepe++ 평균 ↑ | VISLA 평균 ↑ |
|---|---:|---:|
| CLIP ViT-L | 44.5 | 34.5 |
| SigLIP2 ViT-g | 56.5 | 40.4 |
| PE-Core ViT-G | 58.6 | 38.3 |
| **VL-JEPA BASE** | **63.9** | **42.9** |
| VL-JEPA SFT | 58.4 | 39.5 |

VL-JEPA BASE의 Y-Encoder가 미세한 의미 차이를 가장 잘 구별하며, 특히 물체 교환(swap object) 항목에서 차이가 크다 (42.0 vs PE 26.5). SFT 이후에는 오히려 점수가 낮아진다.

### 9.2 Ablation (Table 7, 짧은 학습 설정: 10K 스텝, 배치 512)

| 실험 | 결과 (분류 / 검색 / VQA) | 해석 |
|---|---|---|
| (a) 캡션 사전학습 제거 | 49.0/47.5/46.1 → 27.3/30.2/42.5 | 사전학습은 분류·검색에 결정적이며 VQA에는 영향이 작다 |
| (b) Y-Encoder lr 배율 | 0.05가 최적. 1.0이면 23.7/28.8/40.7, 0이면 20.0/25.9/41.4 | 배율이 너무 크거나 완전히 고정하면 모두 성능이 낮다 (§2 참고) |
| (c) 손실 함수 (텍스트 인코더 고정) | InfoNCE 23.3/30.3/44.3 vs cosine 16.5/20.2/**46.6** vs L2 13.5/11.7/43.7 | 분류·검색은 InfoNCE가 크게 앞서고, VQA는 cosine이 약간 높다 |
| (d) Predictor 구성 | bidirectional attention 제거 시 VQA 42.5 → 40.6. Llama 초기화 없이도 분류 성능은 비슷(28.1) | bidirectional attention은 VQA에 중요하다 |
| (e) Y-Encoder 교체 | 큰 텍스트 인코더(Qwen3-Emb-8B, PE-Core)는 분류·검색 ↑, VQA는 대부분 ↓ | 텍스트 임베딩 공간의 선택에 따라 과제별 순위가 달라진다 |

(a)의 수치는 짧은 ablation 설정의 결과이므로 Table 1·2의 본 결과와 직접 비교할 수 없다.

---

## 10. 한계와 검토 사항

| 한계 | 설명 |
|---|---|
| 언어 능력의 범위 | 답을 하나의 임베딩으로 압축하면 길고 복잡한 조건이 희석될 수 있다. 저자들도 결론에서 추론, 도구 사용, 에이전트 행동처럼 토큰 생성 VLM이 강점을 보이는 영역은 평가하지 않았으며, VLM을 전면 대체한다고 주장하지 않는다고 밝힌다. |
| Controlled comparison의 범위 | 임베딩 예측의 우위는 1B 규모, Perception Encoder, 캡션·분류 과제에서 확인되었다. 더 큰 규모나 다른 과제로의 일반화는 검증되지 않았다. |
| Selective decoding의 오프라인 평가 | §8.4 참고. 실시간 비서에 적용하려면 causal한 변화 감지와 지연 시간 측정이 필요하다. |
| 수치 불일치 | Fig. 3 캡션 CIDEr의 본문 값과 그래프 값 (§7.2). |

**JEPA 계열 모델의 입력과 예측 대상**

| 모델 | 입력 | 예측 대상 |
|---|---|---|
| V-JEPA 2 | 영상의 보이는 영역 | 가려진 영역의 영상 특징 |
| V-JEPA 2-AC | 현재 영상 특징 + 로봇 행동 | 다음 시점의 영상 특징 |
| VL-JEPA | 영상 + 질문 | 정답 텍스트의 임베딩 |

---

## 11. 관련 연구

```mermaid
flowchart LR
    JEPA["JEPA 제안<br/>LeCun 2022"] --> IJ["I-JEPA"] --> VJ1["V-JEPA"] --> VJ2["V-JEPA 2"]
    VJ2 -- "X-Encoder" --> VL["VL-JEPA"]
    CLIP["CLIP / InfoNCE"] -- "손실 함수" --> VL
    A100["Action100M"] -- "사전학습 데이터" --> VL
    VL -. "selective decoding과<br/>개입 시점 판단 문제" .-> PWR["PWR"]
```

- **JEPA / I-JEPA / V-JEPA**: 문맥으로부터 다른 영역의 임베딩을 예측한다는 아이디어와 이미지·영상에서의 실증. [LeCun 2022](https://openreview.net/pdf/315d43ba26f55357a84cec9a7ed15a6610094f79.pdf) · [I-JEPA](https://arxiv.org/abs/2301.08243) · [V-JEPA](https://arxiv.org/abs/2404.08471)
- **V-JEPA 2**: VL-JEPA의 시각 인코더. → [V-JEPA 2 노트](04-v-jepa-2.md)
- **Action100M**: VL-JEPA BASE의 영상 사전학습 데이터. → [Action100M 노트](02-action100m.md)
- **CPC (InfoNCE), CLIP (bidirectional contrastive learning)**: [CPC](https://arxiv.org/abs/1807.03748) · [CLIP](https://arxiv.org/abs/2103.00020)
- **Alignment and uniformity** (Wang & Isola 2020): InfoNCE가 collapse를 방지하는 원리. [논문](https://arxiv.org/abs/2005.10242)
- **WorldPrediction**: §6.3의 벤치마크. [논문](https://arxiv.org/abs/2506.04363)
- **CIDEr**: 정답 캡션과의 TF-IDF 가중 n-gram 유사도. [논문](https://arxiv.org/abs/1411.5726)

---

## 부록: 그림·표 목록

| 그림 | 주요 내용 |
|---|---|
| Fig. 1 (p. 1) | 네 구성 요소와 손실 계산 위치 |
| Fig. 2 (p. 3) | 하나의 모델로 생성·분류·VQA·검색을 수행하는 경로 |
| Fig. 3 (p. 7) | controlled comparison의 학습 곡선, 파라미터 수, 추론 시간 구성 |
| Fig. 4 (p. 8) | selective decoding의 정렬 방식과 Pareto 곡선 |

![Fig. 1 · VL-JEPA 구조](figures/03-vl-jepa/fig-01.webp)

*Fig. 1 · X-Encoder, Predictor, Y-Encoder, Y-Decoder. 학습 손실은 $\hat S_Y$와 $S_Y$ 사이에서만 계산된다. [원문 p. 1](https://arxiv.org/pdf/2512.10942v2#page=1)*
