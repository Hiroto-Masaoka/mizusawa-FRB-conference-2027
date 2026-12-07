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
 * うまく出ないときは、URLの末尾に ?debug=1 を付けて開くと、見出しと列の対応が分かります(個人情報は出ません)。
 * コードを直したときは、デプロイ → デプロイを管理 → 新バージョンで更新してください。
 */
function doGet(e) {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  var rows = sheet.getDataRange().getValues();
  var head = rows[0].map(String);
  // 質問名の先頭(または含まれる語)で列を探す。日本語・英語どちらの見出しでも見つかるようにしている
  function col(prefixes) {
    for (var i = 0; i < head.length; i++)
      for (var k = 0; k < prefixes.length; k++)
        if (head[i].indexOf(prefixes[k]) === 0) return i;
    return -1;
  }
  var cName = col(['氏名', 'Name']);
  var cAff = col(['所属機関', 'Affiliation']);
  var cTitle = col(['講演タイトル', 'Talk title']);
  var cOk = col(['参加者一覧', 'Listing']);
  var cPres = col(['発表の希望', 'Presentation']);
  function presenting(r) {
    // 講演タイトルがあり、「発表しない」と答えていない人は、発表者として載せる
    var t = cTitle >= 0 ? String(rows[r][cTitle]).trim() : '';
    var p = cPres >= 0 ? String(rows[r][cPres]).trim() : '';
    return t !== '' && p.indexOf('発表しない') !== 0 && !/^no presentation/i.test(p);
  }
  // 登録者は全員掲載する。「掲載を希望しない」にチェックした人だけ除く。
  // 以前の形式(掲載してよい / Yes、掲載しない / No)の回答も、そのまま扱う。
  function agreed(v) {
    var s = String(v).trim();
    if (s === '') return true;
    return s.indexOf('掲載してよい') === 0 || /^yes\b/i.test(s);
  }
  if (e && e.parameter && e.parameter.debug) {
    // 診断用: 見出しと「掲載」欄の回答の種類だけを返す(氏名などは返さない)
    var kinds = {};
    if (cOk >= 0) for (var q = 1; q < rows.length; q++) { var v = String(rows[q][cOk]); kinds[v] = (kinds[v] || 0) + 1; }
    return ContentService.createTextOutput(JSON.stringify({
      headers: head, columns: { name: cName, affiliation: cAff, title: cTitle, consent: cOk, presentation: cPres },
      rowCount: rows.length - 1, consentAnswers: kinds
    })).setMimeType(ContentService.MimeType.JSON);
  }
  var list = [], seen = {};
  if (cName >= 0 && cAff >= 0 && cOk >= 0) {
    for (var r = 1; r < rows.length; r++) {
      if (!agreed(rows[r][cOk])) continue;
      var name = String(rows[r][cName]).replace(/\s+/g, ' ').trim().slice(0, 80);
      var aff = String(rows[r][cAff]).replace(/\s+/g, ' ').trim().slice(0, 120);
      // 講演タイトルは発表者だけ。発表しない人のタイトル欄は、入力があっても載せない
      var title = (cTitle >= 0 && presenting(r)) ? String(rows[r][cTitle]).replace(/\s+/g, ' ').trim().slice(0, 200) : '';
      if (!name || seen[name + '|' + aff]) continue;
      seen[name + '|' + aff] = true;
      list.push({ name: name, affiliation: aff, title: title });
    }
  }
  return ContentService
    .createTextOutput(JSON.stringify({ updated: new Date().toISOString(), participants: list }))
    .setMimeType(ContentService.MimeType.JSON);
}
