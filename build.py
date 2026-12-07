#!/usr/bin/env python3
"""FRB Workshop 2027 — 静的サイト生成。

使い方:  python3 build.py
入力:    data/*.json, src/style.css, src/main.js
出力:    index.html, privacy/index.html, assets/style.css, assets/main.js
依存:    Python 3 の標準ライブラリのみ(npm・pip 不要)

コンテンツの更新は data/*.json を編集して再実行するだけ。
"""
import json
import math
import shutil
from html import escape
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"


def load(name):
    with open(DATA / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


ev = load("event")
program = load("program")
speakers = load("speakers")["speakers"]
research = load("research")["items"]
organizers_data = load("organizers")
parts = load("participants")
updates = load("updates")["items"]
credits = load("credits")["items"]
guide = load("guide")


# ---------- helpers ----------
def e(s):
    return escape(str(s), quote=True)


def L(d, tag="span"):
    """日英2言語のテキスト。表示は html[data-lang] で切り替える。"""
    if isinstance(d, str):
        return e(d)
    return (f'<{tag} class="l-ja" lang="ja">{e(d["ja"])}</{tag}>'
            f'<{tag} class="l-en" lang="en">{e(d["en"])}</{tag}>')


def attr2(d):
    return e(d["ja"]), e(d["en"])


def dots_curve(w=180, h=44, n=26, cls="disp"):
    """分散曲線(到着時刻 ∝ 周波数^-2)を点列で描く装飾。"""
    pts = []
    for i in range(n):
        f = 1.0 - i / (n - 1) * 0.72          # 周波数: 高→低
        x = (1.0 / f ** 2 - 1.0) / (1.0 / 0.28 ** 2 - 1.0)
        y = i / (n - 1)
        pts.append((x * (w - 8) + 4, y * (h - 8) + 4))
    c = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.6 + (i / n) * 0.9:.1f}"/>'
                for i, (x, y) in enumerate(pts))
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'aria-hidden="true" focusable="false">{c}</svg>')


def room(num, name_ja, name_en):
    return (f'<p class="room"><span class="room-n">Room {num:02d}</span>'
            f'<span class="room-name">{L({"ja": name_ja, "en": name_en})}</span></p>')


