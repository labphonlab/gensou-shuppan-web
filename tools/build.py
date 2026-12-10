#!/usr/bin/env python3
"""言叢出版サイトの生成スクリプト。

GitHub Pages はビルドせずに配信する。このスクリプトは手元で実行し、生成した HTML を
そのままコミットする（配信の仕組みは変えない）。

  python3 tools/build.py        # すべてのページを生成する
  python3 tools/check.py        # リンクと掲載物の突き合わせ

掲載物（書籍・アプリ・お知らせ）は data/catalog.json、長い本文は src/*.html に置く。
ヘッダー・フッター・head はここで一括して組むので、各ページに手で書かない。
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://labphonlab.github.io/gensou-shuppan-web/"
CAT = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))

# お問い合わせフォームの送信先（Google フォーム。所有者 = 言叢出版の窓口アカウント）。
# 項目 ID はフォームを作り直したら変わる。変えたら tools/check.py の FORM_FIELDS も直す。
FORM = {
    "action": "https://docs.google.com/forms/d/e/1FAIpQLSdLhgWZYnkLQAb0KRtTE2rfhNnPIqi91j2bmAsXGkMmW2fY2g/formResponse",
    "view": "https://docs.google.com/forms/d/e/1FAIpQLSdLhgWZYnkLQAb0KRtTE2rfhNnPIqi91j2bmAsXGkMmW2fY2g/viewform",
    "name": "entry.101981718",
    "email": "entry.760952157",
    "subject": "entry.782726827",
    "type": "entry.2138943340",
    "body": "entry.1105158597",
}

NAV = [
    ("onseigaku-library/", "書籍"),
    ("apps/", "アプリ"),
    ("support/", "サポート"),
    ("about/", "言叢出版について"),
]

e = html.escape


def ver(asset: str) -> str:
    """キャッシュに古い CSS・JS が残らないよう、中身のハッシュを付ける。"""
    return hashlib.sha1((ROOT / asset).read_bytes()).hexdigest()[:8]


def rel(path: str) -> str:
    """出力先のパスから、サイトの根への相対パスを返す。"""
    depth = path.count("/")
    return "../" * depth


def page(path: str, *, title: str, description: str, body: str, current: str | None = None,
         noindex: bool = False, extra_head: str = "", scripts: str = "") -> None:
    root = rel(path)
    full_title = f"{title}｜言叢出版" if title != "言叢出版" else "言叢出版 — 音声学の専門書とアプリ"
    url = SITE + (path[:-len("index.html")] if path.endswith("index.html") else path)
    nav = "".join(
        f'<li><a href="{root}{href}"{" aria-current=\"page\"" if current == href else ""}>{label}</a></li>'
        for href, label in NAV
    )
    cta_cur = ' aria-current="page"' if current == "contact/" else ""
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    doc = f"""<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="言叢出版">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10161C">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@500;700&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<link rel="stylesheet" href="{root}assets/style.css?v={ver('assets/style.css')}">
{extra_head}</head><body>
<a class="skip" href="#main">本文へ移動</a>
<header class="site"><div class="wrap">
<a class="brand" href="{root or './'}">言叢出版<span>GENSOU SHUPPAN</span></a>
<nav class="site" aria-label="サイト"><ul>{nav}<li><a class="cta" href="{root}contact/"{cta_cur}>お問い合わせ</a></li></ul></nav>
</div></header>
<main class="wrap" id="main">
{body.replace("{root}", root)}
</main>
<footer class="site"><div class="wrap">
<div class="cols">
<div><a class="brand" href="{root or './'}">言叢出版<span>GENSOU SHUPPAN</span></a>
<p style="margin-top:14px">音声学・音韻論の研究方法を扱う専門書と、<br>音声を測って学ぶためのアプリをつくっています。</p></div>
<div><h2>出版物</h2><ul>
<li><a href="{root}onseigaku-library/">音声学ライブラリ</a></li>
<li><a href="{root}apps/">アプリ</a></li></ul></div>
<div><h2>サポート</h2><ul>
<li><a href="{root}support/">書籍のサポート・正誤表</a></li>
<li><a href="{root}apps/speechscope/">SpeechScope</a></li>
<li><a href="{root}apps/sp4ev-lab/">Sp4Ev Lab</a></li></ul></div>
<div><h2>言叢出版</h2><ul>
<li><a href="{root}about/">言叢出版について</a></li>
<li><a href="{root}contact/">お問い合わせ</a></li>
<li><a href="{root}privacy/">プライバシーポリシー</a></li>
<li><a href="{root}legal/">特定商取引法に基づく表記</a></li></ul></div>
</div>
<p class="copy">© 2026 言叢出版</p>
</div></footer>
{scripts.replace("{root}", root)}</body></html>
"""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print("wrote", path)


# ---------------------------------------------------------------- 部品

def tag(division: str | None) -> str:
    if not division:
        return ""
    return f'<span class="tag {division}">{CAT["series"]["divisions"][division]}</span>'


def published():
    return [b for b in CAT["books"] if b["status"] == "published"]


def book_cards() -> str:
    out = []
    for b in published():
        out.append(f"""<article class="book">
