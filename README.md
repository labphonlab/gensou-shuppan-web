# 語音出版 サイト

> **移転しました（2026-12-10）。** サイトは https://labphonlab.github.io/phonetics-library/ （リポジトリ `labphonlab/phonetics-library`）に移った。
> このリポジトリの HTML は、すべて新しい URL への転送ページに置き換えてある（`404.html` は残りのパスを引き継いで転送する）。
> `dl/` の ZIP と `assets/` は、初版に印刷された URL から届くように残している。ZIP を直すときは新旧の両方の `dl/` に同じファイルを置く。
> **`tools/build.py` は今後走らせない**（転送ページを上書きしてしまう）。サイトの更新は新しいリポジトリで行う。転送ページの生成元は `books/_shared/series/onseigaku-library/site-move/`。
> 以下は移転前の説明。

語音出版の公式サイト。叢書「音声学ライブラリ」・アプリ・サポート・お問い合わせ。
公開URL：https://labphonlab.github.io/gensou-shuppan-web/

（リポジトリ名と URL の `gensou-shuppan-web` は刊行済みの本に印刷されているので変えない）

- GitHub Pages がリポジトリをそのまま配信する（Pages 側のビルドはない）
- HTML は `tools/build.py` で生成し、生成物もコミットする。**生成されたページを手で直さない**
- 旧屋号「語音研究所」（goonresearch.jp）の書籍・アプリ・サポートは、このサイトが引き継いだ

## 更新の手順

```bash
python3 tools/build.py   # data/ と src/ から全ページを生成
python3 tools/check.py   # リンク切れ・旧屋号の残り・正本（works.yaml / series.yaml）との食い違い
python3 tools/serve.py   # http://localhost:8765/gensou-shuppan-web/ で確認
```

| 変えたいもの | 直す場所 |
|---|---|
| 既刊・続刊・アプリ・お知らせ | `data/catalog.json` |
| 書籍のサポートページ（正誤表・更新履歴） | `src/support.html`、`src/support-praat.html` |
| トップ・シリーズ・アプリ・会社概要・規約・フォーム | `tools/build.py` の各 `build_*` |
| 見た目 | `assets/style.css` |

### 掲載の決まり

- 書籍は**刊行を確認したものだけ**を既刊に載せる。書名・巻番号は goon-press `works.yaml` と
  `books/_shared/series/onseigaku-library/series.yaml` が正本。`check.py` が食い違いを警告する
- アプリは App Store で配信中のものだけを載せる。開発中のものは載せない
- 価格はストアの表示に任せ、サイトには書かない（改定のたびに古くなるため）
- 正誤は `src/support.html` の各巻の節に足し、ページ冒頭の「最終更新」の日付を直す

## お問い合わせの届き方

`/contact/` のフォームは、Google フォーム「電子書籍に関するお問い合わせ」（所有者 ishihara.takeshi@gmail.com）の
`formResponse` に送る。回答はフォームに溜まり、フォームの「回答」タブで**メール通知をオン**にしておくと
同じアドレスに通知が届く。

- 項目 ID（`entry.…`）は `tools/build.py` の `FORM` にある。Google フォームの質問を作り直すと ID が変わるので、
  そのときは `FORM` を直して再生成する。「お問い合わせの種類」の選択肢（内容への質問／誤字脱字のご報告／ご感想／その他）を
  変えるときは `TOPICS` の対応も直す（選択肢にない値は受け付けられない）
- ご用件・対象・バージョンなどは本文の先頭に【】付きでまとめて送る
- JavaScript が無効な環境では、フォームが Google フォームへ直接送信される（内容欄だけが届く）

## 構成

```
index.html                トップ（お知らせ・既刊・アプリ・ご依頼）
onseigaku-library/        叢書の紹介・既刊の詳細・続刊・巻番号変更のお知らせ
apps/                     アプリ一覧、speechscope/・sp4ev-lab/ に各サポート
support/                  書籍のサポート（praat/ は第1巻専用）
contact/                  お問い合わせ（thanks/ は送信後）
about/ privacy/ legal/    語音出版について・プライバシーポリシー・特定商取引法に基づく表記
dl/                       購入者限定素材ZIP・旧版互換ZIP（一覧は非公開）
data/catalog.json         掲載物の正本
src/                      手で書く本文の断片（先頭のコメントにパスと題）
tools/                    build.py・check.py・serve.py
assets/                   style.css・js/・covers/・og.png・favicon.svg
```

- 第1〜4巻のコードと Notebook は公開 GitHub リポジトリの `main` を正本とし、刊行時点の固定版を GitHub Release で提供する
- `dl/` は購入者限定にする必要がある素材だけを置く。コードや Notebook と混在させず、パスワード付きZIPにする
- 旧版書籍が参照する一体型ZIPは後方互換のため残すが、新版の正本にはしない
- 配色と書体はカバーに合わせてある。叢書と版元のサイトが別物に見えないようにするため
