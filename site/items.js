/* 데이터 파일 정리: 잘못된 항목 하나가 화면 전체를 깨뜨리지 않게 한다.
   feed.json·social.json은 클라우드 작업이 써서 형식이 어긋날 수 있다. */
(function (g) {
  var cleanItems = function (j) {
    if (!Array.isArray(j)) return [];
    return j.filter(function (d) { return d && typeof d === "object" && !Array.isArray(d); }).map(function (d) {
      if (d.pts != null && !Array.isArray(d.pts)) d.pts = [String(d.pts)];
      else if (d.pts == null && "pts" in d) d.pts = [];
      else if (Array.isArray(d.pts)) d.pts = d.pts.filter(function (p) { return p != null; }).map(String);
      return d;
    });
  };
  var safeUrl = function (u) { var s = String(u == null ? "" : u).trim(); return /^https?:\/\//i.test(s) ? s : "#"; };
  // 검색: 낱말마다 따로 찾는다(순서 무관, 모두 있어야 함). 문장부호는 띄어쓰기로 본다.
  var norm = function (s) { return String(s == null ? "" : s).toLowerCase().replace(/[\-\u2010-\u2015:;,.!?'"()\[\]{}/_|·]/g, " "); };
  var matchQuery = function (text, q) {
    var words = norm(q).split(/\s+/).filter(Boolean);
    if (!words.length) return true;
    var t = norm(text);
    return words.every(function (w) { return t.indexOf(w) !== -1; });
  };
  /* 공유 목록(list/): 내 데이터에 아직 없는 논문·스타트업·뉴스·사용기를 제목과 링크만으로 보여 준다.
     site/list는 ../list를 가리키는 링크다. config.json에 "showList": false면 끈다. */
  var LIST = { "data/papers-etc.json": "list/papers.json", "data/papers-tap.json": "list/papers-tap.json",
    "data/papers-chi.json": "list/papers-chi.json", "data/papers-siggraph.json": "list/papers-siggraph.json",
    "data/startups.json": "list/startups.json", "feed.json": "list/feed.json", "social.json": "list/social.json" };
  var listFile = function (tab, on) { return on !== false && LIST[tab.file] || ""; };
  var keysOf = function (d) {
    if (d.nm) return ["n:" + String(d.nm).trim().toLowerCase()]; // 스타트업은 여러 곳이 같은 소개 페이지를 링크하므로 이름으로 구분
    var u = String(d.url || ""), a = u.match(/arxiv\.org\/(?:abs|pdf|html)\/(\d{4}\.\d{4,5})/);
    var t = String(d.t || "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ""); // 따옴표 모양·띄어쓰기 차이는 무시
    return [a ? "a:" + a[1] : u && "u:" + u, t && "t:" + t].filter(Boolean);
  };
  var mergeList = function (mine, list) {
    var have = {}, out = mine.slice();
    var mark = function (d) { keysOf(d).forEach(function (k) { have[k] = true; }); };
    mine.forEach(mark);
    cleanItems(list).forEach(function (d) {
      if (keysOf(d).some(function (k) { return have[k]; })) return;
      mark(d); d._bare = true; out.push(d);
    });
    return out;
  };
  g.Items = { cleanItems: cleanItems, safeUrl: safeUrl, matchQuery: matchQuery, listFile: listFile, mergeList: mergeList };
})(this);