<a class="cover" href="{{root}}onseigaku-library/#vol{b['vol']}"><img src="{{root}}{b['cover']}" alt="『{e(b['title'])}』の表紙" width="320" height="512" loading="lazy"></a>
<p class="vn">第{b['vol']}巻</p>
<h3 class="vt">{e(b['title'])}</h3>
<p class="vs">{e(b['subtitle'])}</p>
<p class="links"><a href="{b['store']['url']}">{e(b['store']['label'])}</a><a href="{{root}}{b['support']}">サポート</a></p>
</article>""")
    return '<div class="books">' + "\n".join(out) + "</div>"


def upcoming_list() -> str:
    rows = []
    for u in CAT["upcoming"]:
        note = f'<p class="vs">{e(u["note"])}</p>' if u.get("note") else ""
        rows.append(f"""<div class="vol"><div class="num {u.get('division', 'methods')}">{u['vol']}</div><div>
<p class="vt">{e(u['title'])}</p>{note}<p class="meta"><span class="tag">続刊</span>{tag(u.get('division'))}</p></div></div>""")
    return "\n".join(rows)


def app_cards() -> str:
    out = []
    for a in CAT["apps"]:
        out.append(f"""<div class="card">
<h3><a href="{{root}}{a['page']}">{e(a['name'])}</a></h3>
<p>{e(a['short'])}</p>
<p class="meta"><span class="tag live">配信中</span><span>{e(a['platform'])}</span></p>
<p class="meta" style="margin-top:8px"><a href="{a['store']}">App Store</a><a href="{{root}}{a['page']}">サポート</a></p>
</div>""")
    return '<div class="cards">' + "\n".join(out) + "</div>"


def news() -> str:
    items = []
    for n in CAT["news"]:
        y, m, d = n["date"].split("-")
        items.append(f'<li><time datetime="{n["date"]}">{int(y)}年{int(m)}月{int(d)}日</time><span>{n["text"]}</span></li>')
    return '<ul class="news">' + "".join(items) + "</ul>"


SERVICES = """<div class="cards">
<div class="card"><h3>授業・研究室での採用</h3><p>書籍やアプリを授業・ゼミ・研究室で使うときのご相談。採用を検討中の先生からのご質問にもお答えします。</p></div>
<div class="card"><h3>講演・セミナー・研修</h3><p>音声分析の方法、Praat とスクリプトによる自動化、音声研究の統計などを題材にした講演・研修のご依頼。</p></div>
<div class="card"><h3>執筆・監修のご依頼</h3><p>音声学・音韻論・言語教育にかかわる原稿の執筆、教材の監修のご依頼。</p></div>
<div class="card"><h3>共同研究・研究のご相談</h3><p>音響分析を伴う調査、コーパス構築とアノテーションの設計、統計モデリングについての研究上のご相談。</p></div>
</div>"""


# ---------------------------------------------------------------- ページ

def build_index():
    body = f"""<section class="hero">
<p class="eyebrow">SPEECH · LANGUAGE · METHOD</p>
<h1>音声の研究方法を、<br>手順まで書き下ろす。</h1>
<p>言叢出版は、音声学・音韻論の研究方法を扱う専門書と、音声を測って学ぶためのアプリをつくっています。掲載するコードは実行して確かめたものだけを載せ、確かめられていないことは、確かめられていないと書きます。</p>
<div class="actions"><a class="btn primary" href="{{root}}onseigaku-library/">音声学ライブラリを見る</a><a class="btn" href="{{root}}contact/">お問い合わせ</a></div>
</section>

<h2>お知らせ<span class="en">NEWS</span></h2>
{news()}

<h2>音声学ライブラリ<span class="en">BOOKS</span></h2>
<p class="lead" style="margin-bottom:28px">{e(CAT['series']['lead'])}既刊は次の{len(published())}巻です。コード・Notebook・実習データは<a href="{{root}}support/">サポートページ</a>から入手できます。</p>
{book_cards()}
<p style="margin-top:26px"><a href="{{root}}onseigaku-library/">各巻の内容と続刊の予定</a></p>

<h2>アプリ<span class="en">APPS</span></h2>
<p class="lead" style="margin-bottom:8px">授業・研究・自習のための iPad／iPhone アプリです。どちらも録音を端末の外に送りません。</p>
{app_cards()}

<h2>ご依頼・ご相談<span class="en">SERVICES</span></h2>
<p class="lead" style="margin-bottom:8px">書籍とアプリのほかに、次のご依頼・ご相談をお受けしています。</p>
{SERVICES}
<div class="actions"><a class="btn primary" href="{{root}}contact/?topic=request">ご依頼・ご相談はこちら</a></div>
"""
    page("index.html", title="言叢出版",
         description="音声学・音韻論の研究方法を扱う専門書の叢書「音声学ライブラリ」と、音声を測って学ぶ iPad／iPhone アプリ。サポート・正誤表・お問い合わせ。",
         body=body)


def build_series():
    entries = []
    for b in published():
        entries.append(f"""<article class="entry" id="vol{b['vol']}">
<div class="cover"><img src="{{root}}{b['cover']}" alt="『{e(b['title'])}』の表紙" width="320" height="512" loading="lazy"></div>
<div>
<p class="meta" style="margin-bottom:8px"><span>第{b['vol']}巻</span>{tag(b['division'])}<span class="tag live">刊行済</span></p>
<h3>{e(b['title'])}</h3>
<p class="vs">{e(b['subtitle'])}</p>
<p class="desc">{e(b['desc'])}</p>
<dl><dt>著者</dt><dd>{e(b['author'])}</dd><dt>付属物</dt><dd>{e(b['extras'])}</dd></dl>
<p class="meta"><a class="btn primary" href="{b['store']['url']}">{e(b['store']['label'])}</a><a class="btn" href="{{root}}{b['support']}">サポート・正誤表</a></p>
</div></article>""")
    body = f"""<p class="eyebrow">{CAT['series']['name_roman']}</p>
