/**
 * 参加者一覧を、サイトへ自動で渡す Google Apps Script(回答スプレッドシートに付ける)
 *
 * 渡すのは、登録者のうち「掲載を希望しない」にチェックしていない人の氏名・所属と、そのうち発表する人の講演タイトルだけです。メールアドレスなどは出ません。
 *
 * 設定(初回だけ):
 *   1. 登録フォームの回答スプレッドシートを開く → 拡張機能 → Apps Script
 *   2. このファイルの中身を貼り付けて保存
 *   3. デプロイ → 新しいデプロイ → 種類「ウェブアプリ」
 *        次のユーザーとして実行: 自分 / アクセスできるユーザー: 全員
 *   4. 表示される「ウェブアプリのURL」を data/participants.json の endpoint に入れ、
 *      python3 build.py → commit → push
 *   以後は、フォームに回答が入るたびに、サイトの参加者一覧が自動で変わります。
 *
 * 掲載の取り下げ: 回答スプレッドシートで、その人の「掲載」欄を「掲載しない」に直す
 *   (または行を削除する)と、すぐ消えます。
 * 質問名は「氏名」「所属機関」「講演タイトル」「参加者一覧…」(または英語の Name / Affiliation / Talk title / Listing)で始まるものを探します。
 * 出力の v が 2026-12-08b なら最新版が反映されています(古い場合は新バージョンでデプロイし直し)。
 * 診断: Apps Script エディタで doGet を実行しても確認できます。
 * コードを直したときは、デプロイ → デプロイを管理 → 新バージョンで更新してください。
 */
var VERSION = '2026-12-08b';
function doGet(e) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  // 回答のシートは、見出しに「氏名」または Name がある最初のシートを使う(先頭シートとは限らないため)
  var sheet = null, rows = [], head = [];
  var sheets = ss.getSheets();
  for (var si = 0; si < sheets.length && !sheet; si++) {
    var v0 = sheets[si].getDataRange().getValues();
    if (!v0.length) continue;
    var h0 = v0[0].map(String);
    for (var hi = 0; hi < h0.length; hi++)
      if (h0[hi].indexOf('氏名') === 0 || h0[hi].indexOf('Name') === 0) { sheet = sheets[si]; rows = v0; head = h0; break; }
  }
  if (!sheet) return out({ v: VERSION, updated: new Date().toISOString(), participants: [], error: 'response sheet not found' });
  function cols(prefixes) {
    var r = [];
    for (var i = 0; i < head.length; i++)
      for (var k = 0; k < prefixes.length; k++)
        if (head[i].indexOf(prefixes[k]) === 0) { r.push(i); break; }
    return r;
  }
  function first(prefixes) { var c = cols(prefixes); return c.length ? c[0] : -1; }
  var cName = first(['氏名', 'Name']);
  var cAff = first(['所属機関', 'Affiliation']);
  var cTitle = first(['講演タイトル', 'Talk title']);
  var cPres = first(['発表の希望', 'Presentation']);
  var cOkAll = cols(['参加者一覧', 'Listing', 'Participant list']); // 質問を作り直した場合に備え、該当する列をすべて見る
  function presenting(r) {
    var t = cTitle >= 0 ? String(rows[r][cTitle]).trim() : '';
    var p = cPres >= 0 ? String(rows[r][cPres]).trim() : '';
    return t !== '' && p.indexOf('発表しない') !== 0 && !/^no presentation/i.test(p);
  }
  // 登録者は全員掲載する。次のどれかの回答があるときだけ除く:
  //   新形式: 「掲載を希望しない」「do not wish」にチェックした
  //   旧形式: 「掲載しない」「No」と答えた
  function optedOut(r) {
    for (var i = 0; i < cOkAll.length; i++) {
      var s = String(rows[r][cOkAll[i]]).trim();
      if (s === '') continue;
      if (s.indexOf('希望しない') >= 0 || /do not wish/i.test(s) || s.indexOf('掲載しない') === 0 || /^no\b/i.test(s)) return true;
    }
    return false;
  }
  if (e && e.parameter && e.parameter.debug) {
    var kinds = {};
    for (var j = 0; j < cOkAll.length; j++)
      for (var q = 1; q < rows.length; q++) { var k2 = cOkAll[j] + ':' + String(rows[q][cOkAll[j]]); kinds[k2] = (kinds[k2] || 0) + 1; }
    return out({ v: VERSION, sheet: sheet.getName(), headers: head, rowCount: rows.length - 1, consentAnswers: kinds });
  }
  var list = [], seen = {};
  if (cName >= 0 && cAff >= 0) {
    for (var r = 1; r < rows.length; r++) {
      if (optedOut(r)) continue;
      var name = String(rows[r][cName]).replace(/\s+/g, ' ').trim().slice(0, 80);
      var aff = String(rows[r][cAff]).replace(/\s+/g, ' ').trim().slice(0, 120);
      var title = (cTitle >= 0 && presenting(r)) ? String(rows[r][cTitle]).replace(/\s+/g, ' ').trim().slice(0, 200) : '';
      if (!name || seen[name + '|' + aff]) continue;
      seen[name + '|' + aff] = true;
      list.push({ name: name, affiliation: aff, title: title });
    }
  }
  return out({ v: VERSION, updated: new Date().toISOString(), participants: list });
}
function out(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
