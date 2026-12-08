/**
 * 高速電波バースト研究会 2027 参加登録フォームを作る Google Apps Script
 *
 * 使い方(1分):
 *   1. https://script.google.com を開き、「新しいプロジェクト」を作る
 *   2. 初期のコードを消して、このファイルの中身を貼り付ける
 *   3. 上のメニューで関数 createRegistrationForm を選び、「実行」を押す
 *   4. 初回だけ、Googleアカウントのアクセス許可を求められるので承認する
 *   5. 「実行ログ」に、公開用URL(参加者に配るもの)と編集用URL、回答スプレッドシートのURLが出る
 *   6. 公開用URLを data/event.json の registerUrl に入れ、python3 build.py → commit → push
 *
 * 回答(氏名・メールなど)は、実行したアカウントのスプレッドシートにだけ溜まる。
 * このリポジトリや data/ には入れないこと。
 */
function createRegistrationForm() {
  var form = FormApp.create('参加登録 / Registration — 高速電波バースト研究会 2027');

  form.setDescription(
    '高速電波バースト研究会:観測と理論による統合的理解と展望\n' +
    'FRB Workshop in Mizusawa\n' +
    '2027年2月17日(水)–19日(金) / February 17–19, 2027\n' +
    '国立天文台 水沢VLBI観測所(岩手県奥州市) / Mizusawa VLBI Observatory, NAOJ\n\n' +
    '参加費は無料です(懇親会は別途、会費6000円(学生3000円)程度を予定)。講演を希望する方は、タイトルと Abstract も入力してください。\n' +
    'Participation is free (the reception is separate; the fee is expected to be about JPY 6,000, students JPY 3,000). ' +
    'If you would like to give a talk, please also fill in the title and abstract.\n\n' +
    '入力いただいた情報は、研究会の運営と連絡だけに使います。' +
    'The information is used only to organize the workshop and contact participants.\n' +
    '連絡先 / Contact: hmasaoka@g.ecc.u-tokyo.ac.jp'
  );
  form.setConfirmationMessage('登録を受け付けました。ご案内は、入力いただいたメールアドレスにお送りします。 / Thank you. We will write to the email address you entered.');
  form.setAllowResponseEdits(true);
  form.setShowLinkToRespondAgain(false);

  form.addTextItem().setTitle('氏名 / Name').setRequired(true);
  form.addTextItem().setTitle('所属機関 / Affiliation').setRequired(true);
  form.addTextItem().setTitle('部局・研究室 / Department')
    .setHelpText('任意 / Optional');
  form.addTextItem().setTitle('役職・学年 / Position')
    .setHelpText('例:教授、研究員、博士課程2年 / e.g. Professor, Postdoc, PhD student (year)')
    .setRequired(true);

  var emailValidation = FormApp.createTextValidation()
    .setHelpText('メールアドレスの形式で入力してください / Please enter a valid email address')
    .requireTextIsEmail()
    .build();
  form.addTextItem().setTitle('Email').setValidation(emailValidation).setRequired(true);

  form.addMultipleChoiceItem().setTitle('参加の方法 / Attendance')
    .setChoiceValues(['現地(水沢) / In person', 'オンライン / Online'])
    .setRequired(true);

  form.addMultipleChoiceItem().setTitle('発表の希望 / Presentation')
    .setChoiceValues(['口頭発表 / Oral', 'ポスター発表 / Poster', '口頭・ポスターどちらでも / Either', '発表しない / No presentation'])
    .setRequired(true);

  form.addTextItem().setTitle('講演タイトル / Talk title')
    .setHelpText('発表する方のみ / Only if you will present.');
  form.addParagraphTextItem().setTitle('Abstract')
    .setHelpText('講演を希望する方のみ。プログラムへの掲載、ポスター/口頭発表の振り分け、旅費補助の判断材料として使用します。 / Only if you wish to give a talk. It will be used for the program, for assigning oral/poster presentations, and for deciding on travel support.');

  // 旅費補助の希望 → 「希望する」の人だけ、追加項目のセクションへ進む
  var travel = form.addMultipleChoiceItem().setTitle('旅費補助の希望 / Travel support')
    .setHelpText('補助には限りがあります。詳細と選考は、後日お知らせします。 / Support is limited; details will follow.')
    .setRequired(true);
  var travelPage = form.addPageBreakItem().setTitle('旅費補助の希望者への追加項目 / Additional questions for travel support');
  form.addTextItem().setTitle('所属機関の最寄り駅 / Nearest station to your institution').setRequired(true);
  form.addTextItem().setTitle('出張予定の日程 / Planned travel dates')
    .setHelpText('例:2月16日(火)–2月19日(金) / e.g. Feb 16 – Feb 19')
    .setRequired(true);
  form.addParagraphTextItem().setTitle('想定している経路 / Planned route')
    .setHelpText('旅費計算経路に間違いがないか参考にさせて頂きます。 / We will use this to check that the travel-cost route is correct.')
    .setRequired(true);
  form.addMultipleChoiceItem().setTitle('航空機による移動を含みますか / Does your trip include air travel?')
    .setChoiceValues(['含む / Yes', '含まない / No'])
    .setRequired(true);
  var restPage = form.addPageBreakItem().setTitle('その他 / Other');
  travel.setChoices([
    travel.createChoice('希望する / Yes'),
    travel.createChoice('希望しない / No', restPage),
    travel.createChoice('オンライン参加のため該当なし / Not applicable (online)', restPage)
  ]);

  form.addMultipleChoiceItem().setTitle('けやき会館(観測所の宿泊施設)の希望 / Keyaki Kaikan (observatory guest house)')
    .setHelpText('人数に限りがあるため、旅費補助を受ける方と学生を優先します。 / Space is limited; priority goes to participants with travel support and to students.')
    .setChoiceValues(['希望する / Yes', '希望しない / No', 'オンライン参加のため該当なし / Not applicable (online)'])
    .setRequired(true);

  form.addMultipleChoiceItem().setTitle('懇親会への参加希望 / Reception')
    .setHelpText('1日目(2月17日)18:30–20:30、鬼剣舞水沢店。会費は6000円(学生3000円)程度を予定しています。 / Day 1 (Feb 17), 18:30–20:30, Onikenbai Mizusawa. The fee is expected to be about JPY 6,000 (students JPY 3,000).')
    .setChoiceValues(['参加したい / Yes', '参加しない / No', '未定 / Undecided'])
    .setRequired(true);

  // 登録者は全員、参加者一覧に氏名・所属を掲載する。希望しない人だけチェックする
  form.addCheckboxItem().setTitle('参加者一覧への掲載 / Participant list')
    .setHelpText('登録された方の氏名・所属は、ウェブサイトの参加者一覧に掲載します(メールアドレスは載せません)。 / The names and affiliations of registrants are listed on the website (never your email).')
    .setChoiceValues(['参加者リストに名前の掲載を希望しない場合はチェックしてください。(Please check this box if you do not wish to have your name listed in the participant list.)']);

  // 回答をスプレッドシートに集める(実行したアカウントのドライブに作られる)
  var sheet = SpreadsheetApp.create('FRB Workshop 2027 — 参加登録の回答');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('公開用URL(参加者に配る): ' + form.getPublishedUrl());
  Logger.log('編集用URL: ' + form.getEditUrl());
  Logger.log('回答スプレッドシート: ' + sheet.getUrl());
}