def mins(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


# ---------- header / menu ----------
NAV = [
    ("about", {"ja": "概要", "en": "About"}),
    ("program", {"ja": "プログラム", "en": "Program"}),
    ("speakers", {"ja": "招待講演者", "en": "Speakers"}),
    ("participants", {"ja": "参加者", "en": "Participants"}),
    ("register", {"ja": "参加登録", "en": "Register"}),
    ("research", {"ja": "最新の研究", "en": "Research"}),
    ("guide", {"ja": "水沢ガイド", "en": "Guide"}),
    ("organizers", {"ja": "世話人", "en": "Organizers"}),
]
HEADER_NAV = ["about", "program", "speakers", "guide"]


def header():
    links = "".join(f'<a href="#{i}">{L(n)}</a>' for i, n in NAV if i in HEADER_NAV)
    menu_links = "".join(f'<li><a href="#{i}">{L(n)}</a></li>' for i, n in NAV)
    return f'''
<a class="skip" href="#main"><span class="l-ja" lang="ja">本文へ移動</span><span class="l-en" lang="en">Skip to content</span></a>
<header class="site-header" id="top">
  <a class="brand" href="#top" aria-label="FRB Workshop 2027">
    {dots_curve(34, 24, 9, "brand-mark")}
    <span class="brand-text">FRB Workshop 2027</span>
  </a>
  <nav class="head-nav" aria-label="Primary">{links}</nav>
  <div class="head-tools">
    <a class="btn btn-small" href="#register">{L({"ja": "参加登録", "en": "Register"})}</a>
    <div class="lang" role="group" aria-label="Language / 言語">
      <button type="button" data-set-lang="ja" aria-pressed="true">日本語</button>
      <button type="button" data-set-lang="en" aria-pressed="false">English</button>
    </div>
    <button type="button" class="menu-btn" id="menu-btn" aria-expanded="false" aria-controls="menu">
      <span class="menu-ico" aria-hidden="true"></span>
      <span class="visually-hidden">{L({"ja": "メニュー", "en": "Menu"})}</span>
    </button>
  </div>
</header>
<div class="menu" id="menu" hidden>
  <nav aria-label="All sections"><ul>{menu_links}</ul></nav>
</div>'''


# ---------- hero ----------
SITE_URL = "https://hiroto-masaoka.github.io/mizusawa-FRB-conference-2027/"


def hero():
    if ev.get("heroPhoto"):
        p = ev["heroPhoto"]
        media = (f'<img class="hero-photo" src="{e(p["src"])}" alt="{e(p.get("alt", ""))}" '
                 f'width="1600" height="900" fetchpriority="high">'
                 f'<p class="hero-credit">{e(p["credit"])}</p>')
    else:
        media = ('<canvas id="spectrum" class="hero-canvas" aria-hidden="true"></canvas>'
                 f'<p class="hero-credit">{L({"ja": "イラスト: 模擬ダイナミックスペクトル(実データではありません)", "en": "Illustration: simulated dynamic spectrum (not real data)"})}</p>')
    countdown = ""
    if ev["dateConfirmed"] and ev.get("start"):
        countdown = (f'<p class="countdown" id="countdown" data-start="{e(ev["start"])}T09:00:00+09:00">'
                     f'<span class="cd-static">{L(ev["dateLabel"])}</span>'
                     f'<span class="cd-live" aria-hidden="true"></span></p>')
    reg = (f'<a class="btn btn-primary" href="#register">{L({"ja": "参加登録について", "en": "How to register"})}</a>')
    return f'''
<section class="hero" aria-labelledby="hero-title">
  <div class="hero-media">{media}</div>
  <div class="hero-body">
    <h1 id="hero-title" class="plate-title">
      <span class="plate plate-1">{L(ev["title"])}</span>
      <span class="plate plate-2">{L(ev["subtitle"])}</span>
    </h1>
    <p class="plate plate-3 hero-date">{L(ev["dateLabel"])}</p>
    <p class="plate plate-3 hero-venue">{L(ev["venue"])}</p>
    <p class="hero-tag">{L(ev["tagline"])}</p>
    <div class="hero-cta">{reg}<a class="btn btn-ghost" href="#program">{L({"ja": "プログラムを見る", "en": "See the program"})}</a></div>
    {countdown}
  </div>
</section>'''


# ---------- about ----------
GLYPH = {
    "pulse": '<svg viewBox="0 0 120 80" aria-hidden="true"><path d="M4 60 H40 L48 12 L56 60 H116" fill="none" stroke="currentColor" stroke-width="2.5"/></svg>',
    "lowfreq": '<svg viewBox="0 0 120 80" aria-hidden="true">' + "".join(
        f'<rect x="8" y="{10 + i * 12}" width="{104 - (i % 3) * 22}" height="6" fill="currentColor" opacity="{0.35 + (i % 4) * 0.18:.2f}"/>'
        for i in range(6)) + '</svg>',
    "vlbi": '<svg viewBox="0 0 120 80" aria-hidden="true"><circle cx="18" cy="56" r="7" fill="currentColor"/><circle cx="102" cy="20" r="7" fill="currentColor"/><path d="M18 56 L102 20" stroke="currentColor" stroke-width="2.5" stroke-dasharray="3 6"/></svg>',
    "community": '<svg viewBox="0 0 120 80" aria-hidden="true">' + "".join(
        f'<circle cx="{x}" cy="{y}" r="6" fill="currentColor"/>' for x, y in
        [(20, 18), (100, 16), (14, 62), (104, 64), (60, 40)]) + "".join(
        f'<path d="M{x} {y} L60 40" stroke="currentColor" stroke-width="1.5" opacity=".5"/>' for x, y in
        [(20, 18), (100, 16), (14, 62), (104, 64)]) + '</svg>',
}

THEMES = [
    ("pulse", "obs", {"ja": "FRB・パルサーのサイエンス", "en": "FRB and pulsar science"},
     {"ja": "起源、放射機構、宇宙論への応用まで。", "en": "Origins, emission mechanisms and cosmological applications."}),
    ("lowfreq", "obs", {"ja": "低周波電波天文学", "en": "Low-frequency radio astronomy"},
     {"ja": "低い周波数でしか見えない姿と、電離層・伝搬の影響。", "en": "What only low frequencies reveal, and the effects of the ionosphere and propagation."}),
    ("vlbi", "obs", {"ja": "VLBI・装置開発", "en": "VLBI and instrumentation"},
     {"ja": "位置決定と追観測を支える観測技術と装置。", "en": "The techniques and instruments behind localization and follow-up."}),
    ("community", "comm", {"ja": "コミュニティ・協働", "en": "Community and collaboration"},
     {"ja": "観測と理論、学生と研究者がつながる場。", "en": "A place where observers, theorists, students and researchers connect."}),
]

SESSIONS_FOR_DISCUSSION = [
    {"ja": "国際的なFRB観測体制の理解と、日本コミュニティの強み", "en": "The international FRB observing landscape and the strengths of the Japanese community"},
    {"ja": "BURSTT観測への追観測体制", "en": "A follow-up framework for BURSTT detections"},
    {"ja": "多波長観測の現状と今後の展望", "en": "Multiwavelength observations: present and future"},
    {"ja": "FRB・コンパクト天体の理論研究と、必要な観測", "en": "Theory of FRBs and compact objects, and the observations it needs"},
    {"ja": "銀河天文学・宇宙論とのシナジー", "en": "Synergy with galaxy astronomy and cosmology"},
]


def about():
    themes = "".join(
        f'<li class="theme theme-{k}"><span class="theme-glyph">{GLYPH[g]}</span>'
        f'<h3>{L(n)}</h3><p>{L(d)}</p></li>'
        for g, k, n, d in THEMES)
    disc = "".join(f"<li>{L(x)}</li>" for x in SESSIONS_FOR_DISCUSSION)
    return f'''
<section class="sec about" id="about" aria-labelledby="about-h">
  {room(1, "概要", "About")}
  <div class="about-grid">
    <div class="about-lead">
      <h2 id="about-h" class="lead">{L({"ja": "研究会の趣旨", "en": "Purpose"})}</h2>
      <p>{L({"ja": "高速電波バースト(FRB)は、継続時間がミリ秒程度の明るい電波パルスで、その起源と放射機構は未解明です。発生の時刻と位置を予測できないため、広い視野で探索する装置と、位置決定や追観測を担う望遠鏡との連携が欠かせません。近年はBURSTTをはじめとする新たなサーベイ装置の整備が進み、国内でも、FRBの観測を継続的に行い、理論研究や多波長観測と結びつける体制を整える好機を迎えています。FRBの放射機構や起源については、パルサーやマグネターとの関連が議論されており、パルサー研究の知見と観測手法が重要な手がかりとなります。", "en": "Fast radio bursts (FRBs) are bright radio pulses lasting about a millisecond, and their origin and emission mechanism remain unresolved. Because neither the time nor the position of a burst can be predicted, wide-field survey instruments must work together with telescopes that provide precise localization and follow-up. With new survey instruments such as BURSTT being developed, this is a good time for Japan to establish a framework for continuous FRB observations that connects with theory and multiwavelength studies. The origin and emission mechanism of FRBs are discussed in connection with pulsars and magnetars, so knowledge and techniques from pulsar research provide important clues."})}</p>
      <p>{L({"ja": "本研究会では、国内外のFRB観測の現状、BURSTTを軸とした追観測の枠組み、多波長観測、コンパクト天体(パルサー・マグネターを含む)と放射機構の理論、銀河天文学・宇宙論との接点を取り上げ、観測と理論の両面から議論します。国内の電波望遠鏡と連携した観測機会の創出と、新たな共同研究の端緒となることを目指します。学生・若手研究者の発表を歓迎します。", "en": "The workshop covers the current state of FRB observations in Japan and abroad, a follow-up framework centered on BURSTT, multiwavelength observations, theories of compact objects (including pulsars and magnetars) and emission mechanisms, and connections to galaxy astronomy and cosmology, discussed from both observational and theoretical viewpoints. We aim to create new observing opportunities in cooperation with radio telescopes in Japan and to start new collaborations. Presentations by students and early-career researchers are welcome."})}</p>
      <p class="muted lang-note">{L({"ja": "使用言語:日本語(このサイトは英語も併記しています)", "en": "Language of the workshop: Japanese (this site also provides English)"})}</p>
    </div>
    <aside class="about-aside">
      <h3>{L({"ja": "目的", "en": "Goals"})}</h3>
      <ul class="goals">
        <li>{L({"ja": "国内の望遠鏡が連携してFRBを観測する体制をつくる", "en": "Build a framework for Japanese telescopes to observe FRBs together"})}</li>
        <li>{L({"ja": "新しい発見があったとき、すぐ理論研究と連携できるようにする", "en": "Be ready to work with theorists the moment a new discovery arrives"})}</li>
        <li>{L({"ja": "学生・若手研究者が発表し、新しい共同研究を始める機会をつくる", "en": "Give students and early-career researchers a place to present and start collaborations"})}</li>
      </ul>
    </aside>
  </div>
  <h3 class="sub">{L({"ja": "4つのテーマ", "en": "Four themes"})}</h3>
  <ul class="themes">{themes}</ul>
  <h3 class="sub">{L({"ja": "主な議題", "en": "Main topics"})}</h3>
  <ul class="topics">{disc}</ul>
</section>'''


# ---------- research ----------
def research_section():
    cards = []
    for r in research:
        if not r.get("verified"):
            continue
        if r.get("figure"):
            fig = (f'<figure><img src="{e(r["figure"])}" alt="{e(r.get("figure_alt", ""))}" loading="lazy" width="640" height="480">'
                   f'<figcaption>{e(r.get("figure_credit", ""))}</figcaption></figure>')
        else:
            fig = f'<div class="rfig" aria-hidden="true">{dots_curve(300, 110, 38, "rfig-dots")}</div>'
        links = r.get("links", {})
        lk = "".join(
            f'<a href="{e(links[k])}" rel="noopener" target="_blank">{label}</a>'
            for k, label in (("ads", "ADS"), ("arxiv", "arXiv"), ("doi", "DOI"), ("url", "PDF")) if links.get(k))
        summ = (L({"ja": r["summary_ja"], "en": r.get("summary_en") or r["summary_ja"]}, "span"))
        cards.append(
            f'<li class="rcard">{fig}<div class="rtext"><h3>{e(r["title"])}</h3>'
            f'<p class="rmeta">{e(r["authors"].rstrip("."))}. {e(r["venue"])}, {e(r["year"])}</p>'
            f'<p>{summ}</p><p class="rlinks">{lk}</p></div></li>')
    call = f'''<li class="rcard rcall"><div class="rtext">
      <h3>{L({"ja": "あなたの論文を載せませんか", "en": "Put your paper here"})}</h3>
      <p>{L({"ja": "日本のFRB・パルサーコミュニティの最近の成果を、図つきで紹介します。著者ご本人から、題名、著者、掲載誌と年、図1点、100字ほどの要約、図の使用許諾を送ってください。", "en": "We showcase recent results from Japan's FRB and pulsar community, with a figure. Authors can send the title, authors, journal and year, one figure, a short summary of about 100 Japanese characters, and permission to use the figure."})}</p>
      <p class="rlinks"><a href="mailto:{e(ev["contact"]["email"])}?subject=Latest%20Research">{L({"ja": "メールで送る", "en": "Send by email"})}</a></p>
    </div></li>'''
    return f'''
<section class="sec research night" id="research" aria-labelledby="research-h">
  <div class="night-in">
  {room(6, "最新の研究", "Latest Research")}
  <div class="research-head">
    <h2 id="research-h" class="lead">{L({"ja": "日本のコミュニティの、最近の成果", "en": "Recent results from the Japanese community"})}</h2>
    <div class="car-ctl">
      <button type="button" class="car-btn" id="car-prev" aria-label="Previous"><span aria-hidden="true">&#8249;</span></button>
      <button type="button" class="car-btn" id="car-next" aria-label="Next"><span aria-hidden="true">&#8250;</span></button>
    </div>
  </div>
  <ul class="carousel" id="carousel" tabindex="0" aria-label="Latest research">{"".join(cards)}{call}</ul>
  </div>
</section>'''


# ---------- program ----------
KIND_LABEL = {
    "obs": {"ja": "観測", "en": "Observation"},
    "theory": {"ja": "理論", "en": "Theory"},
    "break": {"ja": "休憩", "en": "Break"},
    "excursion": {"ja": "エクスカーション", "en": "Excursion"},
    "poster": {"ja": "ポスター", "en": "Poster"},
    "other": {"ja": "運営", "en": "Admin"},
}


def program_section_detailed():
    tabs, panels = [], []
    for di, day in enumerate(program["days"]):
        did = f"day{di + 1}"
        tabs.append(
            f'<button type="button" role="tab" id="tab-{did}" aria-controls="panel-{did}" '
            f'aria-selected="{"true" if di == 0 else "false"}" tabindex="{0 if di == 0 else -1}">{e(day["label"])} <span class="tab-date">{L(day["date"])}</span></button>')
        t0, t1 = 9 * 60, 21 * 60  # 全日で同じ軸(9:00–21:00)。懇親会まで収まる
        bar = "".join(
            f'<span class="blk blk-{s["kind"]}" style="left:{(mins(s["start"]) - t0) / (t1 - t0) * 100:.2f}%;'
            f'width:{(mins(s["end"]) - mins(s["start"])) / (t1 - t0) * 100:.2f}%"></span>'
            for s in day["sessions"])
        rows = []
        for s in day["sessions"]:
            about_txt = f'<p class="s-about">{L(s["about"])}</p>' if s.get("about") else ""
            speaker_note = ""
            if s["kind"] in ("obs", "theory"):
                speaker_note = f'<p class="s-tba">{L({"ja": "講演者・題目は確定次第掲載します。", "en": "Speakers and titles will be added when confirmed."})}</p>'
            rows.append(
                f'<li class="sess sess-{s["kind"]}" id="{e(s["id"])}">'
                f'<p class="s-time">{e(s["start"])}–{e(s["end"])}</p>'
                f'<div class="s-main"><h3>{L(s["title"])}</h3>'
                f'<p class="s-kind">{L(KIND_LABEL[s["kind"]])}</p>{about_txt}{speaker_note}</div></li>')
        panels.append(
            f'<div role="tabpanel" id="panel-{did}" aria-labelledby="tab-{did}" class="panel">'
            f'<div class="overview" aria-hidden="true"><span class="ov-axis">9:00</span>{bar}<span class="ov-axis ov-end">21:00</span></div>'
            f'<ol class="sessions">{"".join(rows)}</ol></div>')
    legend = "".join(
        f'<li><span class="sw sw-{k}"></span>{L(KIND_LABEL[k])}</li>' for k in ("obs", "theory", "poster", "excursion", "break"))
    return f'''
<section class="sec program" id="program" aria-labelledby="program-h">
  {room(2, "プログラム", "Program")}
  <div class="program-head">
    <h2 id="program-h" class="lead">{L({"ja": "3日間の流れ", "en": "Three days"})}</h2>
  </div>
  <p class="note">{L({"ja": "時間とセッションの主題は現時点の案です。講演者と題目は確定したものから載せます。", "en": "Times and session themes are a draft. Speakers and titles are added as they are confirmed."})}</p>
  <div class="tabs" role="tablist" aria-label="Days">{"".join(tabs)}</div>
  {"".join(panels)}
  <ul class="legend">{legend}</ul>
  <p class="reception">{L(program["posterNote"])}</p>
  <p class="reception">{L(program["reception"])}</p>
</section>'''


def program_section_outline():
    cards = []
    for di, day in enumerate(program["days"]):
        paras = "".join(
            f'<p>{L({"ja": ja, "en": en})}</p>'
            for ja, en in zip(program["outline"][di]["ja"], program["outline"][di]["en"]))
        cards.append(
            f'<li class="day-card"><h3>{e(day["label"])} <span class="tab-date">{L(day["date"])}</span></h3>{paras}</li>')
    return f'''
<section class="sec program" id="program" aria-labelledby="program-h">
  {room(2, "プログラム", "Program")}
  <div class="program-head">
    <h2 id="program-h" class="lead">{L({"ja": "3日間の流れ", "en": "Three days"})}</h2>
  </div>
  <p class="note">{L({"ja": "各日の議論の主題を示します。時間割は、講演者と発表の申込が確定してから掲載します。", "en": "This page shows what each day will cover. The timetable will be posted once speakers and presentations are confirmed."})}</p>
  <ol class="days-outline">{"".join(cards)}</ol>
  <p class="reception">{L(program["posterNote"])}</p>
  <p class="reception">{L(program["reception"])}</p>
</section>'''


def program_section():
    return program_section_detailed() if program.get("mode") == "detailed" else program_section_outline()


# ---------- speakers ----------
def speakers_section():
    cards = []
    for s in speakers:
        if s.get("photo"):
            photo = (f'<img src="{e(s["photo"])}" alt="" loading="lazy" width="320" height="256">'
                     f'<span class="sp-credit">{e(s.get("photoCredit", ""))}</span>')
        else:
            photo = f'<span class="mono-plate" aria-hidden="true">{e(s["name"][0])}</span>'
        detail = ""
        if s.get("affiliation"):
            detail += f'<p class="sp-aff">{L(s["affiliation"])}</p>'
        if s.get("field"):
            detail += f'<p class="sp-field">{L(s["field"])}</p>'
        if s.get("talk"):
            detail += (f'<p class="sp-talk"><span class="sp-talk-l">{L({"ja": "講演題目", "en": "Talk title"})}</span> {L(s["talk"])}</p>')
        else:
            detail += f'<p class="sp-tba">{L({"ja": "講演題目は確定次第掲載", "en": "Talk title to follow"})}</p>'
        if s.get("url"):
            detail += (f'<p class="sp-link"><a href="{e(s["url"])}" rel="noopener" target="_blank">'
                       f'{L({"ja": "プロフィール(新しいタブ)", "en": "Profile (new tab)"})}</a></p>')
        cards.append(f'<li class="sp">{photo}<h3>{e(s["name"])}</h3>{detail}</li>')
    return f'''
<section class="sec speakers" id="speakers" aria-labelledby="speakers-h">
  {room(3, "招待講演者", "Invited speakers")}
  <h2 id="speakers-h" class="lead">{L({"ja": "招待講演者", "en": "Invited speakers"})}</h2>
  <p class="note">{L({"ja": "お引き受けいただいた8名です(敬称略)。", "en": "The eight researchers who have agreed to speak."})}</p>
  <ul class="sp-grid">{"".join(cards)}</ul>
</section>'''


# ---------- participants ----------
STAGE = {
    "student": {"ja": "学生", "en": "Student"},
    "postdoc": {"ja": "ポスドク", "en": "Postdoc"},
    "faculty": {"ja": "教員・研究員", "en": "Faculty / staff"},
    "other": {"ja": "その他", "en": "Other"},
}


def participants_section():
    ps = parts["participants"]
    endpoint = parts.get("endpoint")
    rows = "".join(f'<tr><th scope="row">{e(p["name"])}</th><td>{e(p["affiliation"])}</td><td>{e(p.get("title", ""))}</td></tr>' for p in ps)
    attrs = f' data-endpoint="{e(endpoint)}"' if endpoint else ""
    hid = lambda cond: " hidden" if cond else ""
    body = (f'<div id="plist"{attrs}>'
            f'<p class="empty" id="p-empty"{hid(bool(ps))}>{L({"ja": "参加登録が始まったら、登録された方のお名前と所属をここに表示します(掲載を希望しない方を除きます)。", "en": "Once registration opens, the names and affiliations of registrants will appear here (unless they asked not to be listed)."})}</p>'
            f'<div id="p-live"{hid(not ps)}>'
            f'<p class="count"><strong id="p-count">{len(ps)}</strong> {L({"ja": "名が登録されています", "en": "participants registered"})}</p>'
            f'<div class="tbl-wrap"><table class="tbl"><thead><tr><th>{L({"ja": "氏名", "en": "Name"})}</th>'
            f'<th>{L({"ja": "所属", "en": "Affiliation"})}</th><th>{L({"ja": "講演タイトル", "en": "Talk title"})}</th></tr></thead><tbody id="p-body">{rows}</tbody></table></div>'
            f'</div></div>')
    return f'''
<section class="sec participants" id="participants" aria-labelledby="participants-h">
  {room(4, "参加者", "Participants")}
  <h2 id="participants-h" class="lead">{L({"ja": "参加者", "en": "Who is coming"})}</h2>
  {body}
  <p class="note">{L({"ja": "登録された方のうち、掲載を希望しない方を除いて表示します。取り下げ・訂正は", "en": "Registrants are shown unless they asked not to be listed. To be removed or corrected, write to"})} <a href="mailto:{e(ev["contact"]["email"])}">{e(ev["contact"]["email"])}</a>
  {L({"ja": "までご連絡ください。", "en": "."})} <a href="privacy/index.html">{L({"ja": "個人情報の取り扱い", "en": "Privacy"})}</a></p>
</section>'''


# ---------- register ----------
def register_section():
    if ev.get("registerUrl"):
        cta = f'<a class="btn btn-primary btn-big" href="{e(ev["registerUrl"])}" rel="noopener" target="_blank">{L({"ja": "登録フォームを開く(新しいタブ)", "en": "Open the registration form (new tab)"})}</a>'
    else:
        cta = (f'<p class="btn btn-disabled btn-big" role="note">{L({"ja": "登録フォームは準備中です", "en": "The registration form is not open yet"})}</p>'
               f'<p class="reg-sub">{L({"ja": "開始のお知らせは、このページの更新情報に載せます。質問は主催者へメールでどうぞ。", "en": "The opening will be posted under Updates on this page. Questions are welcome by email."})}</p>')

    def dl(label, val):
        return (f'<div><dt>{L(label)}</dt><dd>{L(val) if val else L({"ja": "未定", "en": "To be announced"})}</dd></div>')
    return f'''
<section class="sec register night-band" id="register" aria-labelledby="register-h">
  <div class="reg-in">
  {room(5, "参加登録", "Registration")}
  <h2 id="register-h" class="lead">{L({"ja": "参加登録", "en": "Registration"})}</h2>
  <dl class="reg-list">
    {"".join(dl(d["label"], d["date"]) for d in ev["deadlines"])}
    <div><dt>{L({"ja": "参加費", "en": "Fee"})}</dt><dd>{L(ev["fee"])}</dd></div>
    <div><dt>{L({"ja": "懇親会", "en": "Reception"})}</dt><dd>{L(ev["reception"])}</dd></div>
    <div><dt>{L({"ja": "オンライン参加", "en": "Online"})}</dt><dd>{L(ev["online"])}</dd></div>
  </dl>
  <div class="reg-cta">{cta}</div>
  <p class="reg-contact">{L({"ja": "連絡先", "en": "Contact"})}: <a href="mailto:{e(ev["contact"]["email"])}">{e(ev["contact"]["email"])}</a></p>
  </div>
</section>'''


# ---------- guide ----------

def km(lat, lng):
    """観測所からの直線距離(km)。目安として使う。"""
    o = guide["observatory"]
    r = 6371.0
    p1, p2 = math.radians(o["lat"]), math.radians(lat)
    dphi = p2 - p1
    dl = math.radians(lng - o["lng"])
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def map_link(item):
    q = quote(item["name"]["en"])
    return f"https://www.google.com/maps/search/?api=1&query={q}&query_place_id={item['place_id']}"


def place_row(item, extra=""):
    d = km(item["lat"], item["lng"])
    dist = L({"ja": f"観測所から直線で約{d:.1f} km", "en": f"About {d:.1f} km from the observatory (straight line)"})
    name = item["name"]
    return (f'<li class="place"><div class="pl-main"><span class="pl-name">{L(name)}</span>{extra}</div>'
            f'<p class="pl-dist">{dist}</p>'
            f'<p class="pl-link"><a href="{e(map_link(item))}" rel="noopener" target="_blank">'
            f'{L({"ja": "Googleマップで開く(新しいタブ)", "en": "Open in Google Maps (new tab)"})}</a></p>')


def hotel_rows():
    items = [h for h in guide["hotels"] if h.get("verified")]  # data/guide.json の並び順のまま
    return "".join(place_row(h) + "</li>" for h in items)


def food_rows():
    meal = {"lunch": {"ja": "昼", "en": "Lunch"}, "dinner": {"ja": "夜", "en": "Dinner"}}
    out = ""
    for r in guide["restaurants"]:
        if not r.get("verified"):
            continue
        tags = "".join(f'<span class="meal meal-{m}">{L(meal[m])}</span>' for m in r["meals"])
        extra = f'<span class="pl-kind">{L(r["kind"])}</span>{tags}'
        row = place_row(r, extra)
        if r.get("closed"):
            row += f'<p class="pl-note">{L(r["closed"])}</p>'
        if r.get("note"):
            row += f'<p class="pl-note">{L(r["note"])}</p>'
        out += row + "</li>"
    return out


def guide_section():
    return f'''
<section class="sec guide" id="guide" aria-labelledby="guide-h">
  {room(7, "水沢ガイド", "Mizusawa guide")}
  <h2 id="guide-h" class="lead">{L({"ja": "水沢で過ごす3日間", "en": "Three days in Mizusawa"})}</h2>
  <div class="guide-grid">
    <article id="venue" class="g-card g-venue">
      <h3>{L({"ja": "会場とアクセス", "en": "Venue and access"})}</h3>
      <p>{L(ev["venue"])}</p>
      <p class="muted">{L(ev["venueNote"])}</p>
      <p><a href="{e(ev["mapUrl"])}" rel="noopener" target="_blank">{L({"ja": "Googleマップで開く(新しいタブ)", "en": "Open in Google Maps (new tab)"})}</a></p>
      <p class="muted">{L({"ja": "水沢駅から観測所へは、徒歩(20分程度)またはタクシーをお勧めします。バスは運行本数が限られています。", "en": "From Mizusawa Station to the observatory, we recommend walking (about 20 minutes) or taking a taxi. Buses run infrequently."})}</p>
    </article>
    <article id="stay" class="g-card g-wide">
      <h3>{L({"ja": "宿泊", "en": "Accommodation"})}</h3>
      <div class="keyaki">
        <p class="keyaki-name">{L(guide["keyaki"]["name"])}</p>
        <p>{L(guide["keyaki"]["text"])}</p>
        <p class="muted">{L(guide["keyaki"]["apply"])}</p>
      </div>
      <h4 class="g-sub">{L({"ja": "水沢の宿泊施設", "en": "Hotels in Mizusawa"})}</h4>
      <ul class="places">{hotel_rows()}</ul>
      <p class="muted g-src">{L({"ja": "施設の選定と地図はGoogleマップによります。料金・空室・予約は各施設でご確認ください。", "en": "Places and maps come from Google Maps. Please check rates, availability and booking with each facility."})}</p>
    </article>
    <article id="food" class="g-card g-wide">
      <h3>{L({"ja": "おすすめの食事", "en": "Where to eat"})}</h3>
      <p class="muted">{L({"ja": "世話人が選んだ9軒です。", "en": "Nine places chosen by the organizers."})}</p>
      <ul class="places">{food_rows()}</ul>
      <p class="muted g-src">{L({"ja": "定休日はGoogleマップの通常営業時間に基づく目安です。臨時休業や時間の変更があるため、お出かけ前にご確認ください。", "en": "Closed days are based on the regular hours shown on Google Maps and may change. Please check before you go."})}</p>
    </article>
    <article id="excursion" class="g-card">
      <h3>{L({"ja": "エクスカーション", "en": "Excursion"})}</h3>
      <p>{L({"ja": "2日目の午後(約3時間)に、水沢VLBI観測所の見学とアンテナ見学を予定しています。", "en": "On the afternoon of Day 2 (about 3 hours): a tour of Mizusawa VLBI Observatory and its antennas."})}</p>
    </article>
    <article id="leisure" class="g-card">
      <h3>{L({"ja": "周辺のレジャー", "en": "Nearby leisure"})}</h3>
      <p><a href="https://www.getokogen.com/winter/" rel="noopener" target="_blank">{L({"ja": "夏油高原スキー場(岩手県北上市)", "en": "Getokogen Ski Resort (Kitakami, Iwate)"})}</a></p>
      <p>{L({"ja": "豪雪とパウダースノーで知られ、ツリーランエリアや夏油高原温泉もあります。", "en": "Known for heavy snowfall and powder snow, with a tree-run area and the Getokogen hot spring."})}</p>
      <p class="muted">{L({"ja": "営業状況は変わるため、公式サイトで最新の情報をご確認ください。", "en": "Operating status changes, so please check the official site for the latest information."})}</p>
    </article>
  </div>
</section>'''


# ---------- organizers ----------
def organizers_section():
    groups = ""
    for g in organizers_data["groups"]:
        rows = "".join(
            f'<li><span class="o-name">{L(m["name"])}</span><span class="o-aff">{L(m["affiliation"])}</span></li>'
            for m in g["members"])
        groups += f'<div class="o-group"><h3>{L(g["title"])}</h3><ul class="o-list">{rows}</ul></div>'
    return f'''
<section class="sec organizers" id="organizers" aria-labelledby="organizers-h">
  {room(8, "世話人", "Organizers")}
  <h2 id="organizers-h" class="lead">{L({"ja": "世話人", "en": "Organizers"})}</h2>
  <div class="o-groups">{groups}</div>
</section>'''


# ---------- footer ----------
def footer():
    ups = "".join(
        f'<li><time datetime="{e(u["date"])}">{e(u["date"])}</time><span>{L(u["text"])}</span></li>' for u in updates)
    cr = "".join(f"<li>{L(c)}</li>" for c in credits)
    return f'''
<footer class="site-footer" id="footer">
  <div class="foot-grid">
    <div>
      <h2 class="foot-h">{L({"ja": "更新情報", "en": "Updates"})}</h2>
      <ul class="updates">{ups}</ul>
    </div>
    <div>
      <h2 class="foot-h">{L({"ja": "連絡先", "en": "Contact"})}</h2>
      <p>{L(ev["contact"]["name"])}<br><a href="mailto:{e(ev["contact"]["email"])}">{e(ev["contact"]["email"])}</a></p>
      <h2 class="foot-h">{L({"ja": "関連リンク", "en": "Links"})}</h2>
      <p><a href="https://www.miz.nao.ac.jp/" rel="noopener" target="_blank">{L({"ja": "水沢VLBI観測所", "en": "Mizusawa VLBI Observatory"})}</a><br>
      <a href="privacy/index.html">{L({"ja": "個人情報の取り扱い", "en": "Privacy"})}</a></p>
    </div>
    <div>
      <h2 class="foot-h">{L({"ja": "画像の出典", "en": "Image credits"})}</h2>
      <ul class="credits">{cr}</ul>
    </div>
  </div>
  <p class="ack">{L(ev["acknowledgement"])}</p>
  <p class="copy">&copy; 2027 {L({"ja": "高速電波バースト研究会 世話人", "en": "FRB Workshop organizers"})}</p>
</footer>'''


# ---------- page ----------
def page(body, title_ja, title_en, desc_ja, desc_en, prefix="", extra_cls=""):
    page_url = SITE_URL if not prefix else SITE_URL + "privacy/"
    return f'''<!doctype html>
<html lang="ja" data-lang="ja">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%276%27 fill=%27%230a1633%27/%3E%3Cg fill=%27%2300a8c6%27%3E%3Ccircle cx=%277%27 cy=%277%27 r=%272.4%27/%3E%3Ccircle cx=%2713%27 cy=%2716%27 r=%272.2%27/%3E%3Ccircle cx=%2720%27 cy=%2722%27 r=%272%27/%3E%3Ccircle cx=%2726%27 cy=%2726%27 r=%271.8%27/%3E%3C/g%3E%3C/svg%3E">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title_ja)}</title>
<meta name="description" content="{e(desc_ja)}" data-ja="{e(desc_ja)}" data-en="{e(desc_en)}">
<meta property="og:title" content="{e(title_ja)}">
<meta property="og:description" content="{e(desc_ja)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{SITE_URL}assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title_ja)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{page_url}">
<meta name="theme-color" content="#0a1633">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script>document.documentElement.classList.add("js");try{{var q=new URLSearchParams(location.search).get("lang")||localStorage.getItem("lang");if(q==="en"){{document.documentElement.dataset.lang="en";document.documentElement.lang="en";}}}}catch(e){{}}</script>
<script src="{prefix}assets/main.js" defer data-ja-title="{e(title_ja)}" data-en-title="{e(title_en)}"></script>
</head>
<body class="{extra_cls}">
{body}
</body>
</html>
'''


def main():
    title_ja = f'{ev["title"]["ja"]}:{ev["subtitle"]["ja"]}'
    title_en = f'{ev["title"]["en"]}: {ev["subtitle"]["en"]}'
    desc_ja = "観測と理論の両面からFRB・パルサー研究を語り合う、国内の研究会。2027年2月17日〜19日、国立天文台 水沢VLBI観測所(岩手県奥州市)。"
    desc_en = "A Japanese workshop on FRBs and pulsars, bringing observation and theory together. February 17-19, 2027, at Mizusawa VLBI Observatory, NAOJ (Oshu, Iwate)."
    body = (header() + '<main id="main">' + hero() + about() + program_section()
            + speakers_section() + participants_section() + register_section() + research_section() + guide_section()
            + organizers_section() + "</main>" + footer())
    (ROOT / "index.html").write_text(page(body, title_ja, title_en, desc_ja, desc_en), encoding="utf-8")

    privacy_body = (header().replace('href="#', 'href="../index.html#') + '<main id="main" class="doc">' + f'''
<section class="sec doc-in">
  <h1 class="lead">{L({"ja": "個人情報の取り扱い", "en": "Privacy"})}</h1>
  <p>{L({"ja": "参加者一覧には、参加登録された方の氏名・所属と、そのうち講演を申し込まれた方の講演タイトルだけを表示します。登録フォームで掲載を希望しないと回答された方は、表示しません。メールアドレスなどの連絡先や、登録フォームのその他の回答は、このサイトに載せません。", "en": "The participant list shows only the name and affiliation of registrants and, for those who submit a talk, the talk title. People who check the opt-out box on the registration form are not shown. Email addresses and other answers from the registration form are never shown on this site."})}</p>
  <p>{L({"ja": "掲載の取り下げ、訂正は、世話人へメールでご連絡ください。確認でき次第、速やかに反映します。", "en": "To be removed or corrected, email the organizers. Changes are made promptly once confirmed."})}</p>
  <p>{L({"ja": "参加者一覧は、登録フォームの回答からGoogle Apps Scriptを通して自動で表示されます。一覧を開いたとき、お使いのブラウザがGoogleのサーバーに接続します。", "en": "The participant list is generated automatically from the registration form through Google Apps Script. When the list loads, your browser connects to Google's servers."})}</p>
  <p>{L({"ja": "このサイトはアクセス解析やCookieを使いません。", "en": "This site uses no analytics and no cookies."})}</p>
  <p>{L({"ja": "連絡先", "en": "Contact"})}: <a href="mailto:{e(ev["contact"]["email"])}">{e(ev["contact"]["email"])}</a></p>
  <p><a href="../index.html">{L({"ja": "トップへ戻る", "en": "Back to the top page"})}</a></p>
</section>''' + "</main>")
    privacy_body = privacy_body.replace('<a class="brand" href="../#top"', '<a class="brand" href="../index.html"')
    (ROOT / "privacy").mkdir(exist_ok=True)
    (ROOT / "privacy" / "index.html").write_text(
        page(privacy_body, "個人情報の取り扱い|FRB研究会 2027", "Privacy | FRB Workshop 2027",
             "参加者一覧の掲載と個人情報の取り扱いについて。", "How the participant list and personal data are handled.", prefix="../"),
        encoding="utf-8")

    (ROOT / "assets").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "src" / "style.css", ROOT / "assets" / "style.css")
    shutil.copyfile(ROOT / "src" / "main.js", ROOT / "assets" / "main.js")
    if (ROOT / "src" / "img").is_dir():
        shutil.copytree(ROOT / "src" / "img", ROOT / "assets" / "img", dirs_exist_ok=True)
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print("built: index.html, privacy/index.html, assets/")


if __name__ == "__main__":
    main()