<h1>{CAT['series']['name']}</h1>
<p class="lead">{e(CAT['series']['lead'])}</p>
<div class="prose">
<p>音声学・音韻論を学ぶ学部上級生から大学院生、そして自分の研究に方法論を持ち込みたい研究者に向けた叢書です。理論の解説ではなく、<b>どうデータを集め、どう測り、どう検証し、どう報告するか</b>を扱います。</p>
<p>巻は三つの部門に分かれます。<b>概説</b>は分野の見取り図、<b>研究法</b>は測定と分析の手順、<b>各論</b>は個別の主題です。背表紙と巻番号の色が部門に対応します。</p>
</div>

<h2>既刊<span class="en">PUBLISHED</span></h2>
{''.join(entries)}

<h2>続刊<span class="en">FORTHCOMING</span></h2>
<p class="small muted">刊行時期は決まりしだいお知らせします。書名は仮題を含みます。</p>
{upcoming_list()}

<div class="note warn" id="renumber"><p><b>巻番号の変更について（2026年12月10日）</b><br>
旧第5巻『言語音声の設計図——13言語が明かす普遍性と多様性』は電子版の販売を終えました。専門書として内容を改め、第9巻として刊行する予定です。これに合わせて、第5巻以降の巻を内容のつながりの順に並べ直しました。旧第5巻をお持ちの方への正誤情報は<a href="{{root}}support/#old-vol5">サポートページ</a>に残しています。</p></div>

<h2>共通の方針<span class="en">EDITORIAL POLICY</span></h2>
<table>
<tr><th scope="row">コード</th><td>掲載するコードはすべて実行して確かめています。実行していないコードは載せません。</td></tr>
<tr><th scope="row">数値</th><td>出典のある数値と、著者自身のデータによる数値を区別して書きます。</td></tr>
<tr><th scope="row">限界</th><td>方法の限界と、その方法では分からないことを明記します。</td></tr>
<tr><th scope="row">版</th><td>ソフトウェアのバージョンを明記し、検証した版を記録します。</td></tr>
<tr><th scope="row">配布</th><td>コードとNotebookは公開GitHubを正本とし、刊行時点の固定版をReleaseで保存します。購入者限定の素材はコードと分けて提供します。</td></tr>
<tr><th scope="row">訂正</th><td>誤りは<a href="{{root}}support/">サポートページ</a>に掲載し、次の更新版で直します。</td></tr>
</table>
"""
    page("onseigaku-library/index.html", title="音声学ライブラリ",
         description="音声研究の方法を、測定・自動化・統計・実験設計・記述の各面から扱う叢書「音声学ライブラリ」。既刊4巻と続刊の案内。",
         body=body, current="onseigaku-library/")


def build_apps():
    tools = "".join(
        f'<div class="card"><h3>{e(t["name"])}</h3><p class="meta" style="margin:0 0 8px">{e(t["kind"])}</p><p>{e(t["short"])}</p></div>'
        for t in CAT["tools"])
    body = f"""<h1>アプリ</h1>
<p class="lead">音声学の授業・研究・自習のための iPad／iPhone アプリです。どちらも録音と解析結果を端末の外に送りません。</p>
{app_cards()}

<h2>2つのアプリの分担</h2>
<div class="prose">
<p><b>SpeechScope</b> は実時間の表示と教育用のデモ・実習、<b>Sp4Ev Lab</b> は録音の分析とラベル付けを受け持ちます。授業では SpeechScope で現象を見せ、レポートや卒業論文の測定は Sp4Ev Lab で行う、という使い分けを想定しています。</p>
</div>
<table>
<tr><th></th><th>SpeechScope 実験音声学</th><th>Sp4Ev Lab</th></tr>
<tr><th scope="row">向いている用途</th><td>授業のデモ・実習、自習</td><td>録音の測定・ラベル付け、卒業論文の測定</td></tr>
<tr><th scope="row">対応機種</th><td>iPad・Apple シリコン搭載の Mac</td><td>iPhone・iPad</td></tr>
<tr><th scope="row">価格</th><td>買い切り（アプリ内課金なし）</td><td>基本無料。Pro は買い切りのアプリ内課金</td></tr>
<tr><th scope="row">データ</th><td colspan="2">録音と解析結果は端末内で処理し、外部に送りません。アカウント登録はありません。</td></tr>
</table>
<p class="fine">価格は App Store の表示をご確認ください。</p>

<h2>研究・授業用のツール<span class="en">TOOLS</span></h2>
<p class="small">研究の中でつくった次のツールは、サイトからの一般配布をしていません。授業・研究でのご利用、研究目的での調整をご希望の方は、ツール名を添えて<a href="{{root}}contact/?topic=tools">お問い合わせ</a>ください。</p>
<div class="cards">{tools}</div>

