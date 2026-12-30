/* 논문 항목 → Obsidian 받은함(_inbox) 노트를 만드는 obsidian://new 링크.
   머리말 필드는 epoche add와 같다. 라이선스·학회 확인·피규어는 나중에 epoche로 채운다.
   볼트·폴더는 config.json의 "inbox"에서 setTarget으로 바꾼다. */
(function (g) {
  var DEF_VAULT = "Research", DEF_FOLDER = "papers/_inbox/";
  var VAULT = DEF_VAULT, FOLDER = DEF_FOLDER;
  var setTarget = function (vault, folder) {
    VAULT = String(vault || "") || DEF_VAULT;
    var f = String(folder || "").replace(/^\/+/, "");
    FOLDER = f ? f.replace(/\/*$/, "/") : DEF_FOLDER;
  };
  var arxivId = function (url) { var m = String(url || "").match(/^https?:\/\/(?:www\.)?arxiv\.org\/(?:abs|pdf|html)\/(\d{4}\.\d{4,5})/); return m ? m[1] : ""; };
  var hash = function (s) { var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h.toString(36); };
  /* 파일 이름: 글자·숫자·한글·. - _ 만, ".." 없음, 앞뒤 점 없음. 비면 링크로 만든 대체 이름 */
  var clean = function (s, d) {
    var n = String(s || "").replace(/\s+/g, "-").replace(/[^\w.\-가-힣]/g, "").replace(/\.{2,}/g, ".").replace(/^[.\-]+|[.\-]+$/g, "");
    return n || "paper-" + hash(String(d.url || "") + String(d.t || ""));
  };
  var noteName = function (d) {
    var a = arxivId(d.url);
    if (a) return a;
    var m = String(d.url || "").match(/^https?:\/\/(?:dx\.)?doi\.org\/.+\/([^\/?#]+)$/);
    return clean(m ? m[1] : d.id, d);
  };
  /* 본문 글: 코드 블록(dataviewjs 등), Templater 구문, 머리말 구분선이 살아나지 않게 */
  /* 한 번에(선형 시간) 정리: 길이 4000자 제한, 백틱 전부(인라인 `$=` 쿼리 포함),
     물결 3개 이상 묶음은 하나로, <…%… / …%…> 묶음 통째 삭제(앞뒤가 다시 붙어 <%가 되지 않음),
     줄 앞 들여쓰기와 --- 줄 제거 */
  var text = function (s) {
    return String(s || "").slice(0, 4000).replace(/`+/g, "").replace(/~{3,}/g, "~").replace(/<+%+|%+>+/g, "")
      .replace(/^[ \t]+/gm, "").replace(/^-{3,}\s*$/gm, "");
  };
  /* 머리말 값도 Templater 구문·인라인 쿼리가 살아나지 않게 (제목·저자는 밖에서 온 글이다) */
  var q = function (v) {
    var s = v == null ? "" : String(v).slice(0, 4000).replace(/`+/g, ""), p; // 백틱을 먼저: 나중에 지우면 <`%가 <%로 붙는다
    do { p = s; s = s.replace(/<+%+|%+>+/g, ""); } while (s !== p);
    return JSON.stringify(s);
  };
  var authors = function (au) { return "[" + String(au || "").split(/\s*,\s*/).filter(Boolean).map(q).join(", ") + "]"; };
  var noteBody = function (d, today) {
    return "---\n" + [
      "type: " + q("paper"), "arxiv: " + q(arxivId(d.url)), "title: " + q(d.t), "authors: " + authors(d.au),
      "venue: " + q(d.v), "venue_verified: false", "url: " + q(d.url), "status: " + q("inbox"),
      "added: " + q(today), "hook: " + q(d.hook), 'tags: ["paper"]'
    ].join("\n") + "\n---\n\n## 한 줄\n\n" + text(d.hook) + "\n\n## 요약\n\n" + text(d.s) + "\n\n## 내 메모\n";
  };
  var inboxURL = function (d, today) {
    return "obsidian://new?vault=" + encodeURIComponent(VAULT) + "&file=" + encodeURIComponent(FOLDER + noteName(d)) +
      "&content=" + encodeURIComponent(noteBody(d, today));
  };
  g.Inbox = { noteName: noteName, noteBody: noteBody, inboxURL: inboxURL, setTarget: setTarget };
})(this);
