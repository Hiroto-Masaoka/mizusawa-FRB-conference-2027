# 高速電波バースト研究会 2027 公式サイト

FRB Workshop in Mizusawa(2027年2月、国立天文台 水沢VLBI観測所)の公式サイトです。
日本語が主、英語併記。依存なしの静的サイトで、費用ゼロで公開できます。

## 更新のしかた(コードを触る必要はありません)
1. `data/` の JSON を編集する
2. `python3 build.py` を実行する(Python 3 の標準ライブラリだけで動く)
3. `index.html` と `privacy/index.html` が更新される。そのまま commit して push する

| ファイル | 内容 |
|---|---|
| `data/event.json` | 日程・会場・締切・連絡先・登録フォームURL・ヒーロー写真 |
| `data/program.json` | 3日間のプログラム(講演者は承諾確認後に追加) |
| `data/speakers.json` | 招待講演者(所属・題目・写真は本人確認後に追加) |
| `data/research.json` | Latest Research。**ADS/arXiv/DOIで照合し `verified: true` にしたものだけ表示** |
| `data/organizers.json` | 世話人(SOC/LOCの区分は未定) |
| `data/participants.json` | 参加者一覧。**掲載に同意した人の name / affiliation / stage だけ** |
| `data/guide.json` | 宿泊・食事のリスト(Googleマップの place_id)。`verified: false` は表示されない |
| `data/updates.json` | 更新情報(フッター) |
| `data/credits.json` | 画像の出典(全画像に出典を明示する) |

## 日程が確定したら
`data/event.json` の `dateConfirmed` を `true` にし、`start` / `end`(YYYY-MM-DD)、`dateLabel`、`venue` を更新する。カウントダウンが自動で表示される。

## 公開してはならないもの
予算額・補助人数、科研費の応募状況、参加者のメールアドレスなど。`data/` と `docs/` にも入れないこと。

## 構成
- `build.py` … HTML生成  /  `src/` … CSS・JS(`assets/` にコピーされる)
- `docs/` … 設計ドキュメント(要件、デザインコンセプト、デザインシステムなど)
- 公開: GitHub Pages(Settings → Pages → Branch: main / root)
