// node --test site/tests/items.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const ctx = {};
vm.runInNewContext(readFileSync(new URL("../items.js", import.meta.url), "utf8"), ctx);
const { cleanItems, safeUrl } = ctx.Items;

test("배열이 아니면 빈 목록", () => {
  for (const j of [null, undefined, {}, "x", 3]) assert.equal(cleanItems(j).length, 0);
});

test("null·숫자·문자열 항목은 버리고 객체만 남김", () => {
  const out = cleanItems([null, 1, "a", { d: "2026-12-01" }, [1]]);
  assert.equal(out.length, 1);
  assert.equal(out[0].d, "2026-12-01");
});

test("pts가 배열이 아니면 배열로 고침", () => {
  const [a, b, c] = cleanItems([{ pts: "한 줄" }, { pts: null }, { pts: ["x", 2, null] }]);
  assert.deepEqual([...a.pts], ["한 줄"]);
  assert.deepEqual([...b.pts], []);
  assert.deepEqual([...c.pts], ["x", "2"]);
});

test("링크는 http(s)만, 나머지는 #", () => {
  assert.equal(safeUrl("https://arxiv.org/abs/1"), "https://arxiv.org/abs/1");
  assert.equal(safeUrl("http://a.b/"), "http://a.b/");
  assert.equal(safeUrl("javascript:alert(1)"), "#");
  assert.equal(safeUrl(" JavaScript:alert(1)"), "#");
  assert.equal(safeUrl("data:text/html,x"), "#");
  assert.equal(safeUrl(undefined), "#");
});

const { matchQuery } = ctx.Items;

test("matchQuery: every word must appear, in any order", () => {
  const t = "ALIVE: Making Streaming Video Models Interactive 맡긴 일을 기억하는 영상 LLM";
  assert.equal(matchQuery(t, "alive"), true);
  assert.equal(matchQuery(t, "streaming interactive"), true);
  assert.equal(matchQuery(t, "interactive  ALIVE"), true);
  assert.equal(matchQuery(t, "영상 기억"), true);
  assert.equal(matchQuery(t, "streaming robot"), false);
});

test("matchQuery: punctuation in title or query does not block a match", () => {
  const t = "Real-Time Egocentric Assistant: A Benchmark";
  assert.equal(matchQuery(t, "real time"), true);
  assert.equal(matchQuery(t, "real-time assistant"), true);
  assert.equal(matchQuery(t, "assistant:"), true);
});

test("matchQuery: empty query matches everything", () => {
  assert.equal(matchQuery("anything", ""), true);
  assert.equal(matchQuery("anything", "   "), true);
});

const { listFile, mergeList } = ctx.Items;

test("공유 목록 파일: 아는 데이터 파일만, 설정으로 끌 수 있음", () => {
  assert.equal(listFile({ group: "papers", file: "data/papers-etc.json" }), "list/papers.json");
  assert.equal(listFile({ group: "papers", file: "data/papers-chi.json" }), "list/papers-chi.json");
  assert.equal(listFile({ group: "papers", file: "data/papers-mine.json" }), "");
  assert.equal(listFile({ file: "feed.json" }), "list/feed.json");
  assert.equal(listFile({ file: "social.json" }), "list/social.json");
  assert.equal(listFile({ file: "data/startups.json" }), "list/startups.json");
  assert.equal(listFile({ file: "feed.json" }, false), "");
  assert.equal(listFile({ group: "papers", file: "data/papers-etc.json" }, false), "");
});

test("공유 목록 합치기: 내 항목은 그대로 두고 없는 것만 뒤에 붙임", () => {
  const mine = [{ t: "A: One", url: "https://arxiv.org/abs/2601.00001", hook: "내 설명" }, { t: "B", url: "https://doi.org/10.1/b" }];
  const out = mergeList(mine, [
    { t: "A renamed", url: "https://arxiv.org/pdf/2601.00001v2" }, // 같은 arXiv 번호
    { t: "b", url: "https://openreview.net/x" },                   // 같은 제목
    { t: "C", url: "https://arxiv.org/abs/2601.00002" },
    { t: "C again", url: "https://arxiv.org/abs/2601.00002" },     // 목록 안 중복
  ]);
  assert.deepEqual([...out].map(d => d.t), ["A: One", "B", "C"]);
  assert.equal(out[0], mine[0]);
  assert.equal(out[2]._bare, true);
  assert.equal(mine.length, 2);
});

test("공유 목록이 없으면 내 항목만", () => {
  assert.equal(mergeList([{ t: "A" }], null).length, 1);
});

test("저장소의 전체 목록이 빠짐없이 화면에 들어감", () => {
  const load = f => JSON.parse(readFileSync(new URL("../" + f, import.meta.url), "utf8"));
  const cfg = load("config.json");
  for (const t of cfg.tabs.filter(t => t.group === "papers")) {
    const list = load(listFile(t));
    const key = d => d.t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "");
    const shown = [...mergeList([], list)].map(key);
    assert.deepEqual([...new Set(list.map(key))].filter(k => !shown.includes(k)), [], t.key); // 빠진 제목 없음
    assert.equal(new Set(shown).size, shown.length, t.key);                                    // 같은 제목 두 번 없음
  }
});

test("뉴스·사용기·스타트업도 빠짐없이 들어가고 제목이 있음", () => {
  const load = f => JSON.parse(readFileSync(new URL("../" + f, import.meta.url), "utf8"));
  for (const t of load("config.json").tabs.filter(t => !t.group)) {
    const list = load(listFile(t)), out = [...mergeList(cleanItems(load(t.file)), list)];
    const key = d => t.kind === "startup" ? d.nm : d.url; // 스타트업은 링크가 겹칠 수 있다
    const keys = new Set(out.map(key));
    assert.deepEqual(list.filter(d => !keys.has(key(d))), [], t.key);
    assert.equal(keys.size, out.length, t.key);
    assert.deepEqual(list.filter(d => !(t.kind === "feed" ? d.title : d.nm)), [], t.key);
  }
});