<div class="note"><p><b>書籍との関係</b><br>
叢書「音声学ライブラリ」の第1巻『Praatで学ぶ音声研究の方法』と第2巻『音声分析自動化マニュアル』は、測定を研究で再現できる手順として扱います。アプリは測定の考え方を目で確かめる入口として、書籍は研究の手順として、併せてお使いください。</p></div>
"""
    page("apps/index.html", title="アプリ",
         description="音声学の授業・研究・自習のための iPad／iPhone アプリ。SpeechScope 実験音声学と Sp4Ev Lab。",
         body=body, current="apps/", extra_head='<meta name="apple-itunes-app" content="app-id=6805709595">\n')


def faq(items) -> str:
    return "".join(f"<details><summary>{q}</summary><p class=\"small\">{a}</p></details>" for q, a in items)


COMMON_FAQ = [
    ("返金してほしいのですが。", "App Store での購入とアプリ内課金の決済・返金は Apple が管理しています。<a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a> からお申し出ください。購入内容についてのご質問には当方でもお答えします。"),
    ("授業や研究で使ってもよいですか。", "歓迎します。授業での採用や研究室での導入を検討中の方は、<a href=\"{root}contact/?topic=adoption\">お問い合わせ</a>ください。"),
    ("録音した音声は外部に送信されますか。", "送信しません。解析は端末内で完結し、当方のサーバーに送ることはありません。アカウント登録もありません。詳しくは<a href=\"{root}privacy/\">プライバシーポリシー</a>をご覧ください。"),
    ("返信までどのくらいかかりますか。", "内容を確かめたうえで、順に返信しています。数日たっても届かない場合は、迷惑メールのフォルダをご確認のうえ、もう一度お送りください。"),
]


def app_contact(app_id: str, name: str) -> str:
    return f"""<h2 id="contact">不具合の報告・お問い合わせ</h2>
<p class="small">不具合のご報告には、アプリのバージョン、端末の機種と iOS／iPadOS のバージョン、操作の手順、期待した動作と実際に起きたことを添えてください。フォームではこれらの項目を順に表示します。</p>
<p><a class="btn primary" href="{{root}}contact/?topic=app&amp;item={app_id}">{e(name)} についてお問い合わせ</a></p>
<p class="fine">アプリの設定画面の「ご意見を送る」からもお送りいただけます。</p>"""


def build_speechscope():
    body = f"""<p class="eyebrow">SUPPORT</p>
<h1>SpeechScope 実験音声学</h1>
<p class="lead">音声学を、手を動かして理解するための iPad アプリです。自分の声をその場でスペクトログラムに映し、フォルマントとピッチを測り、声道モデルを動かして母音を作れます。</p>
<div class="actions" style="margin:-12px 0 8px"><a class="btn primary" href="https://apps.apple.com/jp/app/id6805709595">App Store で見る</a><a class="btn" href="#contact">お問い合わせ</a></div>

<h2>内容</h2>
<table>
<tr><th scope="row">教材</th><td>デモ 19、実習ガイド 34（入門講義の順）、解説 33 本、用語集と出典一覧</td></tr>
<tr><th scope="row">主な機能</th><td>リアルタイムのスペクトログラム・スペクトル・ピッチ／音量、母音チャート（4 種の正規化）、声質の指標（ジッター・シマー・HNR・CPP など）、声道モデル、知覚実験（同定課題）、図の PNG／PDF 書き出し</td></tr>
</table>

<h2>動作環境</h2>
<table>
<tr><th scope="row">対応機種</th><td>iPad、Apple シリコン搭載の Mac</td></tr>
<tr><th scope="row">対応 OS</th><td>iPadOS 17.0 以降</td></tr>
<tr><th scope="row">対応言語</th><td>日本語・英語ほか 10 言語</td></tr>
<tr><th scope="row">価格</th><td>買い切り。アプリ内課金・サブスクリプションはありません。価格は App Store の表示をご確認ください</td></tr>
</table>

<h2>データの取り扱い</h2>
<ul class="small">
<li>録音した音声と解析結果は端末の中で処理し、当方のサーバーへ送信しません。アカウント登録もありません。</li>
<li>マイクは録音と表示のときにだけ使います。許可は端末の「設定」からいつでも変えられます。</li>
<li>声質の指標は教育のための測定です。医療機器ではなく、診断には使えません。</li>
</ul>
<p class="small"><a href="{{root}}privacy/">プライバシーポリシー</a></p>

<h2>よくあるご質問</h2>
{faq(COMMON_FAQ)}

{app_contact('speechscope', 'SpeechScope')}
"""
    page("apps/speechscope/index.html", title="SpeechScope 実験音声学 サポート",
         description="iPad アプリ「SpeechScope 実験音声学」のサポート。内容・動作環境・データの取り扱い・よくあるご質問・お問い合わせ。",
         body=body, current="apps/", extra_head='<meta name="apple-itunes-app" content="app-id=6805709595">\n')


def build_sp4ev():
    free = ["録音と再生（範囲選択・再生速度の変更、5つの録音スロット）",
            "音声ファイルの読み込み（WAV・AIFF・MP3・M4A・FLAC、「ファイル」・AirDrop・URL から）と WAV 書き出し",
            "波形とスペクトログラム（広帯域・狭帯域）",
            "F0（ピッチ）・インテンシティ・フォルマント（F1〜F4）・声門パルスの表示と数値の読み取り",
            "母音図（F1×F2 プロット、IPA の台形の重ね描き）",
            "区間・点のラベリング（複数ティア、IPA キーボード付き）と境界の自動検出",
            "TextGrid の読み込み、TextGrid・CSV・測定値表・ELAN・Audacity ラベル・SRT への書き出し",
            "論文・スライド用の図の書き出し（PNG・PDF、最大 288 dpi）"]
    pro = ["自動セグメンテーションと自動ラベリング（端末内で処理）",
           "確認モード（ラベルを1つずつ確認・修正）",
           "要約レポート（ラベルの件数・持続時間・母音のフォルマント）"]
    li = lambda xs: "<ul class=\"small\">" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    qa = [
        ("iPhone でも使えますか。", "使えます。iPhone では縦向きと横向きのそれぞれに合わせた画面になります。iPad は横向きで使います。"),
        ("自動ラベリングが始まらない・途中で止まります。", "初回は音声認識モデル（約 150 MB）の取得が必要です。Wi-Fi への接続と空き容量をご確認ください。処理中は進み具合と「停止」ボタンが表示されます。取得が終われば、次回からはオフラインで動きます。"),
        ("購入したのに Pro の機能が使えません。", "購入画面の「購入を復元」をお試しください。購入時と同じ Apple Account でサインインしている必要があります。それでも解決しない場合は、購入日時を添えてお問い合わせください。"),
        ("書き出したファイルはどこに保存されますか。", "共有シートから「ファイル」アプリや他のアプリへ保存できます。保存先はその場で選べます。"),
    ] + COMMON_FAQ
    body = f"""<p class="eyebrow">SUPPORT</p>
