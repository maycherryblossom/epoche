---
type: "paper"
arxiv: "2612.01152"
title: "Seeing Sooner: Speculative Action Execution in Edge-Cloud Collaboration for AI Glasses"
authors: ["Zhengru Fang", "Xuanrui Zhu", "Yanan Ma", "Enqi Zhao", "Chenghong Bian", "Yuanliang Sun", "Yuguang Fang", "Jun Zhang"]
published: "2026-12-01"
venue: "arXiv"
venue_verified: false
venue_source: ""
venue_claimed: ""
license: "CC BY 4.0"
url: "https://arxiv.org/abs/2612.01152"
figure: ""
topic: "Edge-Cloud Agents"
themes: ["P5", "P7"]
status: "read"
deep: ""
hook: "클라우드 답을 기다리는 동안 엣지에서 다음 도구를 미리 실행"
summary_by: "ai"
builds_on: []
compares_with: []
related: []
datasets: []
tags: ["paper"]
---

# Seeing Sooner (QueueSpec)

## 한 줄
AI 안경의 VLM agent가 클라우드 응답을 기다리는 동안, 엣지 서버가 다음 tool call을 예측해 먼저 실행하고 결과를 미리 클라우드에 보내는 speculative execution 시스템이다.

## 요약
AI 안경의 질의 하나는 클라우드 VLM과 엣지 perception tool 사이를 평균 2.9번 오가고, 저자 측정에서 전체 지연의 73~99%가 클라우드 응답 대기였다. 기존 speculative 방식은 에이전트 하나가 자원을 독점한다고 가정해, 예측이 틀렸을 때 엣지 GPU와 클라우드를 함께 쓰는 다른 착용자가 떠안는 대기를 고려하지 않았다. QueueSpec은 직전 tool call과 과제 종류로 다음 호출을 예측해 엣지에서 먼저 실행하고, 결과가 일찍 나오면 다음 클라우드 turn을 미리 보낸다. 두 결정은 따로 판단하며, 다른 요청에 주는 대기를 queue price로 환산한 confidence threshold를 넘을 때만 실행한다. 화면에는 클라우드가 실제로 지정한 action과 이름·인자가 일치한 결과만 내보낸다. 네 과제와 VLM 네 개의 1,268개 에피소드를 Jetson Orin NX에서 재생한 실험에서, 착용자 8명 기준 평균 지연이 cloud-only 대비 43.5~58.2% 줄었다. RayNeo X3 Pro 실기 398쌍에서는 13.23초가 7.38초로 줄었다. 착용자 28명과 예측 오류 20% 주입 조건에서 가장 빠른 기준선 대비 개선은 6.9~8.9%로 작아진다.

## 핵심 정리

| 항목 | 내용 |
|---|---|
| 문제 | 클라우드 VLM agent의 turn마다 엣지가 놀며 기다리고, 기존 선실행은 공유 자원의 혼잡을 무시한다 |
| 입력 → 출력 | 안경 프레임과 질의, 직전 tool call → 미리 실행할 tool, 미리 보낼 cloud turn, 검증된 답 |
| 방법 | 이미지 없이 직전 호출로 다음 호출을 맞히는 predictor(Jetson CPU에서 1 ms 미만), tool launch와 cloud pre-issue를 따로 정하는 threshold, verify-before-display |
| 학습 | VLM은 학습하지 않는다. predictor만 기록된 호출로 맞추고 온라인 calibration |
| 평가 | 물건 찾기, 오목, 바둑, 보행 길안내 4개 과제. 클라우드 VLM 4종. trace replay 시뮬레이터, Jetson 실시간 실행, RayNeo X3 Pro 실기. 기준선 8개 구성(Speculative Actions, ISP, DSP, LLMCompiler 등) |
| 주요 결과 | 착용자 8명: cloud-only 대비 평균 지연 43.5~58.2% 감소. 28명·오류 20%: 두 모델에서 DSP 대비 6.9~8.9% 감소. 클라우드 replica 8개(이용률 약 99%): ISP 약 110초, QueueSpec 18.96초 |
| 공개 | 저자는 코드를 공개할 예정이라고 적었다(github.com/fangzr/QueueSpec). 데이터 공개는 언급 없음 |
| 한계 | 저자가 밝힌 한계 절 없음. 과제가 도구 순서가 정해진 4종이고, 답 품질은 물건 찾기에서만 따로 쟀다 (노트 작성자 의견) |

## 데이터셋
- 자체 수집: 4개 과제, VLM 4종의 에피소드 1,268개와 tool call 3,697개 기록. 공개 여부 미기재
- RayNeo X3 Pro로 찍은 실기 프레임: 398쌍 비교에 사용. 공개 여부 미기재

## 관계
- 비교: ISP, DSP, LLMCompiler — 볼트에 노트 없음. 같은 runtime에 결정 규칙만 바꿔 넣어 비교했다
- 같은 문제: LLM agent의 speculative tool execution 계열. 이 논문은 여러 착용자가 엣지와 클라우드를 나눠 쓰는 경우의 비용을 넣은 점이 다르다 (노트 작성자 의견)

## 왜 볼 만한가
- P5(에이전트)와 P7(웨어러블)에 닿는다. 안경 비서의 응답 지연을 다룬다. 클라우드 왕복이 지연의 대부분이라는 측정은 다른 안경 시스템 설계에도 기준이 된다.
- 공유 클라우드가 포화되면 무조건 선실행하는 방식이 cloud-only보다 5.6배 느려진다는 결과는, 선실행을 켜고 끄는 기준이 필요하다는 근거다 (노트 작성자 의견).
