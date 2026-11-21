# sitemap.md — サイトマップ

## 1. 構造
単一ページ + 補助ページ。URLは実装時に確定。

```
/                      日本語版(主)     ← 単一ページ(下記アンカー)
/en/                   English版(🟡 要承認。主要情報のみでも可)
/privacy/              個人情報・参加者一覧の取り扱い(必須。参加者一覧を出す場合)
/404
```

## 2. セクション順序

### 2.1 依頼文の順序(BRIEF)
Hero → About → Latest Research → Program → Invited Speakers → Participants → SOC/LOC → Venue & Access → Accommodation → Food & Drink → Registration → Footer

### 2.2 推奨する順序(🟡 要承認)
| # | アンカー | 展示室名 | 備考 |
|---|---|---|---|
| 0 | `#top` | Entrance(Hero) | |
| 1 | `#about` | Room 01 — Concept | |
| 2 | `#research` | Room 02 — Latest Research | **暗色の「暗室」**。明暗の切替で単調さを避ける |
| 3 | `#program` | Room 03 — Program | |
| 4 | `#speakers` | Room 04 — Speakers | |
| 5 | `#participants` | Room 05 — Participants | |
| 6 | `#register` | Room 06 — Registration | **後半から前へ移動**。内容に納得した直後に申し込める |
| 7 | `#guide` | Room 07 — Mizusawa Guide | Venue / Accommodation / Food を1章内の3小節に統合 |
| 8 | `#organizers` | Room 08 — Organizers | SOC/LOC |
| 9 | `#footer` | Exit | |

**変更理由(批判的検討)**
- 申込は「納得した直後」が最も押しやすい。後半の実用情報(宿・食)は登録後の関心なので後ろへ。
- Venue / Accommodation / Food は同じ問い「水沢でどう過ごすか」に答えるため1章にまとめ、3つ別セクションにするより縦スクロールの長さと意味の分断を減らせる。ナビ上は従来どおり個別アンカーでも飛べる。
- SOC/LOCは信頼の裏付けだが意思決定には後回しでよい。フッター直前へ。
- 変更を採用しない場合でも、デザイン・実装はアンカー単位の独立コンポーネントなので並べ替えは低コスト。

## 3. ナビゲーション
**デスクトップ**: 左上にワードマーク、右上に主要リンク(About / Research / Program / Speakers / Guide)+`Register`ボタン+JA/EN切替+メニューアイコン(全リンクのオーバーレイ)。スクロール中は細い固定ヘッダーに縮む。
**モバイル**: ワードマーク+`Register`+メニュー(フルスクリーン)。下部に固定のミニCTAは置かない(誤タップと画面占有を避ける)。
**現在位置表示**: 右端の細い縦の分散曲線(進捗)に章番号を表示。補助的で、無くても使える。

## 4. 各セクションの内部構造
| セクション | 内部構造 |
|---|---|
| Hero | タイトル / 日程・会場 / CTA×2 / カウントダウン / 視覚 |
| About | リード文 / 目的(3–5項目)/ 4テーマ / セッション構成(PDFの議論5項目) |
| Research | カード×N(横スクロール)/ 「投稿する」案内 |
| Program | Day1・Day2・Day3 タブ / セッション単位のブロック / Draft表示 |
| Speakers | 確定分のカード / 「依頼中」の枠は非表示または"Coming" |
| Participants | 件数 / 一覧(氏名・所属・ステージ)/ 同意についての注記 |
| Registration | 締切 / 手順 / フォームボタン(+必要なら埋込)/ よくある質問 |
| Guide | Venue(地図・交通)/ Stay / Eat & Drink / Excursion |
| Organizers | SOC・LOCの2列。役割は確認後 |
| Footer | 連絡先 / 共催・協力 / 関連リンク / プライバシー |

## 5. 公開フェーズ(🟡)
締切が近い(開催まで約2.5〜3か月)ため、段階公開を推奨する。
1. **Phase α(先行公開)**: Hero + About + Registration + 連絡先のみ。日程・会場確定後すぐ。
2. **Phase β**: Program(Draft)、確定済み講演者、Guide。
3. **Phase γ**: Latest Research、Participants、全体仕上げ。