<h1>Sp4Ev Lab</h1>
<p class="lead">録音した発話を分析する iPhone／iPad アプリです。波形とスペクトログラムを表示し、F0・インテンシティ・フォルマントを測り、IPA キーボードでラベルを付けられます。</p>
<div class="actions" style="margin:-12px 0 8px"><a class="btn primary" href="https://apps.apple.com/jp/app/id6805709180">App Store で見る</a><a class="btn" href="#contact">お問い合わせ</a></div>

<h2>動作環境</h2>
<table>
<tr><th scope="row">対応機種</th><td>iPad（横向き）・iPhone（縦向き・横向き）</td></tr>
<tr><th scope="row">対応 OS</th><td>iPadOS 17.0／iOS 17.0 以降</td></tr>
<tr><th scope="row">対応言語</th><td>日本語・英語・韓国語・中国語（簡体／繁体）・ドイツ語・スペイン語・フランス語・イタリア語・ポルトガル語・アラビア語・ヒンディー語</td></tr>
</table>

<h2>機能</h2>
<h3>無料で使えること</h3>
{li(free)}
<h3>Pro（買い切りのアプリ内課金）</h3>
{li(pro)}
<p class="fine">Pro はサブスクリプションではありません。購入すると同じ Apple Account の端末で使え、「購入を復元」から復元できます。自動ラベルは確認・調整するための下書きで、完成した書き起こしではありません。</p>

<h2>データの取り扱い</h2>
<ul class="small">
<li>録音した音声とその解析結果は、すべて端末の中で処理されます。当方のサーバーへ送信することはありません。アカウント登録もありません。</li>
<li>マイクは録音時にだけ使います。許可は端末の「設定」からいつでも変えられます。</li>
<li>Pro の自動ラベリングを初めて実行するときに限り、音声認識モデル（約 150 MB）をインターネット（Hugging Face）から取得します。取得するのはモデルだけで、音声は送信しません。取得後は端末内に保存され、以降の処理はオフラインで完結します。</li>
</ul>
<p class="small"><a href="{{root}}privacy/">プライバシーポリシー</a></p>

<h2>よくあるご質問</h2>
{faq(qa)}

{app_contact('sp4ev-lab', 'Sp4Ev Lab')}
"""
    page("apps/sp4ev-lab/index.html", title="Sp4Ev Lab サポート",
         description="iPhone／iPad アプリ「Sp4Ev Lab」のサポート。動作環境・機能・データの取り扱い・よくあるご質問・お問い合わせ。",
         body=body, current="apps/", extra_head='<meta name="apple-itunes-app" content="app-id=6805709180">\n')


def build_about():
    body = f"""<h1>言叢出版について</h1>
<p class="lead">言叢出版（げんそう しゅっぱん）は、音声学・音韻論の研究方法を扱う専門書と、音声を測って学ぶためのソフトウェアをつくる個人の出版レーベルです。</p>
<div class="prose">
<p>研究の現場で実際に使える方法を、手順まで書き下ろすことを方針としています。掲載するコードは実行して確かめたものだけを載せ、確かめられていないことは、確かめられていないと書きます。</p>
<p>書籍と同じ考え方で、アプリやツールもつくっています。研究で必要になった道具——音声分析の操作環境、母音の可視化、知覚実験の実施環境——を、授業や自習でそのまま使えるかたちにしたものです。</p>
</div>

<h2>概要</h2>
<table>
<tr><th scope="row">名称</th><td>言叢出版（げんそう しゅっぱん）</td></tr>
<tr><th scope="row">運営</th><td>石原　健（個人事業。屋号 言叢出版）</td></tr>
<tr><th scope="row">事業内容</th><td>専門書・電子書籍の刊行、教育用ソフトウェアの制作、講演・研修、執筆・監修</td></tr>
<tr><th scope="row">刊行物</th><td><a href="{{root}}onseigaku-library/">叢書「音声学ライブラリ」</a>、<a href="{{root}}apps/">iPad／iPhone アプリ</a></td></tr>
<tr><th scope="row">連絡先</th><td><a href="{{root}}contact/">お問い合わせフォーム</a></td></tr>
</table>
<p class="fine">旧称「語音研究所」の書籍・アプリ・サポートは、すべて言叢出版が引き継いでいます。</p>

