/**
 * 参加者一覧を、サイトへ自動で渡す Google Apps Script(回答スプレッドシートに付ける)
 *
 * 渡すのは「掲載してよい」と答えた人の氏名・所属・講演タイトルだけです。メールアドレスなどは出ません。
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
 * 質問名は「氏名」「所属機関」「講演タイトル」「参加者一覧への…」で始まるものを探します(後ろは変えてよい)。
 * コードを直したときは、デプロイ → デプロイを管理 → 新バージョンで更新してください。
 */
function doGet() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  var rows = sheet.getDataRange().getValues();
  var head = rows[0].map(String);
  function col(prefix) {
    for (var i = 0; i < head.length; i++) if (head[i].indexOf(prefix) === 0) return i;
    return -1;
  }
  var cName = col('氏名'), cAff = col('所属機関'), cTitle = col('講演タイトル'), cOk = col('参加者一覧への');
  var list = [], seen = {};
  if (cName >= 0 && cAff >= 0 && cOk >= 0) {
    for (var r = 1; r < rows.length; r++) {
      if (String(rows[r][cOk]).indexOf('掲載してよい') !== 0) continue;
      var name = String(rows[r][cName]).replace(/\s+/g, ' ').trim().slice(0, 80);
      var aff = String(rows[r][cAff]).replace(/\s+/g, ' ').trim().slice(0, 120);
      var title = cTitle >= 0 ? String(rows[r][cTitle]).replace(/\s+/g, ' ').trim().slice(0, 200) : '';
      if (!name || seen[name + '|' + aff]) continue;
      seen[name + '|' + aff] = true;
      list.push({ name: name, affiliation: aff, title: title });
    }
  }
  return ContentService
    .createTextOutput(JSON.stringify({ updated: new Date().toISOString(), participants: list }))
    .setMimeType(ContentService.MimeType.JSON);
}
