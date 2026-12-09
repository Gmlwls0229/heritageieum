#!/usr/bin/env python3
"""content/*.json 을 읽어 _site/ 에 완성된 웹사이트를 만듭니다.

관리자 화면(Pages CMS)에서 내용을 저장하면 GitHub Actions 가 이 파일을 실행해
사이트를 새로 만들고 heritageieum.kr 에 올립니다. 파이썬 기본 기능만 씁니다.

내 컴퓨터에서 확인:  python3 build.py  →  _site/index.html
"""
import datetime
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"


def load(name):
    with open(CONTENT / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


# ---------- 글자 다루기 ----------
def e(text):
    return html.escape(str(text or ""), quote=True)


def nl(text):
    """줄바꿈을 <br> 로."""
    return e(text).replace("\n", "<br>")


def mark(text):
    """**강조** 를 색 강조로, 줄바꿈을 <br> 로."""
    return re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", nl(text))


def paras(text):
    """빈 줄로 나눈 문단을 <p> 로."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", str(text or "")) if b.strip()]
    return "".join(f"<p>{nl(b)}</p>" for b in blocks)


def won(n):
    n = int(n or 0)
    if n and n % 10000 == 0:
        return f"{n // 10000:,}만 원"
    return f"{n:,}원"


def youtube_id(url):
    """유튜브 주소(보통 주소, 짧은 주소, 쇼츠, 임베드)에서 영상 ID만 꺼냅니다."""
    url = (url or "").strip()
    for pat in (r"[?&]v=([\w-]{11})", r"youtu\.be/([\w-]{11})", r"/shorts/([\w-]{11})", r"/embed/([\w-]{11})", r"/live/([\w-]{11})"):
        m = re.search(pat, url)
        if m:
            return m.group(1)
    return url if re.fullmatch(r"[\w-]{11}", url) else ""


def img_url(path):
    return e(path) if path else ""


# ---------- 아이콘 ----------
def svg(body, color):
    """두 톤 아이콘: 선은 팀 색, 면은 같은 색을 옅게."""
    return (f'<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="{color}" color="{color}" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


T = 'fill="currentColor" fill-opacity=".18"'
ICONS = {
    # 교회
    "church": f'<path {T} d="M5 21v-9.5l7-4 7 4V21z"/><path d="M12 2.5v4.5M10 4.5h4M5 21v-9.5l7-4 7 4V21M3 21h18M10 21v-3.5a2 2 0 0 1 4 0V21"/>',
    # 카메라
    "camera": f'<path {T} d="M3 9a2 2 0 0 1 2-2h2l1.5-2h7L17 7h2a2 2 0 0 1 2 2v8.5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M3 9a2 2 0 0 1 2-2h2l1.5-2h7L17 7h2a2 2 0 0 1 2 2v8.5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><circle cx="12" cy="13" r="3.4"/><circle cx="17.6" cy="10" r=".5" fill="currentColor" stroke="none"/>',
    # 김이 나는 국그릇 (곰탕)
    "soup": f'<path {T} d="M3.5 12.5h17a8.5 7 0 0 1-17 0z"/><path d="M3.5 12.5h17a8.5 7 0 0 1-17 0zM8.5 20.5h7M9 4.5c-.9 1 .9 2 0 3.2M12 3.5c-.9 1 .9 2 0 3.2M15 4.5c-.9 1 .9 2 0 3.2"/>',
    # 마이크
    "mic": f'<rect {T} x="9" y="2.8" width="6" height="11" rx="3"/><rect x="9" y="2.8" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M9 21h6"/>',
    # 음표
    "music": f'<circle {T} cx="7" cy="17.5" r="2.6"/><circle {T} cx="17" cy="15.5" r="2.6"/><path d="M9.6 17.5V6.2l10-2v11.3M9.6 9.6l10-2"/><circle cx="7" cy="17.5" r="2.6"/><circle cx="17" cy="15.5" r="2.6"/>',
    # 선물 상자
    "gift": f'<path {T} d="M4.5 11.5h15V20a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1z"/><rect x="3" y="7.5" width="18" height="4" rx="1"/><path d="M4.5 11.5V20a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-8.5M12 7.5V21M12 7.5C10.8 4.6 7 4.3 7 6.3s3.4 1.2 5 1.2zM12 7.5c1.2-2.9 5-3.2 5-1.2s-3.4 1.2-5 1.2z"/>',
    # 액자
    "frame": f'<rect {T} x="5.5" y="5.5" width="13" height="13" rx="1"/><rect x="3" y="3" width="18" height="18" rx="2"/><rect x="5.5" y="5.5" width="13" height="13" rx="1"/><circle cx="12" cy="10.5" r="2"/><path d="M8.5 16.5c.6-1.8 2-2.8 3.5-2.8s2.9 1 3.5 2.8"/>',
    # 달력
    "calendar": f'<rect {T} x="3.5" y="5" width="17" height="15.5" rx="2"/><rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4M9 14.5l2 2 4-4"/>',
    # 하트
    "heart": f'<path {T} d="M12 20.5s-7.5-4.6-7.5-10.3A4.2 4.2 0 0 1 12 7.6a4.2 4.2 0 0 1 7.5 2.6c0 5.7-7.5 10.3-7.5 10.3z"/><path d="M12 20.5s-7.5-4.6-7.5-10.3A4.2 4.2 0 0 1 12 7.6a4.2 4.2 0 0 1 7.5 2.6c0 5.7-7.5 10.3-7.5 10.3z"/>',
    # 차
    "car": f'<path {T} d="M3.5 16.5v-4l2-5.5h13l2 5.5v4z"/><path d="M3.5 16.5v-4l2-5.5h13l2 5.5v4h-17zM3.5 12.5h17"/><circle cx="7.5" cy="17.5" r="1.8"/><circle cx="16.5" cy="17.5" r="1.8"/>',
}
ICONS["sunrise"] = (f'<path {T} d="M6.5 16a5.5 5.5 0 0 1 11 0z"/>'
                   '<path d="M6.5 16a5.5 5.5 0 0 1 11 0M3 16h18M8 19.5h8M12 5v2.6M5.3 8.8l1.8 1.8M18.7 8.8l-1.8 1.8"/>')
ICONS["stage"] = (f'<path {T} d="M12 3.2l1.5 4.2 4.2 1.5-4.2 1.5L12 14.6l-1.5-4.2-4.2-1.5 4.2-1.5z"/>'
                 '<path d="M12 3.2l1.5 4.2 4.2 1.5-4.2 1.5L12 14.6l-1.5-4.2-4.2-1.5 4.2-1.5zM18.6 2.8v2.8M17.2 4.2H20M5.4 12.6v2.2M4.3 13.7h2.2M3.5 18h17M6.5 21h11"/>')
ICONS["bible"] = (f'<path {T} d="M3 5.6c3-1.1 6-1 9 1 3-2 6-2.1 9-1v13c-3-1.1-6-1-9 1-3-2-6-2.1-9-1z"/>'
                 '<path d="M3 5.6c3-1.1 6-1 9 1 3-2 6-2.1 9-1v13c-3-1.1-6-1-9 1-3-2-6-2.1-9-1zM12 6.6v13M16.5 8.6v4.2M14.9 10.2h3.2"/>')
ICONS["chat"] = ICONS["calendar"]
ICONS["praise"] = ICONS["mic"]
ICONS["meal"] = ICONS["soup"]
ICONS["people"] = ICONS["heart"]
TEAM_COLORS = {"jjok": ("var(--jjok)", "var(--jjok-pale)"), "hong": ("var(--hong)", "var(--hong-pale)"),
               "chija": ("var(--chija-deep)", "var(--chija-pale)"), "ok": ("var(--ok-ink)", "var(--ok-pale)"),
               "so": ("var(--ink-2)", "var(--so-deep)")}
PIN = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="#c8372d" aria-hidden="true"><path d="M12 21s-7-4.5-7-10a4 4 0 0 1 '
       '7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/></svg>')
MARK = '<span class="mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'


def team_who(name, teams):
    """단계의 담당 팀 이름표 색."""
    for t in teams:
        if t.get("name") == name:
            return " w-" + (t.get("color") or "so")
    return None


# ---------- 페이지 ----------
def build(preview=False):
    basic, home, teams, day = load("basic"), load("home"), load("teams"), load("day")
    photo, about, give, faq = load("photo"), load("about"), load("give"), load("faq")
    team_list = teams.get("teams", [])
    domain = (basic.get("domain") or "").rstrip("/")
    css = (ROOT / "templates" / "style.css").read_text(encoding="utf-8")
    js = (ROOT / "templates" / "script.js").read_text(encoding="utf-8")
    team_names = " · ".join(e(t.get("name")) for t in team_list)

    # 검색엔진용 단체 정보
    ld = {
        "@context": "https://schema.org", "@type": "Organization",
        "name": basic.get("name"), "url": domain + "/",
        "alternateName": [basic.get("short_name"), "헤리티지 이음", "Heritage Ieum"],
        "description": basic.get("description"),
        "subOrganization": [{"@type": "Organization", "name": t.get("name")} for t in team_list],
        "sameAs": [c.get("url") for c in (basic.get("youtube_channels") or []) if c.get("url")] or [u for u in [basic.get("youtube_url")] if u and u.rstrip("/") != "https://www.youtube.com"],
    }
    keywords = ", ".join([basic.get("short_name", ""), basic.get("name", ""), "헤리티지 이음"]
                         + [t.get("name", "") for t in team_list]
                         + ["크로스오버 찬양팀", "찬양 특별공연", "장수사진", "영정사진 봉사", "교회 섬김", "선교팀 후원"])
    meta_extra = ""
    if basic.get("share_image"):
        meta_extra += f'<meta property="og:image" content="{e(domain + basic["share_image"])}">\n'
    if basic.get("naver_verification"):
        meta_extra += f'<meta name="naver-site-verification" content="{e(basic["naver_verification"])}">\n'
    if basic.get("google_verification"):
        meta_extra += f'<meta name="google-site-verification" content="{e(basic["google_verification"])}">\n'

    # 네 팀 조각보
    quilt = []
    for i, t in enumerate(team_list):
        pos = f"q{i}" if i < 4 else "qx"
        quilt.append(
            f'<article class="patch p-{e(t.get("color") or "so")} {pos}">'
            + (f'<span class="tag">{e(t.get("tag"))}</span>' if t.get("tag") else "")
            + f'<h3>{e(t.get("name"))}</h3>'
            f'<p>{nl(t.get("desc"))}</p>'
            + (f'<span class="meta">{e(t.get("meta"))}</span>' if t.get("meta") else "")
            + "</article>")
    if teams.get("request_text"):
        quilt.append(f'<div class="patch p-so p-req"><p>{nl(teams.get("request_text"))}</p>'
                     f'<a class="btn btn-jjok" href="#give">{e(teams.get("request_button") or "방문 요청하기")}</a></div>')

    # 섬김의 하루
    steps = []
    for i, s in enumerate(day.get("steps", [])):
        tc = next((t.get("color") for t in team_list if t.get("name") == s.get("team")), "so")
        ink, bg = TEAM_COLORS.get(tc, TEAM_COLORS["so"])
        icon = svg(ICONS.get(s.get("icon"), ICONS["heart"]), ink)
        who_cls = team_who(s.get("team"), team_list)
        who = (f'<span class="who{who_cls}">{e(s.get("team"))}</span>' if who_cls is not None
               else (f'<small>{e(s.get("team"))}</small>' if s.get("team") else ""))
        steps.append((s.get("phase") or "",
                      f'<div class="step"><div class="dot" style="background:{bg}">{icon}<b>{i + 1}</b></div>'
                      f'<h3>{e(s.get("title"))}</h3><p>{nl(s.get("desc"))}</p>{who}</div>'))
    # 같은 묶음 이름이 이어지는 단계끼리 한 덩어리로
    groups = []
    for ph, html_ in steps:
        if groups and groups[-1][0] == ph:
            groups[-1][1].append(html_)
        else:
            groups.append([ph, [html_]])
    flow_html = "".join(
        f'<div class="phase{" phase-main" if ph == "예배" else ""}" style="--n:{len(items)}">'
        + (f'<span class="ph-label">{e(ph)}</span>' if ph else "")
        + f'<div class="ph-steps">{"".join(items)}</div></div>'
        for ph, items in groups)

    # 장수사진
    frame_pic = (f'<img src="{img_url(photo["frame_photo"])}" alt="{e(photo.get("frame_caption"))}" loading="lazy">'
                 + (f'<span class="pic-badge">{e(photo["frame_badge"])}</span>' if photo.get("frame_badge") else "")
                 if photo.get("frame_photo") else "장수사진 자리")
    pf_steps = "".join(f'<li><b>{i + 1}</b><div><h3>{e(s.get("title"))}</h3><p>{nl(s.get("desc"))}</p></div></li>'
                       for i, s in enumerate(photo.get("steps", [])))
    notes = "".join(f'<div class="paper"><p class="hand">{nl(n.get("text"))}</p><small>{e(n.get("who"))}</small></div>'
                    for n in photo.get("notes", []))

    # 비전
    road_colors = ["p-hong", "p-chija", "p-ok", "p-so"]
    road = "".join(f'<div class="patch {road_colors[i % 4]}">'
                   + (f'<span class="when">{e(v.get("when"))}</span>' if v.get("when") else "")
                   +
                   f'<h3>{e(v.get("title"))}</h3><p>{nl(v.get("desc"))}</p></div>'
                   for i, v in enumerate(about.get("vision", [])))

    # 팀 카드
    tcards = []
    for t in team_list:
        ink, pale = TEAM_COLORS.get(t.get("color"), TEAM_COLORS["so"])
        ph = (f'<div class="ph" style="background:{pale}"><img src="{img_url(t["photo"])}" alt="{e(t.get("name"))} 사진" loading="lazy">'
              + (f'<span class="pic-badge">{e(t["photo_note"])}</span>' if t.get("photo_note") else "") + '</div>'
              if t.get("photo") else f'<div class="ph" style="background:{pale}">팀 사진</div>')
        who = " · ".join(x for x in [f'팀장 {e(t["leader"])}' if t.get("leader") else "",
                                      f'{e(t["members"])}' if t.get("members") else ""] if x)
        tcards.append(f'<div class="tcard">{ph}<span class="team-badge"><i style="background:{ink}"></i>{e(t.get("tag") or t.get("role"))}</span>'
                      f'<h3>{e(t.get("name"))}</h3><p>{e(t.get("role"))}</p>'
                      + (f'<p class="lead-name">{who}</p>' if who else "") + "</div>")

    facts = "".join(f"<dt>{k}</dt><dd>{e(v)}</dd>" for k, v in
                    [("시작", about.get("founded")), ("함께하는 사람", about.get("people")), ("함께하는 교회", about.get("church")),
                     ("활동 지역", about.get("region")), ("소속", about.get("affiliation"))] if v)

    # 후원
    amounts = give.get("amounts", [])
    default_i = 1 if len(amounts) > 1 else 0
    amt_btns = "".join(f'<button type="button" id="amt{i}" data-i="{i}" aria-pressed="{"true" if i == default_i else "false"}">{won(a.get("amount"))}</button>'
                       for i, a in enumerate(amounts))
    give_data = json.dumps({"amounts": [{"once": a.get("once", ""), "monthly": a.get("monthly", "")} for a in amounts],
                            "once_note": give.get("once_note", ""), "monthly_note": give.get("monthly_note", ""),
                            "default": default_i}, ensure_ascii=False).replace("</", "<\\/")
    use_colors = ["var(--chija-deep)", "var(--hong)", "var(--jjok)", "var(--ok-ink)", "var(--ink-2)"]
    usage = give.get("usage", [])
    use_bar = "".join(f'<i style="width:{float(u.get("percent") or 0)}%;background:{use_colors[i % 5]}"></i>' for i, u in enumerate(usage))
    use_legend = "".join(f'<span style="--c:{use_colors[i % 5]}">{e(u.get("label"))} <b>{e(u.get("percent"))}%</b></span>' for i, u in enumerate(usage))
    supporters = give.get("supporters") or []
    def sup_chip(x):
        m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*$", x)
        return (f'<li>{e(m.group(1))}<small>({e(m.group(2))})</small></li>' if m else f'<li>{e(x)}</li>')
    sup_html = (f'<div class="sup-main"><div class="sup-head"><b>함께하는 분들</b>'
                f'<button type="button" class="sup-more" aria-expanded="false" hidden>전체보기</button></div>'
                f'<ul class="sup-list">{"".join(sup_chip(x) for x in supporters)}</ul>'
                f'<p class="sup-note">( ) 안은 계좌번호 또는 전화번호 뒤 두 자리입니다.</p></div>'
                f'<a class="btn btn-chija" href="#give">함께하기</a>' if supporters else
                '<div><b>함께하는 분들</b><p>후원해 주신 교회와 단체, 개인의 이름을 이 자리에 감사히 싣습니다.</p></div>'
                '<a class="btn btn-chija" href="#give">첫 후원자가 되어 주세요</a>')

    faq_html = "".join(f'<details><summary>{e(f.get("q"))}</summary>{paras(f.get("a"))}</details>' for f in faq.get("items", []))

    yt = e(basic.get("youtube_url") or "https://www.youtube.com/")
    chans = [c for c in (basic.get("youtube_channels") or []) if c.get("url")]
    if not chans:
        chans = [{"label": "유튜브 채널", "note": "", "url": basic.get("youtube_url") or "https://www.youtube.com/"}]
    play_btns = "".join(
        f'<a class="play" href="{e(c["url"])}" target="_blank" rel="noopener"><b aria-hidden="true">▶</b>'
        f'<span class="play-txt"><small>{e(c.get("note"))}</small>{e(c.get("label"))}</span></a>' for c in chans)
    foot_btns = "".join(
        f'<a class="btn btn-line yt-btn" href="{e(c["url"])}" target="_blank" rel="noopener">'
        f'<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>'
        f'{e(c.get("label"))} ↗</a>' for c in chans)
    vids = []
    for v in home.get("banner_videos") or []:
        vid = youtube_id(v.get("url"))
        if not vid:
            continue
        src = (f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&mute=1&loop=1&playlist={vid}"
               "&controls=0&playsinline=1&rel=0&modestbranding=1&iv_load_policy=3&cc_load_policy=0&enablejsapi=1")
        if preview:
            # 미리보기 판(아티팩트)은 다른 사이트 영상을 넣을 수 없어서, 대표 이미지 + 유튜브 링크로 대신합니다.
            vids.append(
                f'<a class="video-banner vb-thumb" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">'
                f'<img src="images/yt-{vid}.jpg" alt="{e(v.get("title"))} 영상" loading="lazy">'
                '<span class="vb-play" aria-hidden="true"><svg width="30" height="30" viewBox="0 0 24 24"><path fill="#fff" d="M8 5v14l11-7z"/></svg></span>'
                f'<div class="vb-cap"><b>{e(v.get("title"))}</b><span>{e(v.get("caption"))}</span><em>유튜브에서 보기 ↗</em></div></a>')
            continue
        vids.append(
            f'<div class="video-banner"><iframe class="banner-video" src="{src}" title="{e(v.get("title") or "찬양 영상")}" '
            'allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>'
            '<div class="vb-ctrl"><button type="button" class="pp" aria-pressed="false">일시정지</button>'
            '<button type="button" class="sound" aria-pressed="false">소리 켜기</button></div>'
            f'<div class="vb-cap"><b>{e(v.get("title"))}</b><span>{e(v.get("caption"))}</span>'
            f'<a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">유튜브에서 보기 ↗</a></div></div>')
    if vids:
        banner = f'<div class="wrap video-banner-wrap"><div class="vb-grid n{min(len(vids), 3)}">{"".join(vids)}</div></div>'
    else:
        banner = ('<div class="wrap video-banner-wrap"><div class="video-banner"><div class="vb-empty">'
                  '관리자 화면 → 첫 화면 → 배너 영상에 유튜브 주소를 넣으면 여기에서 계속 재생됩니다.</div></div></div>')

    page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(basic.get("name"))}</title>
<meta name="description" content="{e(basic.get("description"))}">
<meta name="keywords" content="{e(keywords)}">
<link rel="canonical" href="{e(domain)}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(basic.get("name"))}">
<meta property="og:title" content="{e(basic.get("name"))} · {e(basic.get("slogan"))}">
<meta property="og:description" content="{e(basic.get("description"))}">
<meta property="og:url" content="{e(domain)}/">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
{meta_extra}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&family=Nanum+Pen+Script&family=Nanum+Myeongjo:wght@700&display=swap">
<style>
html,body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}
{css}
.quilt .q0{{grid-column:span 2;grid-row:span 2;min-height:340px;justify-content:flex-end}}
.quilt .q1{{grid-column:span 4;grid-row:auto;min-height:0}}
.quilt .q2,.quilt .q3,.quilt .qx{{grid-column:span 2;grid-row:auto;min-height:0}}
.quilt .p-jjok:not(.q0){{justify-content:flex-start}}
.quilt .p-req{{grid-column:span 6}}
.ph img,.frame .pic img{{width:100%;height:100%;object-fit:cover;display:block;border-radius:inherit}}
.road .patch{{grid-column:auto}}
@media (max-width:860px){{.quilt .q0,.quilt .q1,.quilt .p-req{{grid-column:span 2}}.quilt .q2,.quilt .q3,.quilt .qx{{grid-column:span 1}}.quilt .q0{{min-height:260px}}}}
@media (max-width:520px){{.quilt .q2,.quilt .q3,.quilt .qx{{grid-column:span 2}}}}
</style>
</head>
<body>
<header class="site-header" id="hdr">
  <div class="wrap">
    <a class="brand" href="#top" aria-label="{e(basic.get("short_name"))} 처음으로">{MARK}{e(basic.get("short_name"))}</a>
    <nav aria-label="주요 메뉴">
      <a class="txt" href="#teams">함께하는 팀</a>
      <a class="txt" href="#day">섬김의 하루</a>
      <a class="txt" href="#photo">장수사진</a>
      <a class="txt" href="#vision">비전</a>
      <a class="btn btn-white" href="#give">후원하기</a>
    </nav>
  </div>
</header>

<main id="top">
  <div class="hero on-jjok">
    <div class="wrap">
      <h1>{nl(home.get("hero_title"))}</h1>
      <div class="stitch" aria-hidden="true"><i></i><i></i><i></i></div>
      <p class="sub">{nl(home.get("hero_subtitle"))}</p>
      <div class="cta">
        <a class="btn btn-chija" href="#give">{e(home.get("hero_button"))} <span aria-hidden="true">→</span></a>
        <a class="btn btn-line" href="#teams">함께하는 팀 보기</a>
      </div>
    </div>

  <div class="wrap letter-wrap">
    <div class="letter">
      <div class="stamp" aria-hidden="true">{MARK}</div>
      <p class="hand">{"".join(f'<span class="ln">{e(x)}</span>' for x in (home.get("letter_text") or "").split(chr(10)) if x.strip())}</p>
      <p class="hand from">{e(home.get("letter_from"))}<small>{e(home.get("letter_note"))}</small></p>
      <div class="letter-foot">
        <div class="note-card">
          <span class="kicker">{PIN.replace('width="14" height="14"', 'width="16" height="16"')}{e(home.get("card_title"))}</span>
          <p>{"".join(f'<span class="ln">{e(x)}</span>' for x in (home.get("card_text") or "").split(chr(10)) if x.strip())}</p>
          <small>{team_names}</small>
        </div>
        <div class="play-group">{play_btns}</div>
      </div>
    </div>
  </div>

  </div>

  {banner}

  <section id="teams">
    <div class="wrap">
      <div class="sec-head">
        <p class="kick">{e(teams.get("kick") or "함께하는 팀")}</p>
        <h2>{nl(teams.get("title"))}</h2>
        <p>{nl(teams.get("intro"))}</p>
      </div>
      <div class="quilt">{"".join(quilt)}</div>
    </div>
  </section>

  <section id="day" style="padding-top:0">
    <div class="wrap">
      <div class="sec-head">
        <p class="kick">섬김의 하루</p>
        <h2>{nl(day.get("title"))}</h2>
        <p>{nl(day.get("intro"))}</p>
      </div>
      <div class="steps-box simple" style="--n:{len(steps)}">{"".join(h for _, h in steps)}</div>
    </div>
  </section>

  <section class="letters" id="photo">
    <div class="wrap">
      <div class="sec-head">
        <p class="kick">장수사진</p>
        <h2>{nl(photo.get("title"))}</h2>
        <p>{nl(photo.get("intro"))}</p>
      </div>
      <div class="photo-feature">
        <div class="frame"><div class="pic">{frame_pic}</div><p class="cap">{e(photo.get("frame_caption"))}</p></div>
        <ol class="pf-steps">{pf_steps}</ol>
      </div>
      <div class="notes" id="notes" style="margin-top:44px;grid-template-columns:repeat(3,1fr)">{notes}</div>
    </div>
  </section>

  <section class="vision" id="vision">
    <div class="wrap">
      <div class="sec-head" style="margin-bottom:24px"><p class="kick">비전</p></div>
      <p class="vision-quote">{mark(about.get("vision_quote"))}</p>
      <div class="road">{road}</div>
    </div>
  </section>

  <section id="about">
    <div class="wrap">
      <div class="sec-head"><p class="kick">팀 소개</p><h2>{nl(about.get("about_title"))}</h2></div>
      <div class="team-top">
        <div class="name-patch on-jjok">
          <div class="word">{e(basic.get("short_name"))}</div>
          <p>{nl(about.get("name_meaning"))}</p>
          <dl>{facts}</dl>
        </div>
        <div class="team-story">
          <p class="lead">{nl(about.get("lead"))}</p>
          <div style="margin-top:18px">{paras(about.get("story"))}</div>
        </div>
      </div>
      <div class="teams">{"".join(tcards)}</div>
    </div>
  </section>

  <section class="give on-jjok" id="give">
    <div class="wrap">
      <div class="sec-head">
        <p class="kick">후원</p>
        <h2>{nl(give.get("title"))}</h2>
        <p>{nl(give.get("intro"))}</p>
      </div>
      <div class="give-grid">
        <div class="panel">
          <h3>계좌로 후원하기</h3>
          <p class="sub">금액을 고르면 그 후원으로 할 수 있는 일을 보여 드려요.</p>
          <div class="tabs" role="tablist" aria-label="후원 방식">
            <button type="button" role="tab" id="tab-month" aria-selected="true">매달 후원</button>
            <button type="button" role="tab" id="tab-once" aria-selected="false">한 번 후원</button>
          </div>
          <div class="amounts" role="group" aria-label="후원 금액">{amt_btns}</div>
          <p class="impact" id="impact" aria-live="polite"></p>
          <div class="acc">
            <small><span class="bank">{e(basic.get("bank_name"))}</span> · 예금주 <b class="holder">{e(basic.get("bank_holder"))}</b></small>
            <div class="acc-row"><span class="no" id="accNo">{e(basic.get("bank_number"))}</span><button type="button" class="btn btn-jjok" id="copyAcc" style="padding:11px 18px;font-size:14px">계좌번호 복사</button></div>
          </div>
          <p class="note" id="giveNote"></p>
        </div>
        <div class="side">
          <div class="patch p-chija">
            <span class="tag">후원금은 이렇게 쓰입니다</span>
            <div class="use-bar" aria-hidden="true">{use_bar}</div>
            <div class="legend">{use_legend}</div>
          </div>
          <div class="patch p-hong">
            <span class="tag">교회 방문 요청 · 함께 섬기기</span>
            <p style="color:var(--ink)">{nl(give.get("contact_text"))}</p>
            <p class="contact-who">{e(basic.get("contact_name"))}</p><p style="font-size:20px;font-weight:900;color:var(--ink);user-select:all;margin-top:-6px">{e(basic.get("phone"))}</p>
            {(f'<a class="kakao-chip" href="{e(basic["kakao_url"])}" target="_blank" rel="noopener">' + '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="#191919" d="M12 3.5C6.8 3.5 2.6 6.8 2.6 10.9c0 2.6 1.7 4.9 4.3 6.2l-.9 3.4c-.1.3.3.6.6.4l4-2.6c.5.1.9.1 1.4.1 5.2 0 9.4-3.3 9.4-7.4S17.2 3.5 12 3.5z"/></svg><span>카카오톡 채널</span><b>' + e(basic.get("kakao")) + '</b></a>' if basic.get('kakao_url') else f'<p class="kakao-chip"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="#191919" d="M12 3.5C6.8 3.5 2.6 6.8 2.6 10.9c0 2.6 1.7 4.9 4.3 6.2l-.9 3.4c-.1.3.3.6.6.4l4-2.6c.5.1.9.1 1.4.1 5.2 0 9.4-3.3 9.4-7.4S17.2 3.5 12 3.5z"/></svg><span>카카오톡 채널</span><b>{e(basic.get("kakao"))}</b></p>') if basic.get("kakao") else ""}
          </div>
        </div>
      </div>
      <div class="supporters">{sup_html}</div>
    </div>
  </section>

  <section id="faq">
    <div class="wrap">
      <div class="sec-head"><p class="kick">자주 묻는 질문</p><h2>궁금하신 점</h2></div>
      <div class="faq-box">{faq_html}</div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <div class="top">
      <div><a class="brand" href="#top">{MARK}{e(basic.get("short_name"))}</a><p class="slogan">{e(basic.get("slogan"))}</p><p style="margin-top:6px">{team_names}</p></div>
      <div class="yt-group">{foot_btns}</div>
    </div>
    <div class="bottom"><span>© {e(basic.get("name"))}</span><span>문의 {e(basic.get("contact_name"))} {e(basic.get("phone"))}{f' · 카카오톡 {e(basic.get("kakao"))}' if basic.get("kakao") else ""}</span></div>
  </div>
</footer>

<div class="mgive" id="mgive"><a class="btn btn-chija" href="#give">{e(home.get("hero_button"))}</a></div>
<div class="toast" id="toast" role="status"></div>
<script type="application/json" id="give-data">{give_data}</script>
<script>
{js}
</script>
</body>
</html>
"""

    if preview:
        return page, [youtube_id(v.get("url")) for v in home.get("banner_videos") or [] if youtube_id(v.get("url"))]

    # 출력
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(page, encoding="utf-8")
    static = ROOT / "static"
    for p in static.rglob("*"):
        if p.is_file() and p.name != ".gitkeep":
            dest = OUT / p.relative_to(static)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
    today = datetime.date.today().isoformat()
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{e(domain)}/</loc><lastmod>{today}</lastmod></url>\n</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {domain}/sitemap.xml\n", encoding="utf-8")
    host = re.sub(r"^https?://", "", domain)
    if host:
        (OUT / "CNAME").write_text(host + "\n", encoding="utf-8")
    print(f"완료: {OUT / 'index.html'}")


def build_preview():
    """카톡으로 보낼 미리보기 판: _preview/index.html (Claude 아티팩트용)."""
    import urllib.request
    page, vids = build(preview=True)
    body = re.sub(r"(?s)^.*?<head>", "", page)
    body = body.replace("</head>", "").replace("<body>", "").replace("</body>", "").replace("</html>", "")
    body = body.replace('src="/images/', 'src="images/')
    body = body.replace('<meta charset="utf-8">\n', '').replace('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n', '')
    prev = ROOT / "_preview"
    if prev.exists():
        shutil.rmtree(prev)
    (prev / "images").mkdir(parents=True)
    (prev / "index.html").write_text(body.strip() + "\n", encoding="utf-8")
    for p in (ROOT / "static" / "images").glob("*.jpg"):
        shutil.copy2(p, prev / "images" / p.name)
    for vid in vids:
        dest = prev / "images" / f"yt-{vid}.jpg"
        for q in ("maxresdefault", "hqdefault"):
            try:
                urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{vid}/{q}.jpg", dest)
                break
            except Exception:
                continue
    print(f"미리보기 완료: {prev / 'index.html'}")


if __name__ == "__main__":
    import sys
    if "--preview" in sys.argv:
        build_preview()
    else:
        build()