<h2>ご依頼・ご相談<span class="en">SERVICES</span></h2>
{SERVICES}
<div class="actions"><a class="btn primary" href="{{root}}contact/?topic=request">ご依頼・ご相談はこちら</a></div>
"""
    page("about/index.html", title="言叢出版について",
         description="言叢出版の方針・概要と、授業での採用・講演・執筆・共同研究などのご依頼・ご相談について。",
         body=body, current="about/")


TOPICS = [
    # value, 表示, Google フォームの「お問い合わせの種類」, 対象の入力を求めるか
    ("errata", "書籍の誤り・不具合の報告", "誤字脱字のご報告", "book"),
    ("book", "書籍の内容についての質問", "内容への質問", "book"),
    ("files", "コード・Notebook・配布物が動かない／開けない", "内容への質問", "book"),
    ("app", "アプリの不具合・ご質問", "その他", "app"),
    ("adoption", "授業・研究室での採用、機関での導入", "その他", "free"),
    ("request", "講演・研修・執筆・監修のご依頼", "その他", "free"),
    ("research", "共同研究・研究のご相談", "その他", "free"),
    ("tools", "研究・授業用ツールの利用のご相談", "その他", "tool"),
    ("feedback", "ご感想", "ご感想", "free"),
    ("other", "その他", "その他", "free"),
]


def build_contact():
    opts = "".join(f'<option value="{v}">{e(label)}</option>' for v, label, _, _ in TOPICS)
    books = "".join(f'<option value="第{b["vol"]}巻『{e(b["title"])}』">第{b["vol"]}巻　{e(b["title"])}</option>' for b in published())
    books += '<option value="旧第5巻『言語音声の設計図』">旧第5巻　言語音声の設計図</option>'
    apps = "".join(f'<option value="{a["id"]}">{e(a["name"])}</option>' for a in CAT["apps"])
    tools = "".join(f'<option>{e(t["name"])}</option>' for t in CAT["tools"])
    topic_map = json.dumps({v: {"label": label, "type": t, "need": need} for v, label, t, need in TOPICS}, ensure_ascii=False)
    app_names = json.dumps({a["id"]: a["name"] for a in CAT["apps"]}, ensure_ascii=False)
    body = f"""<h1>お問い合わせ</h1>
<p class="lead">書籍・アプリについてのご質問、誤りや不具合のご報告、授業での採用や講演・執筆のご依頼を、このフォームでお受けしています。</p>

<div class="topic-guide">
<div><b>書籍の誤り・コードの不具合</b>書名・版（奥付の年月）・該当箇所を添えてください。確かめたうえで<a href="{{root}}support/">サポートページ</a>に掲載します。</div>
<div><b>アプリの不具合</b>アプリのバージョン、端末と OS のバージョン、操作の手順を添えてください。</div>
<div><b>ご依頼・ご相談</b>授業での採用、講演・研修、執筆・監修、共同研究など。日程やご予算が決まっていればお書き添えください。</div>
</div>

<form class="contact" id="contact-form" data-thanks="thanks/" action="{FORM['action']}" method="post" novalidate>
<div class="field"><label for="f-topic">ご用件<span class="req">必須</span></label>
<select id="f-topic" name="topic" required>{opts}</select></div>

<div class="field" data-need="book"><label for="f-book">対象の書籍<span class="req">必須</span></label>
<select id="f-book" name="book"><option value="">選んでください</option>{books}<option value="その他の書籍">その他の書籍（本文に書名をお書きください）</option></select></div>
<div class="field" data-need="book"><label for="f-where">該当箇所<span class="opt">任意</span></label>
<input type="text" id="f-where" name="where" placeholder="例：第3章 3.2節、Script 8.4、ch05_linear_mixed_models.ipynb">
<span class="hint">版（奥付の年月）、章・節・ページ、スクリプト名など、分かる範囲で。</span></div>

<div class="field" data-need="app"><label for="f-app">対象のアプリ<span class="req">必須</span></label>
<select id="f-app" name="app"><option value="">選んでください</option>{apps}</select></div>
<div class="field" data-need="app"><label for="f-env">バージョンと端末<span class="opt">任意</span></label>
<input type="text" id="f-env" name="env" placeholder="例：アプリ 1.0／iPad Air（第5世代）／iPadOS 18.2">
<span class="hint">アプリのバージョンは、アプリの設定画面で確かめられます。</span></div>

<div class="field" data-need="tool"><label for="f-tool">対象のツール<span class="opt">任意</span></label>
<select id="f-tool" name="tool"><option value="">選んでください</option>{tools}</select></div>

<div class="field" data-need="free tool"><label for="f-org">ご所属<span class="opt">任意</span></label>
<input type="text" id="f-org" name="org" autocomplete="organization" placeholder="例：〇〇大学 文学部"></div>

<div class="field"><label for="f-body">内容<span class="req">必須</span></label>
<textarea id="f-body" name="{FORM['body']}" required></textarea>
<span class="hint" id="f-body-hint">できるだけ具体的にお書きください。</span></div>

<div class="field"><label for="f-name">お名前<span class="opt">任意・ペンネーム可</span></label>
<input type="text" id="f-name" name="{FORM['name']}" autocomplete="name"></div>
<div class="field"><label for="f-email">メールアドレス<span class="req">返信を希望する場合は必須</span></label>
<input type="email" id="f-email" name="{FORM['email']}" autocomplete="email" inputmode="email"></div>

<div class="hp" aria-hidden="true"><label>空欄のまま送信してください<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>

<label class="check"><input type="checkbox" id="f-agree" required><span><a href="{{root}}privacy/">プライバシーポリシー</a>に同意して送信します。</span></label>

<div class="form-status" id="form-status" role="status" aria-live="polite"></div>
<div><button class="btn primary" type="submit" id="f-submit">送信する</button></div>

