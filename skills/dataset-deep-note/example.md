---
type: "dataset"
aliases: ["HTC"]
tags: ["dataset"]
---
<!-- 예시 노트: 원문 인용(> [!quote]) 블록은 저작권 때문에 뺐다. 실제 노트에는 해설 문단마다 들어간다. 그림 파일은 저장소에 없다. "직접 확인" 수치는 작성 시점의 공개 CSV 기준이다. -->

# HowToChange
### HowTo100M 요리 영상에서 물체 상태 변화의 initial·transitioning·end 구간을 찾는 open-world 벤치마크

**Zihui Xue · Kumar Ashutosh · Kristen Grauman · UT Austin, FAIR Meta · 구축 논문 [[01-vidosc|VidOSC]] · CVPR 2024 (arXiv 2312.11782v2, 2024-04, cs.CV)** ([DOI 10.1109/CVPR52733.2024.01750](https://doi.org/10.1109/CVPR52733.2024.01750))
[원문 PDF](https://arxiv.org/pdf/2312.11782v2) · [arXiv](https://arxiv.org/abs/2312.11782) · [GitHub facebookresearch/VidOSC](https://github.com/facebookresearch/VidOSC) · [프로젝트 페이지](https://vision.cs.utexas.edu/projects/VidOSC/)
데이터셋: [[HowTo100M]] (원천) · [[ChangeIt]] (비교) · [[WhereToChange]] (파생) · [[OSCBench]] (파생) · [[데이터셋 목록|전체 목록]]

> [!abstract] 요약
> 기존 영상 object state change(OSC) 데이터셋은 state transition 하나에 물체 1~2개만 묶여 있어, 학습에 없던 물체로 일반화하는지 잴 수 없었다. HowToChange는 HowTo100M 요리 영상의 ASR 자막을 LLAMA2로 읽어 20개 state transition × 134개 물체 = 409개 OSC를 모으고, 물체 빈도 하위 25%를 novel로 떼어 open-world 평가를 만든다. 학습 세트는 사람 라벨 없이 40초 clip 목록만 있고(논문 36,075개, 공개 CSV 34,550행), 평가 세트 5,423~5,424개 clip에는 주석자 30명이 세 상태의 시간 구간을 표시했다. 공개 CSV를 직접 세면 평가 clip의 31.0%에는 end 구간이 없고, end 구간의 57%는 clip 끝 2초 안까지 이어져 end 구간의 끝 시각은 clip 경계에 가깝다. 자르기 계열(chopping, slicing, mincing)은 평가 세트의 28.3%를 차지하며, 학습 CSV와 평가 CSV에 같은 clip·같은 OSC가 484개 겹친다.

*그림·표 번호와 쪽은 arXiv v2 PDF(본문 1–8쪽, 보충 자료 12–21쪽) 기준이다. "직접 확인" 수치는 2026-12-12에 GitHub `main` 브랜치의 `data_files/` CSV 세 개를 내려받아 센 값이다.*

**Key Questions**
1. 학습 세트에 사람 라벨이 없다면, 평가 세트의 사람 구간은 어떤 규칙으로 만들어졌고 공개 CSV에서 어떤 분포를 보이는가?
2. 논문 수치(36,075 / 5,424)와 공개 CSV 행 수(34,550 / 5,423)는 왜 다르며, 어느 쪽을 기준으로 써야 하는가?
3. 자르기 계열 transition은 몇 개 OSC와 clip을 차지하고, end 구간 시작 시각을 "자르기 완료" 라벨로 쓸 수 있는가?
4. (initial frame, OSC text, end frame) triple로 world model을 평가하려면 몇 개 clip을 쓸 수 있고, 무엇을 걸러야 하는가?

---

## 1. 데이터셋 정의: 세 상태 구간과 open-world 분할 (§3.1, §4)

### 1.1 기본 정보

| 항목 | 내용 |
|---|---|
| 구축 논문 | [[01-vidosc\|VidOSC]] · Xue et al., CVPR 2024 |
| 유형 | 3인칭 요리 튜토리얼 클립 + 상태 구간 주석 |
| 시점·도메인 | 3인칭 YouTube 요리 튜토리얼(편집된 영상), 연출 없음. 1인칭 영상 없음 |
| 규모 | state transition 20개 × 물체 134개 = OSC 409개 (known 318, novel 91). 학습 pseudo label 영상 36,075개(평균 41.2초), 평가 사람 주석 영상 5,424개 (본문 기준. 보충 자료는 36,076 / 5,423). 공개 CSV 행 수는 학습 34,550, 평가 5,423 (§4) |
| 주석 | OSC별 `initial_state` / `transitioning_state` / `end_state` 시간 구간 목록, `is_novel_osc` |
| 수집 방식 | HowTo100M Food & Entertaining 영상의 ASR을 LLAMA2로 처리해 OSC 후보를 찾고 ±20초 클립을 자름. 평가 세트는 주석자 30명, 약 1,507시간 |
| 공개 | [GitHub facebookresearch/VidOSC](https://github.com/facebookresearch/VidOSC), CC-BY-NC. 영상은 yt-dlp 또는 신청 양식 |

- 자르기는 `chopping_*`, `slicing_*` 같은 OSC 이름으로 들어 있다. 동사 클래스 id는 없다.
- 학습 세트는 사람 주석이 아니라 pseudo label이다.
- 물체가 학습에 나오지 않은 novel OSC로 open-world 일반화를 평가한다.

### 1.2 라벨 정의

OSC category는 물체와 state transition의 조합이다(예: chopping + bacon). 한 OSC 과정을 세 상태로 나누고, 나머지 시간은 background다.

| 상태 | 정의 | 예 (chopping bacon) |
|---|---|---|
| initial | 변화 전 상태 (precondition) | 통 베이컨 |
| transitioning | 변화가 진행 중인 상태. 사람 행동뿐 아니라 passive 변화(melting)와 편집으로 잘린 변화(raw → baked)도 포함 | 베이컨을 써는 중 |
| end | 변화 후 상태 (postcondition) | 잘게 썬 베이컨 |
| background | 위 세 상태 어디에도 속하지 않음. 물체가 안 보이는 구간 포함 | 다른 재료를 준비하는 장면 |

주석자는 사람 행동이 아니라 물체의 시각 변화를 기준으로 구간을 표시했다. 비시각적 변화(onions sweetening)와 공간 이동(사과를 도마로 옮김)은 OSC로 보지 않는다.

### 1.3 측정 범위

| 질문 | 가능 여부 | 근거 |
|---|---|---|
| 상태 변화가 시작·끝난 시점 | 가능 | `transitioning_state` 시작, `end_state` 시작 (초 단위) |
| 끝 상태가 지속되는 시간 | 불가 | end 구간의 57.3%가 clip 끝 2초 안까지 이어져 clip 경계에 잘린다 (직접 확인) |
| 물체의 어느 부분이 바뀌었는지 | 불가 | 공간 라벨 없음. [[WhereToChange]]가 마스크를 추가했다 |
| 학습에 없던 물체로의 일반화 | 가능 | `is_novel_osc` (평가 701 clip, 12.9%) |
| 1인칭 시점에서의 성능 | 불가 | 3인칭 YouTube 편집 영상만 있다 |
| 행동을 한 사람의 손동작 | 불가 | 라벨 기준이 물체의 시각 변화다 (1.2) |

### 1.4 기존 OSC 데이터셋과 비교 (Table 1, p. 6)

시간 구간 OSC 데이터셋을 물체·state transition 수와 사람 주석 여부로 비교한 원문 표다. ObjPer는 state transition 하나에 묶인 평균 물체 수다.

| 데이터셋 | # Obj | # ST | # OSC | ObjPer | # Videos | GT Label |
|---|---:|---:|---:|---:|---:|---|
| Alayrac et al. | 5 | 6 | 7 | 1.2 | 630 | ✓ |
| Task-Fluent | 25 | 14 | 32 | 2.3 | 809 | ✓ |
| [[ChangeIt]] (Training) | 42 | 27 | 44 | 1.6 | 34,428 | ✗ |
| [[ChangeIt]] (Evaluation) | 42 | 27 | 44 | 1.6 | 667 | ✓ |
| **HowToChange (Training)** | **122** | **20** | **318** | **15.9** | **36,075** | ✗ |
| **HowToChange (Evaluation)** | **134** | **20** | **409** | **20.5** | **5,424** | ✓ |

학습 영상 수는 ChangeIt(34,428)과 비슷하다. 차이는 OSC 수(44 → 409), ObjPer(1.6 → 20.5), 사람 주석 영상 수(667 → 5,424)에서 난다. 저자 표기 "9.3x", "8.1x"는 각각 409/44, 5,424/667이다.

---

## 2. 구축 파이프라인 (§3.3, §4, Supp. §2–3)

### 2.1 단계별 도구와 출력

학습 세트는 ①–④, 평가 세트는 ①–③ 뒤에 ⑤를 거친다.

| 단계 | 도구 | 설정 | 출력 |
|---|---|---|---|
| ① OSC mining | LLAMA2 | HowTo100M Food & Entertaining 498,475개 영상의 ASR 11,390,287문장을 한 문장씩 프롬프트. 공간 이동(add, mix, put), 비시각적 변화, 상태만 언급한 문장 제외 | (영상, object + state transition) 후보 |
| ② Vocabulary 확정 | 응답 빈도 집계 | 상위 20개 state transition, 200회 넘게 나온 물체 | 물체 134개, OSC 409개. transition당 물체 6개(zesting)~55개(chopping) |
| ③ Clip 추출 | HTM-AA (ASR–영상 자동 정렬) | ASR 시점 ±20초로 40초 clip. 같은 영상·같은 OSC clip이 겹치면 합침 | 학습 clip 36,075개, 평균 41.2초 |
| ④ Pseudo label (학습) | GPT-4 상태 문장 + VideoCLIP 유사도 | state transition별 threshold $\delta,\tau$ grid search, causal ordering 위반 frame은 ambiguous | frame별 background / initial / transitioning / end / ambiguous (1 fps) |
| ⑤ 사람 주석 (평가) | 자체 주석 도구 (Fig. 8) | 주석자 30명, 약 1,507시간. OSC가 없으면 거부, 있으면 세 상태 구간 표시. 물체가 안 보이는 구간 제외. OSC당 known 최대 15개, novel 최대 10개 | 평가 clip 5,424개 (Supp. 5,423개, 62.5시간) |

![Fig. 7 · ASR 문장에서 OSC clip을 만드는 과정](../Object%20State%20Change/figures/01-vidosc/fig-07.png)

*Fig. 7 · ASR 시점 1:31의 문장 "…shred it up"을 LLAMA2가 chicken + shredding으로 해석한다. HTM-AA로 맞춘 시점의 앞뒤 20초(1:11–1:51)를 잘라 OSC 문장과 짝짓는다. 학습 CSV의 한 행이 이 출력 하나다. [원문 p. 12](https://arxiv.org/pdf/2312.11782v2#page=12)*

이 규칙 때문에 40초 clip에서 ASR 시점은 clip 시작 후 20초에 놓인다. §4.4의 end 구간 시작 분포는 이 기준점과 함께 읽어야 한다.

VideoCLIP pseudo label 파일은 2024-07부터 저장소 README의 Google Drive 링크로 따로 배포된다(-1=ambiguous, 0=background, 1=initial, 2=transitioning, 3=end). 이 노트 작성 시 받지 않았다.

### 2.2 Known/novel 분할

state transition마다 물체를 빈도순으로 정렬해 상위 75%를 known, 하위 25%를 novel로 나눴다(0.25 quantile). known 318개 OSC(물체 122개)는 학습과 평가에, novel 91개 OSC(물체 58개)는 평가에만 나온다. state transition 20개는 두 쪽이 같고 물체만 다르다.

같은 물체가 transition에 따라 known이기도 하고 novel이기도 하다. 예를 들어 `osc_split.csv`에서 almond는 chopping과 slicing 모두에서 novel이고, onion은 chopping에서 known이다. 따라서 novel은 "해당 transition 안에서 처음 보는 조합"을 뜻한다(노트 작성자 의견).

### 2.3 평가 세트 주석

주석자는 LLAMA2가 붙인 OSC 이름과 clip을 받는다. 그 OSC가 clip에 없으면 거부하고, 있으면 세 상태 구간을 표시한다. 물체가 화면에서 사라진 시간은 빼도록 지시했으므로, 한 상태가 여러 조각으로 나뉠 수 있다.

---

## 3. 주석 파일 구조 (GitHub `data_files/`)

### 3.1 파일

저장소 `data_files/`의 CSV 세 개다. 크기는 GitHub API 기준이고, 모두 내려받아 확인했다.

| 파일 | 크기 | 행 수 | 내용 |
|---|---:|---:|---|
| `howtochange_eval.csv` | 768,670 B | 5,423 | 평가 clip과 사람 주석 구간 |
| `howtochange_unlabeled_train.csv` | 2,463,517 B | 34,550 | 학습 clip 목록. 구간 열 없음 |
| `osc_split.csv` | 16,350 B | 409 | OSC 목록과 known/novel 구분 |

영상 파일은 포함되지 않는다. clip을 만들려면 `data_scripts/preprocess_clip.py`로 YouTube에서 원본을 받아 잘라야 한다.

### 3.2 필드

**`howtochange_eval.csv`**

| 필드 | 의미 | 예 |
|---|---|---|
| `video_name` | `{YouTube id}_st{start}_dur{duration}` 형식의 clip 이름 | `KgHN7mG-Y2I_st26.0_dur40.0` |
| `video_id` | YouTube 영상 id | `KgHN7mG-Y2I` |
| `start_time` | 원본 영상에서 clip 시작 시각(초) | `26.0` |
| `duration` | clip 길이(초) | `40.0` |
| `initial_state` | initial 구간 목록 `[[시작, 끝], …]`. clip 시작 기준 초 | `[[16.93119, 17.49036]]` |
| `transitioning_state` | transitioning 구간 목록. 빈 목록이면 그 상태가 없음 | `[[17.53036, 22.32197]]` |
| `end_state` | end 구간 목록. 물체가 안 보이는 구간을 빼서 여러 조각일 수 있음 | `[[22.36197, 23.00502], [23.53688, 25.88756]]` |
| `osc` | `{state transition}_{object}` | `chopping_bacon` |
| `is_novel_osc` | novel OSC 여부 | `False` |

행 예 (`howtochange_eval.csv`, 2026-12-12 직접 확인):

```
KgHN7mG-Y2I_st26.0_dur40.0,KgHN7mG-Y2I,26.0,40.0,"[[16.93119, 17.49036]]","[[17.53036, 22.32197]]","[[22.36197, 23.00502], [23.53688, 25.88756]]",chopping_bacon,False
```

구간이 clip 시작 기준이라는 것은 저장소 `data_scripts/read_ann.py`의 `derive_label()`이 1 fps로 뽑은 clip frame 배열에 `gt[round(start):round(end)]`로 바로 라벨을 넣는 것으로 확인했다. 5,423행 모두 구간이 `[0, duration]` 안에 있고 역전된 구간이 없다 (직접 확인: `howtochange_eval.csv`, Python `csv`·`ast`로 파싱).

**`howtochange_unlabeled_train.csv`**: `video_name, video_id, start_time, duration, osc, is_novel_osc` 여섯 열이다. 구간 열이 없고 `is_novel_osc`는 모두 `False`다. 행 예:

```
_bkRcE2GwhQ_st266.0_dur40.0,_bkRcE2GwhQ,266.0,40.0,mashing_banana,False
```

**`osc_split.csv`**

| 필드 | 의미 | 예 |
|---|---|---|
| `osc` | OSC 이름 | `rolling_dough` |
| `count` | 문서화되지 않음. 409행 중 185행에서 평가 clip 수와 같고, 합계는 4,605다 | `15` |
| `verb` | state transition | `rolling` |
| `noun` | 물체 | `dough` |
| `novel` | novel 여부 (`True` 91 / `False` 318) | `False` |

---

## 4. 분할·통계 (§4, Supp. §3, 공개 CSV)

### 4.1 논문 수치와 공개 CSV

| 항목 | 논문 | 공개 CSV (직접 확인) |
|---|---|---|
| 학습 clip | 36,075 (§4), 36,076 (Supp. §3) | 34,550행, 고유 YouTube id 30,759개, 합계 394.9시간, 평균 41.15초 |
| 평가 clip | 5,424 (§4, Table 1), 5,423 (Supp. §3.1, README) | 5,423행, 고유 YouTube id 5,259개, 합계 62.5시간, 평균 41.52초 (40–137초) |
| 40초 clip 비율 | 대부분 40초 (Fig. 11) | 평가 91.2%, 학습 93.1% |
| OSC | 409 (known 318 / novel 91) | `osc_split.csv` 409행. 평가에 409개 모두, 학습에 known 318개만 등장 |
| 물체 | 134 (known 122 / novel 58) | 고유 noun 134, known 122, novel 58 |
| novel 비율 (평가) | 12.9% | 701 / 5,423 = 12.9% |
| OSC당 평가 clip | 평균 13.3, known 최대 15, novel 최대 10 | 평균 13.26, known 최대 15, novel 최대 10, 최소 1 |
| 물체당 transition 수 | 1~15, onion이 가장 많음 | 1~15. onion과 potato가 15로 같음 |

(직접 확인: 세 CSV를 `python3 -I`로 읽어 행·고유값 집계.)

> [!warning] 학습 clip 수 세 가지
> 본문 §4는 학습 36,075개, 보충 자료 Supp. §3은 36,076개로 쓰고, 공개 `howtochange_unlabeled_train.csv`는 34,550행이다. [[02-spoc|SPOC]] Table 1은 HowToChange 학습 영상을 34,550으로 적어 공개 CSV와 같다. VidOSC 학습에 실제로 쓴 clip 수가 어느 쪽인지는 확인하지 못했다. 평가 세트도 본문 5,424, 보충 자료·README·CSV 5,423으로 1개 차이가 있다.

### 4.2 State transition별 수

`osc_split.csv`의 `verb`, `novel`과 두 CSV의 `osc` 접두어로 셌다. 평가 clip 수 순으로 정렬했다 (직접 확인: 세 CSV, `osc.split('_')[0]` 기준 집계).

| State transition | Known OSC | Novel OSC | 학습 clip | 평가 clip | 평가 known | 평가 novel |
|---|---:|---:|---:|---:|---:|---:|
| chopping | 44 | 11 | 1,844 | 749 | 658 | 91 |
| slicing | 36 | 11 | 1,765 | 625 | 540 | 85 |
| frying | 26 | 5 | 1,836 | 438 | 390 | 48 |
| peeling | 23 | 5 | 1,840 | 395 | 345 | 50 |
| blending | 17 | 5 | 1,709 | 304 | 254 | 50 |
| roasting | 20 | 4 | 1,752 | 292 | 276 | 16 |
| browning | 16 | 5 | 1,786 | 267 | 240 | 27 |
| grating | 14 | 5 | 1,760 | 251 | 210 | 41 |
| grilling | 13 | 5 | 1,248 | 245 | 195 | 50 |
| crushing | 13 | 4 | 1,676 | 219 | 195 | 24 |
| melting | 13 | 3 | 1,861 | 203 | 191 | 12 |
| squeezing | 11 | 4 | 1,847 | 194 | 165 | 29 |
| sauteing | 10 | 4 | 1,826 | 183 | 150 | 33 |
| shredding | 10 | 4 | 1,725 | 173 | 150 | 23 |
| whipping | 11 | 3 | 1,885 | 169 | 158 | 11 |
| mashing | 9 | 3 | 1,768 | 165 | 135 | 30 |
| rolling | 9 | 3 | 1,796 | 165 | 135 | 30 |
| mincing | 10 | 3 | 1,818 | 158 | 145 | 13 |
| coating | 8 | 3 | 942 | 150 | 120 | 30 |
| zesting | 5 | 1 | 1,866 | 78 | 70 | 8 |
| **합계** | **318** | **91** | **34,550** | **5,423** | **4,722** | **701** |

- known/novel OSC 수는 원문 Table 4(p. 16)의 물체 목록을 센 값([[01-vidosc|VidOSC]] §4.1)과 모두 같다.
- 학습 clip은 transition마다 1,676–1,885개로 고르다. grilling(1,248)과 coating(942)만 적다.
- 학습 clip은 transition 안에서는 몇 OSC에 몰린다. 가장 많은 OSC는 whipping_cream 1,419, mincing_garlic 1,208, zesting_lemon 1,129, rolling_dough 1,084개이고, OSC당 중앙값은 46개다.

![Fig. 3 · 평가 세트의 transition별·물체별 주석 영상 수](../Object%20State%20Change/figures/01-vidosc/fig-03.png)

*Fig. 3 · 위: state transition별 평가 영상 수. 연한 막대가 known, 진한 막대가 novel이다. chopping이 가장 많고 zesting이 가장 적다. CSV로 센 749개와 78개가 이 막대 높이와 맞는다. 아래: 물체별 영상 수. potato, garlic, onion이 많고, thyme, pepperoni 같은 꼬리 물체는 수 개다. [원문 p. 5](https://arxiv.org/pdf/2312.11782v2#page=5)*

### 4.3 상태 구간 통계 (평가 세트)

(직접 확인: `howtochange_eval.csv` 5,423행. 상태별 길이는 한 clip 안 조각의 합.)

| 상태 | 있는 clip | 조각 수 분포 (0 / 1 / 2 / 3+) | 길이 중앙값 (IQR) | clip 길이 대비 평균 비율 |
|---|---:|---|---|---:|
| initial | 4,533 (83.6%) | 890 / 3,555 / 726 / 252 | 7.93초 (3.31–14.67) | 19.7% |
| transitioning | 4,933 (91.0%) | 490 / 4,379 / 384 / 170 | 9.36초 (4.58–17.21) | 25.7% |
| end | 3,744 (69.0%) | 1,679 / 2,917 / 632 / 195 | 8.50초 (3.92–14.70) | 16.9% |

- 비율은 원문의 19.8% / 25.9% / 16.9%와 0.2%p 안에서 맞는다. 원문의 집계 방식(clip 평균인지 전체 합인지)은 확인하지 못했다.
- 세 상태가 모두 있는 clip은 2,372개(43.7%)다. 이 중 2,358개는 initial → transitioning → end 순서로 겹치지 않는다.
- initial과 end가 함께 있는 clip은 2,858개(novel 371개)이고, 2,850개에서 initial이 end보다 앞선다.
- end 구간이 없는 clip이 1,679개(31.0%)다. 40초 안에서 변화가 끝나지 않았거나 끝난 모습이 화면에 나오지 않은 경우로 보인다(노트 작성자 의견).

![Fig. 11 · 평가 영상 길이와 상태별 구간 수](../Object%20State%20Change/figures/01-vidosc/fig-11.png)

*Fig. 11 · 위: 평가 영상 길이(초, log 축). 대부분 40초이고, 겹치는 clip을 합친 영상이 140초 가까이까지 있다(CSV 최대 137초). 아래: 영상당 상태별 구간 수. 0은 그 상태가 영상에 없다는 뜻이다. end의 0 막대가 가장 높다는 점이 위 표의 1,679개와 맞는다. [원문 p. 17](https://arxiv.org/pdf/2312.11782v2#page=17)*

### 4.4 end 구간 시작 시각

end 구간이 있는 3,744개 clip에서 첫 end 조각의 시작을 clip 시작 기준으로 쟀다 (직접 확인).

| 통계 | 값 |
|---|---|
| 중앙값 (IQR) | 24.48초 (19.85–31.17) |
| 평균 / 최소 / 최대 | 25.49 / 0.19 / 87.82초 |
| clip 길이 대비 위치 중앙값 (IQR) | 0.602 (0.490–0.758) |
| 5초 구간 분포 | 0–5초 44, 5–10초 85, 10–15초 224, 15–20초 610, 20–25초 978, 25–30초 729, 30–35초 548, 35–40초 415, 40초 이상 111 |
| initial 끝 → end 시작 간격 (2,858개 clip) | 중앙값 7.90초, 평균 9.75초 |
| clip 끝 2초 안까지 이어지는 end 구간 | 3,744개 중 2,147개 (57.3%) |

- end 시작은 20–25초 구간에 가장 많다. 40초 clip의 ASR 시점이 20초이므로, 자막에서 OSC를 말한 직후 몇 초 안에 끝 상태가 보이는 경우가 많다(노트 작성자 의견).
- end 구간의 끝은 상태가 끝난 시각이 아니라 clip이 잘린 시각인 경우가 많다. end 구간 길이를 "end 상태 지속 시간"으로 쓰면 안 된다(노트 작성자 의견).

---

## 5. 자르기 계열 (직접 확인)

HowToChange에 dicing, cubing 같은 동사는 없다. 칼로 자르는 transition은 chopping, slicing, mincing 세 개다. 물체를 잘게 나누는 grating, shredding, zesting과 껍질을 벗기는 peeling은 따로 묶었다. 묶음 기준은 노트 작성자가 정했다.

| 묶음 | Transition | OSC | 학습 clip | 평가 clip | 평가 비율 |
|---|---|---:|---:|---:|---:|
| 칼 자르기 | chopping, slicing, mincing | 115 | 5,427 (15.7%) | 1,532 | 28.3% |
| 넓은 자르기 | 위 + grating, shredding, zesting, peeling | 182 | 12,618 (36.5%) | 2,429 | 44.8% |

| Transition | 학습 clip 상위 OSC | Novel 물체 (`osc_split.csv`) | 평가: initial·end 모두 있는 clip | end 시작 중앙값 |
|---|---|---|---:|---:|
| chopping | onion 460, garlic 219, tomato 128, parsley 105, potato 66 | cauliflower, almond, sausage, pineapple, date, leek, butter, chilies, capsicum, olive, thyme | 470 (novel 58) | 23.69초 |
| slicing | onion 296, tomato 160, apple 111, banana 96, potato 96 | jalapeno, celery, butter, olive, mozzarella, orange, ham, lime, almond, cheese, pepperoni | 378 (novel 47) | 23.53초 |
| mincing | garlic 1,208, onion 326, ginger 118, shallot 64, parsley 42 | pepper, tomato, carrot | 89 (novel 9) | 23.89초 |

- 칼 자르기는 평가 세트의 28.3%이지만 학습 세트에서는 15.7%다. 학습 clip을 transition마다 비슷한 수로 맞췄기 때문으로 보인다(노트 작성자 의견).
- 평가 세트에서 세 transition의 known OSC는 대부분 15개 clip을 채운다(예: chopping_bacon, slicing_avocado, mincing_garlic).
- [[02-spoc|SPOC]]의 [[WhereToChange]]는 이 중 chopping, slicing, mincing, grating, shredding, peeling을 포함한 10개 transition을 공간 마스크로 다시 주석했다.

자르기 계열 평가 행 예 (`howtochange_eval.csv` 직접 확인):

```
Q5kDapciaSI_st55.0_dur40.0,Q5kDapciaSI,55.0,40.0,"[[7.53619, 11.34535]]","[[11.42877, 15.44629]]","[[15.61311, 40.04]]",slicing_avocado,False
```

이 행에서 end 구간은 15.6초에 시작해 clip 끝(40.04초)까지 이어진다. §4.4의 "end 끝 = clip 끝" 패턴의 예다.

---

## 6. 예시

| 예시 | 링크 | 대응 주석 |
|---|---|---|
| 논문 설명 영상 | [YouTube](https://www.youtube.com/watch?v=0N2fY3U_Hv8) | – |
| 3.2의 원문 행 (chopping_bacon) | [YouTube, 26초부터 40초](https://www.youtube.com/watch?v=KgHN7mG-Y2I&t=26) | `KgHN7mG-Y2I_st26.0_dur40.0` |

링크가 살아 있는지는 작성 시점에 확인하지 않았다.

---

## 7. 벤치마크 결과 요약 (Table 2, p. 7)

HowToChange에서 방법별 결과다(%). 원문 Table 2의 HowToChange 열 묶음 6열을 모두 옮겼다.

| 방법 | F1 known ↑ | F1 novel ↑ | Prec known ↑ | Prec novel ↑ | Prec.@1 known ↑ | Prec.@1 novel ↑ |
|---|---:|---:|---:|---:|---:|---:|
| CLIP | 26.9 | 25.4 | 27.3 | 26.6 | 47.5 | 47.5 |
| VideoCLIP | 36.6 | 34.3 | 39.7 | 38.5 | 48.3 | 44.8 |
| InternVideo | 29.9 | 29.5 | 31.4 | 30.8 | 46.9 | 46.3 |
| LookForTheChange | 30.3 | 28.7 | 32.5 | 30.0 | 37.2 | 36.1 |
| MultiTaskChange | 33.9 | 29.9 | 38.5 | 34.1 | 43.1 | 38.8 |
| **VidOSC** | **46.4** | **43.1** | **46.6** | **43.7** | **60.7** | **58.2** |

생략: ChangeIt / ChangeIt (open-world) 6열 (원문 Table 2). 전체는 [[01-vidosc|VidOSC]] §5.2에 있다.

가장 강한 기준선은 zero-shot VideoCLIP(Prec.@1 48.3 / 44.8)이고, VidOSC는 60.7 / 58.2다. known–novel 격차는 Prec.@1 기준 2.5%p다. 모든 방법은 clip의 OSC 이름을 안다고 가정하고 평가된다.

---

## 8. 접근·보존

| 항목 | 내용 |
|---|---|
| 라이선스 | 주석 CC-BY-NC (GitHub README). 영상은 YouTube 원저작자 |
| 받는 방법 | 주석: GitHub `data_files/` 직접 다운로드. 영상: yt-dlp로 YouTube ID에서 받거나 신청 양식 |
| 용량 | 주석 CSV 세 개 768,670 B · 2,463,517 B · 16,350 B (직접 확인). 영상 용량은 기술 없음 |
| 보존 위험 | YouTube ID 기반이라 삭제·비공개 영상은 받을 수 없다. 잔존율은 확인하지 않았다 |

---

## 9. 활용: world model 학습·평가

- initial 구간의 마지막 frame, OSC 문장, end 구간의 첫 frame을 묶으면 (initial frame, OSC text, end frame) triple을 만들 수 있다. 평가 세트에서 두 상태가 모두 있는 clip은 2,858개다. 이 triple로 action-conditioned 다음 상태 예측을 평가할 수 있다 (노트 작성자 의견).
- novel OSC 371개 clip(initial·end 모두 있음)은 학습에 없던 물체에 같은 transition을 거는 compositional 일반화 평가에 쓸 수 있다 (노트 작성자 의견).
- initial 끝에서 end 시작까지의 간격(중앙값 7.90초)을 예측 horizon으로 쓰면, 생성 모델이 몇 초 뒤 상태를 맞히는지 transition별로 비교할 수 있다 (노트 작성자 의견).
- 학습 CSV 34,550개 clip은 사람 구간이 없으므로, OSC 문장과 40초 clip 쌍으로 text-conditioned video 사전학습 데이터로 쓰는 편이 안전하다. §8의 학습–평가 겹침 484개는 빼야 한다 (노트 작성자 의견).
- end 구간 시작 시각을 "변화 완료" 라벨로 쓰고, world model rollout이 같은 시점을 맞히는지 재는 완료 시점 평가를 만들 수 있다. end 구간이 없는 31% clip은 제외해야 한다 (노트 작성자 의견).

---

## 10. 한계와 검토 사항

| 한계 | 설명 |
|---|---|
| 학습 라벨 | 학습 세트는 VideoCLIP pseudo label이다. 사람 검수율은 보고되지 않았다. threshold를 고른 데이터가 명시되지 않았다([[01-vidosc\|VidOSC]] §6) |
| 수치 표기 | 원문 안에서 학습 36,075 / 36,076, 평가 5,424 / 5,423이 다르다. 공개 학습 CSV는 34,550행으로 둘 다와 다르다 (§4.1 warning, 직접 확인) |
| 학습–평가 clip 겹침 | `video_name`과 `osc`가 모두 같은 clip 484개가 학습 CSV와 평가 CSV에 함께 있다(그중 novel 4개). 저장소 `dataset.py`의 학습 로더는 평가 clip을 걸러내지 않는다. 학습 라벨은 pseudo label이라 GT가 새지는 않지만 같은 영상 구간을 학습에서 본다 (직접 확인: 두 CSV의 (`video_name`, `osc`) 교집합, 코드 열람). 결과에 준 영향은 확인하지 못했다 |
| 평가 세트 내 중복 | `video_name`이 같은 행이 27쌍 있다. 다른 OSC(squeezing_orange와 slicing_orange)도 있고 같은 OSC가 두 번 들어간 경우(mincing_beef)도 있다 (직접 확인) |
| YouTube link rot | 영상은 YouTube id로만 배포된다. 2026-12-12 기준 남아 있는 영상 비율은 확인하지 않았다(미확인). 저자는 내려받기가 안 될 때 신청 양식으로 사본을 준다고 README에 쓴다 |
| 시점과 편집 | HowTo100M 편집 튜토리얼이라 대부분 3인칭·클로즈업이다. 1인칭 영상은 없다. 편집으로 잘린 변화(raw → baked)도 transitioning으로 포함된다 |
| 저자가 밝힌 가정 | 영상당 OSC 하나, 평가 시 OSC 이름이 주어진다. 공간 위치 라벨은 없다 |
| end 구간의 끝과 `count` 열 | end 구간의 57.3%가 clip 끝 2초 안까지 이어지므로 end 끝 시각은 상태 정보가 아니다. `osc_split.csv`의 `count` 열은 의미가 문서화되어 있지 않다 (직접 확인) |

### 계보와 다른 노트와의 관계

계보: [[HowTo100M]] → **HowToChange** → [[WhereToChange]], [[OSCBench]]


- **[VidOSC](../Object%20State%20Change/01-vidosc.md)** (구축): 이 데이터셋을 만들고 학습·평가에 쓴 논문이다. pseudo label 규칙, 모델, 전체 결과 표는 그 노트에 있다.
- **[SPOC](../Object%20State%20Change/02-spoc.md)** · [[WhereToChange]] (파생): 평가 세트의 10개 transition clip을 골라 물체 내부의 actionable / transformed 마스크를 붙였다. 학습 세트 16,999 clip은 이 노트의 학습 CSV에서 같은 10개 transition 행을 센 수와 정확히 같다 (직접 확인). HowToChange는 "언제" 상태가 바뀌는지, WhereToChange는 "어디가" 바뀌었는지를 라벨링한다.
- **[OSCBench](../Object%20State%20Change/04-oscbench.md)** · [[OSCBench]] (파생): 20개 transition과 134개 물체 vocabulary를 text-to-video 생성 평가 프롬프트로 재분류했다. 영상 자체는 쓰지 않는다.
- **[[VOST]]**: 같은 자르기·껍질 벗기기 변화를 1인칭 영상에서 인스턴스 마스크로 라벨링한다. HowToChange는 3인칭 편집 영상의 시간 구간, VOST는 1인칭 무편집 영상의 픽셀 마스크다. 둘을 함께 쓰면 시점 차이에 따른 일반화를 볼 수 있다(노트 작성자 의견).
- **[[ChangeIt]]**: 이전 최대 OSC 데이터셋. Table 1 비교 대상이다.

---

## 11. 관련 개념의 출처

- **HowTo100M**: 자막이 붙은 instructional video 모음. HowToChange의 원천. [Miech et al. 2019](https://arxiv.org/abs/1906.03327)
- **HTM-AA (Temporal Alignment Networks)**: ASR 문장과 영상 시점을 자동 정렬한 HowTo100M 버전. clip 추출 기준. [Han et al. 2022](https://arxiv.org/abs/2204.02968)
- **Llama 2**: OSC mining에 쓴 LLM. [Touvron et al. 2023](https://arxiv.org/abs/2307.09288)
- **VideoCLIP**: 학습 세트 pseudo label을 만든 video–text 모델. [Xu et al. 2021](https://arxiv.org/abs/2109.14084)
- **ChangeIt / LookForTheChange**: 이전 대규모 OSC 데이터셋과 self-supervised 방법. [Souček et al. 2022](https://arxiv.org/abs/2203.11637)
- **yt-dlp**: 저장소가 clip 추출에 쓰는 YouTube 다운로더. [GitHub](https://github.com/yt-dlp/yt-dlp)

---

## 부록: 그림·표 목록

데이터셋과 관련된 VidOSC 원문 그림·표만 적었다. 방법·결과 그림은 [[01-vidosc|VidOSC]] 노트의 부록에 있다.

| 그림 | 주요 내용 |
|---|---|
| Fig. 3 (p. 5) | 평가 세트의 transition별·물체별 주석 영상 수 (본문 §4.2) |
| Fig. 7 (p. 12) | ASR → LLAMA2 → HTM-AA clip 추출 과정 (본문 §2.1) |
| Fig. 8 (p. 13) | 주석 도구 화면. 영상 거부 또는 세 상태 구간 표시 (그림 파일 없음, 본문 §2.3에서 설명) |
| Fig. 9 (p. 14) | 학습 세트의 transition별 영상 수와 물체 수 (그림 파일 없음, 공개 CSV로 다시 센 값은 §4.2) |
| Fig. 10 (p. 15) | 평가 세트의 OSC별 known/novel 분포 (그림 파일 없음) |
| Fig. 11 (p. 17) | 평가 영상 길이와 상태별 구간 수 분포 (본문 §4.3) |

| 표 | 주요 내용 |
|---|---|
| Table 1 (p. 6) | 기존 OSC 데이터셋과 규모 비교 (본문 §1.3, 전체 옮김) |
| Table 2 (p. 7) | 주요 결과. HowToChange 열만 옮김 (본문 §6) |
| Table 4 (p. 16) | 전체 OSC taxonomy. 공개 `osc_split.csv`와 개수 일치 확인 (본문 §4.2) |
| Table 6 (p. 17) | transition별 VidOSC 결과 ([[01-vidosc\|VidOSC]] §5.5) |

## 노트에서의 사용

| 노트 | 용도 | 내용 |
|---|---|---|
| [[01-vidosc\|VidOSC]] | 구축·학습·평가 | 제안 벤치마크. pseudo label로 학습, 사람 주석 세트로 known/novel 평가 |
| [[02-spoc\|SPOC]] | 원천 | 평가 세트 2,787 클립에서 10개 동사를 골라 [[WhereToChange]] WTC-HowTo 1,001 클립 구성. end-state GT를 progress 지표에 사용 |
| [[04-oscbench\|OSCBench]] | 원천 | action element 20개, object element 134개, 조합 409개를 재분류해 [[OSCBench]] 프롬프트 구성 |

관련: [[요리 국소행동 데이터셋 비교]]

← [[데이터셋 목록]]
