---
marp: true
size: 16:9
paginate: true
html: true
style: |
  section { font-size: 21px; padding: 44px 52px 50px 52px; line-height: 1.45; justify-content: flex-start; }
  h1 { font-size: 40px; color: #1f3b5c; }
  h2 { font-size: 30px; color: #222; margin-bottom: 10px; }
  h2 .sec { color: #1f3b5c; }
  h3 { font-size: 23px; color: #555; margin: 4px 0; }
  table { font-size: 17px; }
  li { margin: 1px 0; }
  img { display: block; margin: 4px auto; }
  section.title { justify-content: center; padding-bottom: 40px; }
  section.divider { justify-content: center; padding-bottom: 40px; }
  section.divider h1 { font-size: 44px; }
  .src { font-size: 14px; color: #888; }
---

<!-- _class: title -->
<!-- _paginate: false -->

# Speak When You See It

### Proactive Task Assistants Should Wait for Evidence, Not the Clock

Bohe Chen · BUPT, Queen Mary University of London · arXiv 2611.30895v1 (2026-11)

- **Task**: 1인칭 요리 영상을 보며 "whether a step is complete and whether a mistake has occurred"를 몇 초마다 판단하는 proactive guidance
- **Outline**: Background → Method (ECT) → Experiments → Analysis → Limitations → Discussion

---

## <span class="sec">Background:</span> What should a proactive guide decide?

![h:340](../figures/06-speak-when-you-see-it/fig-s5-ab-cap.png)

- premature "done" → 아직 준비되지 않은 다음 단계로 사람을 보냄
- false alarm → 잘 진행되던 작업을 끊음. "false or repeated alerts make people less likely to act on the next one"

<!--
Fig. S5 A: 간장 1큰술 단계, ECT가 단계 끝(+33.9 s) 직후 +34.7 s에 확인.
Fig. S5 B: 치즈를 흘린 실수, 주석 +33.0 s, ECT가 +29.8 s에 "you spilled some cheese" 경보.
-->

---

## <span class="sec">Background:</span> How is it scored?

![h:320](../figures/06-speak-when-you-see-it/fig-s1-cap.png)

- **check**: 5초마다 단계 시작 이후 프레임으로 "complete?" → 아니면 "mistake?"를 물음. "Only a model confirmation advances the instruction"
- **IC-Acc**: mistake-free step을 단계 끝 ±15초 안에 확인한 비율. 그 단계에서 경보를 한 번이라도 내면 **void**
- **Mistake F1**: 경보와 주석된 실수를 ±15초로 맞춘 F1

<!--
입력: 현재 단계 instruction(정답 제공), 입력 창은 annotated step start에 고정, 최대 240 프레임(120 s), 2 fps.
답에 "yes"가 있으면 positive. 확인 못 한 단계 뒤의 단계에는 도달하지 못함 (unreached step도 IC 분모에 남음).
Fig. S1: "+ clean" 변형은 5 s에 너무 일찍 확인, ECT는 tolerance 안에서 확인.
-->

---

## <span class="sec">Background:</span> A timer beats every published model

![h:390](../figures/06-speak-when-you-see-it/fig-02-timer-cap.png)

- 규칙: "25 s into every step it raises an alarm, and at 30 s it declares the step complete" → F1 **0.373** vs 공개 최고 **0.27**
- 대신 IC-Acc 0 → 점 하나가 아니라 **video-blind frontier**(회색 영역: 경과 시간, instruction, 학습 통계만 쓰는 policy의 최고 trade-off)와 비교해야 함
- 즉 현재 점수는 "knowing when rather than seeing what"에 보상함

<!--
frontier: fixed delays, typical-duration 배수, mistake-prone instruction 규칙 + gradient-boosted tree blind policy. test set에서 튜닝 (blind 쪽에 유리하게).
Margin Δ = 모델 F1 − 같거나 높은 IC-Acc에서 frontier F1.
Ego-MC-Bench per-step 공개 결과 18개 모두 inside (v2, v3). QICD zero-shot 12개 모두 inside. Ego-MC에서는 Qwen3.8-Max만 +0.025.
이유: AUROC ≈ 0.52로 check 하나는 못 맞히지만, protocol이 sequential이라 첫 확인 시점만 고르면 되고, QICD 실수 피드백 91%가 단계 끝에 주석됨.
-->

---

## <span class="sec">Background:</span> Why do models end up inside?

![h:400](../figures/06-speak-when-you-see-it/fig-03-hl-cap.png)

- **Alarms without evidence**: zero-shot Qwen3-VL-2B는 mistake-free step의 56%를 false alarm으로 void. 그중 83%는 **첫 check**에서
- **Confirming too early**: QICD로 plain fine-tuning한 모델은 경보를 안 내고 34.5%를 끝나기 전에 확인

<!--
Qwen3.8-Max도 52.9% void.
protocol이 5초마다 묻고 경보 하나면 void되므로, check당 낮은 오경보율도 step당 큰 손실이 됨.
-->

---

<!-- _class: divider -->
# Then train on exactly those moments

### Evidence-Contrastive Training (ECT)

---

## <span class="sec">Method:</span> ECT in one picture

![h:420](../figures/06-speak-when-you-see-it/fig-01-cap.png)

- 20.5초 시점의 두 단계: A는 5초 전에 끝남(YES), B는 87초 남음(NO) → 시계만 쓰면 둘이 같음(tie), zero-shot은 순서를 틀림, ECT는 맞힘


---

## <span class="sec">Method:</span> Train on the protocol's own checks

![h:330](../figures/06-speak-when-you-see-it/fig-s5-ab-cap.png)

- QICD 학습 영상 209개 → situation **18,406개**. 하나 = 벤치마크가 묻는 check 하나 (프레임, official prompt, answer 그대로)
- **mistake** (1,938): "at the annotated feedback time and 5 and 10 s later" → "YES" + feedback
- **success** (4,563): "at the step end and 5 s later" → "YES"
- **silence** (6,315): "every 20 s inside a step, away from any annotated event" → "NO"
- **shifted** (363): "a check before an annotated mistake and outside its tolerance window, answered NO"

<span class="src">Sec. 4, Supplement J</span>

<!--
학습 시 kind별 고정 weight로 sampling: mistake 0.25, success 0.20, silence/notdone/clean 각 0.15, shifted 0.10.
completion pairs에서 모든 fine-tuned variant가 0.87–0.92: "supervising the protocol's checks already teaches the model to see that a step is finished."
-->

---

## <span class="sec">Method:</span> Paired negatives

![h:360](../figures/06-speak-when-you-see-it/fig-01-cap.png)

- **notdone** ↔ success: 같은 녹화에서 같은 경과 시간이지만 **20초 이상 남은** 단계 → "NO" to completion. target: confirming too early
- **clean** ↔ mistake: 같은 녹화에서 같은 경과 시간의 **실수 없는** 단계 (15초 이상 남음) → "NO" to mistake. target: alarms without evidence

<!--
짝이 있는 비율: notdone 4,068 / 4,563, clean 1,159 / 1,938.
-->

---

## <span class="sec">Method:</span> What the pair controls, and what it doesn't

![bg right:42% fit](../figures/06-speak-when-you-see-it/fig-01-cap.png)

- **Controlled**: kitchen, person, camera (same recording), window length와 clock reading (same elapsed time)
- **Not controlled**: 두 단계의 instruction이 다를 수 있어 typical duration 단서는 남음
- **Cost**: Qwen3-VL-2B, rank-64 LoRA, 2,400 steps, A100 1장 약 **15 GPU-hours**. "no decision threshold and no synthetic data"

<!--
쌍 전체에서 elapsed time AUROC 0.541 (completion), 0.606 (mistake): 모든 positive에 짝이 있지 않기 때문.
합성 데이터를 안 쓴 이유: Ego-CoMist 반사실 쌍을 섞으면 instruction 텍스트만으로 라벨 AUROC 0.918 (QICD만이면 0.553). "Now"를 지우면 mistake yes 확률 +0.73.
추론: official prompt + greedy decoding.
-->

---

<!-- _class: divider -->
# Does it work?

---

## <span class="sec">Results:</span> A 2B model moves beyond the frontier on both benchmarks

![h:400](../figures/06-speak-when-you-see-it/fig-02-ect-cap.png)

- QICD: IC-Acc **40.8** / F1 0.247 · Ego-MC-Bench: IC-Acc **59.0** / F1 0.246 (4 seeds 모두 frontier 밖)
- 같은 backbone 공개 모델(합성 반사실 약 2.5만 쌍, H100 8장 약 10만 iteration): **30.4** / 0.16

<!--
margin: QICD +0.012~+0.061, Ego-MC +0.17~+0.28.
zero-shot 같은 모델: IC-Acc QICD 10.5 → 40.8, Ego-MC 14.4 → 59.0 (모든 seed 유의).
test 영상 반을 blind 튜닝, 반으로 측정: 500 splits 중 QICD 87–97%, Ego-MC 99–100% beyond.
공개 점수 40 sessions, ECT 39 sessions.
다른 backbone(InternVL3.5-2B, LLaVA-OV-7B)도 QICD에서 beyond, 단 Ego-MC mistake recall 0.05–0.07이라 IC-Acc 향상만 주장.
-->

---

## <span class="sec">Results:</span> Mistake F1 barely moves

![h:400](../figures/06-speak-when-you-see-it/table-s10-cap.png)

- Ego-MC-Bench F1: zero-shot 0.215 → ECT 0.246 (**not significant**). 대신 경보 precision 0.20 → 0.43
- negative 없는 변형은 F1 0.34지만 경보를 약 2배 많은 단계에서 내고 IC-Acc가 11점 낮음

<!--
clean negative를 3배로 늘리면 QICD 40.8 / 0.247 → 52.5 / 0.222.
"times shuffled" 열: 경보를 단계 안의 다른 check로 옮겨도 F1이 0.03 이하로만 변함 → metric이 단계 안 경보 시점은 거의 채점하지 않음.
streaming protocol에서는 LiveMamba F1 0.19 > ECT 0.13–0.18.
-->

---

<!-- _class: divider -->
# Why does it work?

### Ablation, replay, and video perturbations

---

## <span class="sec">Ablation:</span> Clean cuts false alarms, notdone delays confirmation

![h:370](../figures/06-speak-when-you-see-it/table-02-hl-cap.png)

- **+ clean**: Void 48 → 25%, QICD IC-Acc 26.5 → 43.3
- **+ notdone**: Early 18 → 15%. 확인 시점이 단계 길이를 따름 (Ego-MC 처음 보는 단계에서 상관 0.45–0.69, 없으면 0.30–0.40)
- 정답 비율만 맞춘 re-balanced sampling은 "keeps the completion accuracy low and the false alarms in place"


---

## <span class="sec">Analysis:</span> Most of the gain = fewer false alarms per check

![h:390](../figures/06-speak-when-you-see-it/fig-03-cap.png)

- mistake-free step의 check 중 false alarm: "No paired neg." **18.3%** → ECT **7.3%**
- "No paired neg."에 ECT의 mistake 확률만 넣으면 IC-Acc 31.1 → **40.8** (ECT 42.0)
- "fewer false alarms per check account for most of the gain in completion accuracy"

<!--
void: 40.8% → 26.5%. 경보를 모두 지워도 ECT가 모든 completion threshold에서 더 많이 제때 확인 (최고 61.3 vs 54.6) → completion 쪽도 개선.
-->

---

## <span class="sec">Analysis:</span> Does it actually look at the video?

![h:380](../figures/06-speak-when-you-see-it/fig-04-cap.png)

- 영상 교체 (instruction, 단계 경계, 시간은 그대로): IC-Acc **41.2 → 13.4**. "A model that follows the clock would not notice."
- 같은 경과 시간 쌍 931개: 시계만 0.50, 전형 길이까지 0.65 → **ECT 0.90–0.92** (completion)

<!--
교체 시 void 27 → 19%, late 12 → 28%, 21%는 확인 못 함.
QICD validation: frames shuffled 47.2 → 37.1, last frame repeated 0.7, black frames 0.0 (경보 0). negative 없는 모델은 black frames에서도 경보 118개.
mistake pairs: zero-shot 0.59 → ECT 0.75–0.77. time stamp를 2배·절반으로 바꿔도 ECT AUROC 거의 그대로(0.945/0.942/0.943).
-->

---

## Limitations

![bg right:36% fit](../figures/06-speak-when-you-see-it/table-s21-cap.png)

- Ego-MC-Bench mistake recall **0.18**
- "a detection is credited by its time alone": 사람이 탐지 25개를 확인하니 9개만 주석된 실수를 말함, 3개 일부, **13개는 다른 실수**
- Timing, Temperature 실수는 "leave little visual trace within a window" → recall 0.12, 0.10
- cooking, 벤치마크 2개, official protocol만. 단일 저자, arXiv v1, 코드 미공개
- "ECT improves the timing of what the model says more than the mistakes it catches."


---

## Takeaways

![h:330](../figures/06-speak-when-you-see-it/fig-02-ect-cap.png)

1. 현재 guidance 벤치마크는 영상을 보지 않는 timer도 공개 최고 F1을 넘음 → **video-blind frontier 대비 margin**을 함께 보고해야 함
2. **ECT**: protocol의 check로 학습하고, positive마다 같은 녹화, 같은 경과 시간의 negative를 짝지음
3. 2B 모델, 15 GPU-hours로 두 벤치마크 모두 frontier 밖. 이득은 주로 check당 false alarm 감소이고, mistake F1은 거의 그대로

---

<!-- _class: divider -->
# Discussion

---

## <span class="sec">Discussion:</span> Mistake detection is still around F1 0.3

![bg right:38% fit](../figures/06-speak-when-you-see-it/table-s12-cap.png)

- Ego-MC-Bench: timer 0.373, no paired neg. 0.34, Qwen3.8-Max 0.324, 공개 최고 0.27
- QICD Advanced Planning: timer 0.316, ECT 0.247
- QICD Main set: 2026 challenge 우승 MR-CAS 56.2 / 0.31이 가장 높음 (Table S12)
- 실수 탐지 성능은 F1 하나가 아니라 IC-Acc, Δ와 함께 봐야 함
- **Q.** 실수 탐지 자체를 올리려면 무엇이 더 필요한가?


---

## <span class="sec">Discussion:</span> Mistakes that leave little visual trace

![bg right:36% fit](../figures/06-speak-when-you-see-it/table-s21-cap.png)

- ECT recall: Preparation 0.41, Measurement 0.36 vs **Timing 0.12, Temperature 0.10**
- Ego-MC-Bench 교정 피드백 397개 중 heat/time/doneness 약 28%, quantity 약 22% (Ego-MC-Bench 노트의 keyword 분류)
- (노트 작성자 의견) LiveCue의 step/count state tool처럼 경과 시간과 누적량을 explicit state로 두는 방식과 비교해 볼 만함. ECT는 시간 단서를 지우는 쪽, state는 시간을 근거로 쓰는 쪽
- **Q.** 시간을 "shortcut"으로 지울 것인가, "evidence"로 쓸 것인가?


---

## <span class="sec">Discussion:</span> Feedback before the mistake

![w:860](../figures/examples/mc_stove.jpg)

- Ego-MC-Bench 교정의 49.2%는 실수 전 anticipatory feedback, 50.8%는 post-hoc (Ego-MC-Bench 저자 집계). 평가 코드는 둘을 나누지 않음
- 예: 기름을 넣기 전에 불을 켬 → "You should not turn on the stove now. You should first add one tablespoon of oil."
- **Q.** 위험 시작부터 실수 완료까지를 정답 window로 두는 anticipatory 평가가 필요하지 않은가?

<span class="src">Ego-MC-Bench GX010072 0:21</span>