<input type="hidden" name="{FORM['subject']}" id="h-subject">
<input type="hidden" name="{FORM['type']}" id="h-type">
</form>

<p class="fine" style="margin-top:28px">送信した内容は、Google フォームを通じて言叢出版の窓口に届きます。フォームが使えない場合は、<a href="{FORM['view']}">Google フォームの画面</a>から直接お送りいただけます。</p>
"""
    script = f"""<script>
window.GS_CONTACT = {{topics: {topic_map}, apps: {app_names}}};
</script>
<script src="{{root}}assets/js/contact.js?v={ver('assets/js/contact.js')}" defer></script>"""
    page("contact/index.html", title="お問い合わせ",
         description="言叢出版へのお問い合わせ。書籍・アプリのご質問、誤り・不具合の報告、授業での採用、講演・執筆・共同研究のご依頼。",
         body=body, current="contact/", scripts=script)
    thanks = """<h1>送信しました</h1>
<p class="lead">お問い合わせありがとうございます。内容を確かめたうえで、順に返信します。</p>
<p class="small">数日たっても返信が届かない場合は、迷惑メールのフォルダをご確認のうえ、もう一度お送りください。</p>
<p><a href="{root}">トップへ戻る</a></p>"""
    page("contact/thanks/index.html", title="送信しました", description="お問い合わせを受け付けました。",
         body=thanks, current="contact/", noindex=True)


def build_privacy():
    body = """<h1>プライバシーポリシー</h1>
<p class="updated" style="margin-top:0">制定：2026年12月10日</p>
<div class="prose">
<h2>個人情報取扱事業者</h2>
<p>石原　健（個人事業主・屋号 言叢出版。以下「当方」）が、本サイトと当方のアプリで取得する個人情報を取り扱います。所在地は、ご請求をいただいた場合に遅滞なく開示します。</p>

<h2>取得する情報と利用目的</h2>
<p>お問い合わせフォームにご入力いただいたお名前・メールアドレス・ご所属・お問い合わせ内容を取得します。これらは、お問い合わせへの回答と、それに必要な連絡のためにだけ使います。</p>

<h2>アプリで扱う情報</h2>
<p>当方の音声分析アプリ（SpeechScope 実験音声学・Sp4Ev Lab）は、録音した音声とその解析結果を端末の中で処理し、当方のサーバーへ送信しません。アカウント登録もありません。Sp4Ev Lab の Pro の自動ラベリングを初めて使うときに限り、端末内で使う音声認識モデルを配布元（Hugging Face）から取得します。このとき配布元に届くのは、ファイルの取得に通常伴う通信情報（IP アドレスなど）だけで、音声や解析結果は送りません。各アプリの詳細は、App Store のプライバシー表示と<a href="{root}apps/">各アプリのサポートページ</a>をご覧ください。</p>

<h2>業務の委託と外国にある第三者への提供</h2>
<p>お問い合わせフォームの受信と保管には、アメリカ合衆国の事業者 Google LLC の Google フォームを使っています。フォームにご入力いただいた情報は、同社のサーバーで取り扱われます。同国の個人情報保護制度は日本と異なります。当方は、同社が公表する安全管理措置と利用規約のもとで情報を扱います。</p>
<p>本サイトは GitHub, Inc.（アメリカ合衆国）の GitHub Pages で配信しています。また、文字の表示に Google Fonts（Google LLC）を使っています。これらの配信元には、ページの閲覧に通常伴う通信情報（IP アドレス・ブラウザの種類など）が届きます。</p>

<h2>第三者への提供</h2>
<p>取得した個人情報を、法令に基づく場合を除き、あらかじめご本人の同意を得ずに第三者へ提供することはありません。個人情報を販売することはありません。</p>

<h2>安全管理措置</h2>
<p>取り扱う個人情報の量と範囲を、お問い合わせへの対応に必要な限度にとどめています。取得した情報にアクセスできるのは運営者本人のみで、通信は暗号化された経路（HTTPS）で行います。</p>

<h2>アクセス解析・Cookie</h2>
<p>本サイトは、閲覧者を追跡するための Cookie やアクセス解析ツール、広告配信を使っていません。</p>

<h2>保管と、開示・訂正・利用停止のご請求</h2>
<p>取得した個人情報は、利用目的の達成に必要な期間に限って保管し、不要になった時点で削除します。保有個人データについて、利用目的の通知、開示、訂正・追加・削除、利用停止・消去、第三者提供の停止をご請求いただけます。<a href="{root}contact/?topic=other">お問い合わせフォーム</a>からお申し出ください。ご本人であることを確かめたうえで、法令に従い遅滞なく対応します。手数料はいただきません。</p>

<h2>苦情の申出先</h2>
<p>個人情報の取り扱いについての苦情・ご相談は、<a href="{root}contact/?topic=other">お問い合わせフォーム</a>でお受けします。当方の対応にご納得いただけない場合は、個人情報保護委員会（<a href="https://www.ppc.go.jp/">www.ppc.go.jp</a>）へ申し出ることができます。</p>

<h2>改定</h2>
<p>本ポリシーは、法令や提供するサービスの変更に応じて改定することがあります。改定後の内容は、本ページに掲載した時点から適用します。</p>
</div>"""
    page("privacy/index.html", title="プライバシーポリシー",
         description="言叢出版のプライバシーポリシー。お問い合わせフォームとアプリで扱う情報について。",
         body=body)


def build_legal():
    body = """<h1>特定商取引法に基づく表記</h1>
