// node --test site/tests/
// inbox.js는 브라우저용 일반 스크립트라서, 브라우저처럼 전역에서 실행해 Inbox를 꺼낸다.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const ctx = {};
vm.runInNewContext(readFileSync(new URL("../inbox.js", import.meta.url), "utf8"), ctx);
const { noteName, noteBody, inboxURL } = ctx.Inbox;
const TODAY = "2026-12-03";

const paper = (o) => ({ t: "Title", au: "Kim, Lee", v: "CHI 2026", hook: "한 줄", s: "요약 문장", url: "https://arxiv.org/abs/2606.04970v2", id: "x1", ...o });

test("arxiv 링크는 버전을 뺀 arXiv 번호가 이름", () => {
  assert.equal(noteName(paper({})), "2606.04970");
});

test("DOI 링크는 마지막 / 뒤가 이름", () => {
  assert.equal(noteName(paper({ url: "https://doi.org/10.1145/3654777.3676350" })), "3654777.3676350");
});

test("arXiv도 DOI도 아니면 id, 파일 이름에 못 쓰는 글자는 뺌", () => {
  assert.equal(noteName(paper({ url: "https://example.com/p", id: 'a/b:c#d"e' })), "abcde");
});

test("특수문자 제목도 머리말 한 줄의 올바른 문자열", () => {
  const body = noteBody(paper({ t: 'A & B: "x" #1\n' }), TODAY);
  assert.ok(body.startsWith("---\ntype: \"paper\"\n"));
  assert.ok(body.includes('\ntitle: "A & B: \\"x\\" #1\\n"\n'));
  assert.ok(body.includes('\narxiv: "2606.04970"\n'));
  assert.ok(body.includes('\nstatus: "inbox"\n'));
  assert.ok(body.includes('\nadded: "2026-12-03"\n'));
  assert.ok(body.includes('\nvenue_verified: false\n'));
  assert.ok(body.includes('\ntags: ["paper"]\n'));
  assert.ok(body.includes("\n## 한 줄\n\n한 줄\n"));
  assert.ok(body.includes("\n## 요약\n\n요약 문장\n"));
  assert.ok(body.trimEnd().endsWith("## 내 메모"));
});

test("arXiv가 아니면 arxiv 필드는 빈 문자열", () => {
  const body = noteBody(paper({ url: "https://doi.org/10.1145/1.2" }), TODAY);
  assert.ok(body.includes('\narxiv: ""\n'));
});

test("담기 링크는 기본 볼트 받은함, 공백·#·줄바꿈 인코딩", () => {
  const u = inboxURL(paper({ t: 'A & B #1\nx' }), TODAY);
  assert.ok(u.startsWith("obsidian://new?vault=Research&file="));
  assert.ok(!/[ #\n]/.test(u));
  const q = new URLSearchParams(u.slice("obsidian://new?".length));
  assert.equal(q.get("file"), "papers/_inbox/2606.04970");
  assert.equal(q.get("content"), noteBody(paper({ t: 'A & B #1\nx' }), TODAY));
});

test("setTarget으로 볼트와 폴더를 바꾼다 (끝 / 없어도 붙인다)", () => {
  ctx.Inbox.setTarget("My Vault", "Paper/받은함");
  const q = new URLSearchParams(inboxURL(paper({}), TODAY).slice("obsidian://new?".length));
  assert.equal(q.get("vault"), "My Vault");
  assert.equal(q.get("file"), "Paper/받은함/2606.04970");
  ctx.Inbox.setTarget("", "");
  assert.ok(inboxURL(paper({}), TODAY).startsWith("obsidian://new?vault=Research&file=papers%2F_inbox%2F"));
});

test("점만 있거나 빈 이름은 안전한 대체 이름", () => {
  for (const id of ["..", ".", "", "  "]) {
    const n = noteName(paper({ url: "https://example.com/p", id }));
    assert.match(n, /^[\w.\-가-힣]+$/);
    assert.ok(!/^\.+$/.test(n));
  }
});

test("이름에 .. 이 남지 않음", () => {
  assert.ok(!noteName(paper({ url: "https://example.com/p", id: "a..b/../c" })).includes(".."));
});

test("arXiv 번호는 arxiv.org 호스트에서만", () => {
  assert.equal(noteName(paper({ url: "https://evil.example/arxiv.org/abs/2606.04970", id: "x9" })), "x9");
  assert.equal(noteName(paper({ url: "https://www.arxiv.org/pdf/2606.04970v1" })), "2606.04970");
});

test("본문에 코드 블록·Templater 구문이 살아남지 않음", () => {
  const body = noteBody(paper({ hook: "```dataviewjs\nx\n```", s: "<% tp.file.title %>\n---\nfoo" }), TODAY);
  const tail = body.slice(body.indexOf("## 한 줄"));
  assert.ok(!tail.includes("```"));
  assert.ok(!tail.includes("<%"));
  assert.ok(!/\n---\n/.test(tail));
});

test("물결 코드 블록, 겹친 Templater 구문, 들여쓴 코드도 살아남지 않음", () => {
  const body = noteBody(paper({ hook: "~~~dataviewjs\nx\n~~~", s: "<<%% tp.x %%>>\n    indented code\n\t탭 들여쓰기" }), TODAY);
  const tail = body.slice(body.indexOf("## 한 줄"));
  assert.ok(!tail.includes("~~~"));
  assert.ok(!tail.includes("<%"));
  assert.ok(!tail.includes("%>"));
  assert.ok(!/\n[ \t]+\S/.test(tail));
});

test("평범한 퍼센트·꺾쇠 글은 그대로", () => {
  const body = noteBody(paper({ s: "성공률이 15%에서 65%로, 지연 <100ms" }), TODAY);
  assert.ok(body.includes("성공률이 15%에서 65%로, 지연 <100ms"));
});

test("깊게 겹친 <%도 한 번에 정리, 긴 글은 잘라서 빠르게", () => {
  const deep = "<".repeat(20000) + "%".repeat(20000) + ">".repeat(20000);
  const t0 = Date.now();
  const body = noteBody(paper({ s: deep + "~~~~~~`" }), TODAY);
  assert.ok(Date.now() - t0 < 200);
  const tail = body.slice(body.indexOf("## 요약"));
  assert.ok(!tail.includes("<%") && !tail.includes("%>") && !tail.includes("~~~") && !tail.includes("`"));
  assert.ok(tail.length < 4100);
});

test("물결 하나(28~44일)는 그대로", () => {
  assert.ok(noteBody(paper({ s: "28~44일 동안" }), TODAY).includes("28~44일 동안"));
});

test("머리말 값에도 Templater 구문이 남지 않음", () => {
  const evil = "x <%* tR += 1 %> <<%%= y %%>> `$= z`";
  const body = ctx.Inbox.noteBody({ t: evil, au: evil + ", B", v: evil, url: "https://a.b/" + evil, hook: evil, s: evil }, "2026-12-30");
  assert.ok(!/<%|%>|`/.test(body), body);
  for (const e of ["<`%* tR += 1 %`>", "%<%>", "<`<`%`%= x"]) {
    const b = ctx.Inbox.noteBody({ t: e, au: e, v: e, url: e, hook: e, s: e }, "2026-12-30");
    assert.ok(!/<%|`/.test(b), b);
    assert.ok(!/%>/.test(b.split("\n---\n")[0]), b);
  }
});
