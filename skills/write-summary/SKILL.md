---
name: write-summary
description: Use when writing or rewriting the short texts that go on the site (paper hook and summary, news and hands-on report titles and lines). Sets the rules for tone (~다 체), length, how to state numbers and who made a claim, and not copying sentences from the source. Every other collection and note skill follows these rules.
---

# Writing summaries (write-summary)

These are the rules for every short text that goes on the site (paper `hook` and `s`, news and hands-on report `title` and `pts`). The collection skills (`collect-papers`, `collect-news`) only decide how to pick items; **write the text according to this file**. Paper notes follow the `paper-note` skill, and deep-reading notes follow the `deep-note` skill.

Write the summaries themselves in Korean (평서문, ~다 체). The rules below describe how.

The reader is a researcher skimming research trends who wants to decide "should I read more of this?" within 10 seconds. So **what is new, and how trustworthy it is** must show first.

## 1. General

- Declarative style (~다): "~했다", "~한다", "~이다", "~라고 본다". Do not use the polite 해요체 (~요).
- Keep sentences short (about 80 characters per sentence). One thing per sentence.
- **Rewrite.** Do not copy or directly translate sentences from the source (abstract, article). No translationese: "본 논문은", "~을 제안한다", "~에 대해", "~하는 것이 가능하다".
- Keep technical terms in English, and gloss them briefly only the first time they appear: "diffusion LLM(여러 토큰을 한꺼번에 만드는 언어모델)".
- Use only numbers that are in the source, together with what they are compared against: "기존 에이전트보다 11.2점 높았다" (O) / "성능이 크게 올랐다" (X).
- Make clear who made the claim. If it is the authors' or company's own experiment, write "저자 실험에서", "회사 발표로는".
- No hype words: 획기적, 혁신적, 게임 체인저, 압도적, 최초 (even if the source says "first", state it as a claim, as in "처음이라고 주장한다").
- No expressions that read as AI-written: "주목하자", "핵심이다", "살펴보자", "~해 보자", "이는 중요한 의미를 가진다", "다양한 실험을 통해". The note checker (`epoche check`) catches some of them.
- This is a public site. Write only public information, and do not write opinions about what a particular company should do.

## 2. Papers

### hook (one phrase)

- A noun phrase saying what it does, about 25 characters. Write **what it does** rather than the method name.
- Good: "추가 학습 없이 일반 VLM을 실시간 영상 비서로", "말 꺼내기 어려운 의견을 MR 속 대리인이 대신 말해 준다"
- Bad: "StreamDLM 제안" (name only), "스트리밍 영상 이해를 위한 새로운 프레임워크" (fits any paper)

### s (summary, 3–5 sentences, 300–450 characters)

Order: **existing limitation → method → experimental setup → results → caveat**. Re-read the abstract, and write so that the reader knows "what was done, how, and how well it worked" without opening the source.

1. Existing limitation: one sentence on what the current approach cannot do and why that is a problem.
2. Method: the core idea, plus one more step on how it actually works (what it takes as input, what it does first and what later). If it differs from existing methods, say how. Do not list components.
3. Experimental setup: data and benchmark names, scale (N participants, number of videos, number of tasks), baselines.
4. Results: 1–2 key numbers, with what they are compared against. If the paper has no results, say what it built (dataset, benchmark, metric) and whether it is released.
5. If needed, a short caveat at the end: "16명 예비 실험이다", "저자 표기는 CoRL 2026 워크숍이지만 공식 목록에서는 아직 확인되지 않았다".

Do not invent examples or numbers that are not in the abstract. Do not repeat the same point to fill the length.

Good:
> VLM에 깊이 추정·추적 같은 도구를 붙인 공간 추론 에이전트는 도구를 부르는 코드를 한 번에 짜서, 중간에 틀려도 고치지 못했다. 이 연구는 도구를 한 번 부를 때마다 결과를 보고 다음 코드를 고쳐 쓰는 반복 방식으로 바꿨다. 추가 학습 없이 공간 추론 벤치마크 20개에서 기존 도구 사용 에이전트들과 비교했다. 평균 정확도 59.9%로 가장 강한 기존 에이전트보다 11.2점 높았다.

Bad (abstract translation, list of components, no evidence):
> 본 논문은 공간 추론을 위한 새로운 에이전트 프레임워크를 제안한다. 메모리 모듈, 도구 호출 모듈, 검증 모듈로 구성되며 다양한 벤치마크에서 우수한 성능을 보인다.

(The style is ~다 체, but it reads as a translated abstract, and it says neither what is new nor any number.)

## 3. News and hands-on reports

### title

- Who + what + the key number or date. 40–60 characters. You may chain a second fact with an ellipsis "…".
- Good: "SmartThings, Home Assistant 연동을 월 4.99달러 유료 API 플랜으로 전환… 기존 연동은 12월 15일 종료"
- For hands-on reports (social), prefix the type: "활용법: …", "후기: …", "토론: …"

### pts (2–5 items)

- Write so that the first line alone tells what happened (the site shows only the first line at first).
- From the next line on: who did what in what order, restrictions (price, region, conditions), dates.
- Last line: reactions or caveats (split community reaction, risks the coverage pointed out, unconfirmed parts).
- Hands-on reports focus on what real people did and experienced. Note the scale of the reaction (HN score, number of comments).

## 4. Check before publishing

- [ ] I did not copy sentences from the source (especially the first two sentences of the abstract)
- [ ] Every number has a comparison target or a unit
- [ ] The authors' or company's claims are kept apart from confirmed facts
- [ ] Only confirmed venue names are in `v` (unconfirmed labels go in the caveat at the end of the summary)
- [ ] The hook alone tells this paper apart from others
- [ ] The style is consistently ~다 체 (no 해요체 "~요" left)
- [ ] The paper summary includes how the method works, the experimental setup, and the result numbers