<table>
<tr><th scope="row">販売事業者</th><td>石原　健（屋号：言叢出版）</td></tr>
<tr><th scope="row">運営統括責任者</th><td>石原　健</td></tr>
<tr><th scope="row">所在地・電話番号・メールアドレス</th><td>ご請求をいただいた場合、遅滞なく開示します。<a href="{root}contact/?topic=other">お問い合わせフォーム</a>からお申し出ください。</td></tr>
<tr><th scope="row">お問い合わせ</th><td><a href="{root}contact/">お問い合わせフォーム</a></td></tr>
<tr><th scope="row">販売価格</th><td>各商品の販売ページ（App Store、Amazon）に表示します。</td></tr>
<tr><th scope="row">代金の支払時期・方法</th><td>各販売プラットフォームの定めによります。App Store で販売するアプリとアプリ内課金は Apple が、書籍は Amazon が決済を行います。</td></tr>
<tr><th scope="row">商品の引渡時期</th><td>決済の完了後、ただちにダウンロードまたは利用できます（紙の書籍は販売プラットフォームの定める時期に発送されます）。</td></tr>
<tr><th scope="row">返品・キャンセル</th><td>デジタル商品の性質上、当方からの直接の返金は承っていません。App Store でのご購入は Apple のポリシーに従い <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> から、Amazon でのご購入は Amazon の定めに従ってお申し出ください。</td></tr>
<tr><th scope="row">商品代金以外の必要料金</th><td>ダウンロードと利用に必要な通信料は、お客様のご負担となります。</td></tr>
<tr><th scope="row">動作環境</th><td>各商品の説明ページに記載します。</td></tr>
</table>

<h2>免責事項・準拠法</h2>
<div class="prose small">
<h3>ソフトウェアの提供について</h3>
<p>当方のソフトウェアは、音響測定と教育のための道具です。測定値の解釈と、研究上・教育上の判断は、利用者の責任で行われるものとします。医療・臨床・診断の用途を想定しておらず、それらの目的に適することを表明するものではありません。</p>
<h3>責任の範囲</h3>
<p>当方は、ソフトウェアと本サイトの利用によって生じた損害について、当方に故意または過失がある場合を除き、責任を負いません。消費者契約に該当する場合は、法令の定めに従って責任を負います。</p>
<h3>知的財産</h3>
<p>本サイトの文章・図版の著作権は石原　健に帰属します。研究目的での引用は、出典を示してご自由にどうぞ。「Praat」は Paul Boersma・David Weenink（アムステルダム大学）による同名のソフトウェアを指します。当方の Praat JA は同ソフトウェアの非公式な日本語フロントエンドで、公式プロジェクトとは関係がありません。</p>
<h3>準拠法・裁判管轄</h3>
<p>本サイトの利用と当方との取引には日本法を適用します。紛争が生じた場合の第一審の専属的合意管轄裁判所は東京地方裁判所とします。ただし、消費者契約に該当する場合の管轄は法令の定めによります。</p>
</div>"""
    page("legal/index.html", title="特定商取引法に基づく表記",
         description="言叢出版の特定商取引法に基づく表記と免責事項。", body=body)


def build_404():
    body = """<h1>ページが見つかりません</h1>
<p class="lead">お探しのページは移動したか、削除された可能性があります。</p>
<ul class="small">
<li><a href="{root}onseigaku-library/">音声学ライブラリ（書籍）</a></li>
<li><a href="{root}support/">書籍のサポート・正誤表</a></li>
<li><a href="{root}apps/">アプリ</a></li>
<li><a href="{root}contact/">お問い合わせ</a></li>
</ul>"""
    # 404 はどの深さでも表示されるので、根からの絶対パスで組む
    page("404.html", title="ページが見つかりません", description="ページが見つかりません。", body=body, noindex=True)
    p = ROOT / "404.html"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'(href|src)="(?!https?:|#|/)(\./)?', lambda m: f'{m.group(1)}="/gensou-shuppan-web/', s)
    p.write_text(s, encoding="utf-8")


def build_fragments():
    """src/ の本文断片（サポートページなど）に共通の枠を付ける。

    断片の先頭は次の形式のコメントにする：
    <!-- path: support/index.html | title: サポート | description: ... | current: support/ -->
    """
    for src in sorted((ROOT / "src").glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"<!--(.*?)-->\s*", text, re.S)
        meta = dict(part.split(":", 1) for part in m.group(1).split(" | "))
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        page(meta["path"], title=meta["title"], description=meta["description"],
             body=text[m.end():], current=meta.get("current") or None,
             extra_head=(f"<style>{meta['style']}</style>\n" if meta.get("style") else ""))


def build_sitemap():
    paths = sorted(str(p.relative_to(ROOT)) for p in ROOT.glob("**/index.html")
                   if not any(x in p.parts for x in ("dl", "thanks", "node_modules", "src")))
    urls = "".join(f"<url><loc>{SITE}{p[:-len('index.html')]}</loc><lastmod>{CAT['updated']}</lastmod></url>\n" for p in paths)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nDisallow: /gensou-shuppan-web/dl/\nDisallow: /dl/\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    print("wrote sitemap.xml robots.txt")


if __name__ == "__main__":
    build_index()
    build_series()
    build_apps()
    build_speechscope()
    build_sp4ev()
    build_about()
    build_contact()
    build_privacy()
    build_legal()
    build_404()
    build_fragments()
    build_sitemap()
