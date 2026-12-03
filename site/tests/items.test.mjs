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
