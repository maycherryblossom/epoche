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
  g.Items = { cleanItems: cleanItems, safeUrl: safeUrl, matchQuery: matchQuery };
})(this);
