#!/usr/bin/env python3
from __future__ import annotations

import calendar
import html
import json
import re
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

from site_layout import apply_layout_to_file, normalize_internal_links
from member_lounge_index import MEMBER_NAMES, write_index as write_member_lounge_index
from generate_members import STAFF

ROOT = Path(__file__).resolve().parents[1]
LOUNGE_LOGS_PATH = ROOT / "src" / "data" / "loungeLogs.json"
LOUNGE_TOPICS_PATH = ROOT / "src" / "data" / "loungeCalendarTopics.json"
WORK_STORIES_PATH = ROOT / "src" / "data" / "workStories.json"
TODAY_ONE_DATA_PATH = ROOT / "src" / "data" / "todayOne.json"
DAILY_QUIZ_DATA_PATH = ROOT / "src" / "data" / "dailyQuiz.json"
INDEX_HTML_PATH = ROOT / "index.html"
LOUNGE_HTML_PATH = ROOT / "lounge.html"
ARCHIVE_DIR = ROOT / "lounge-archive"
SITEMAP_PATH = ROOT / "sitemap.xml"
LOUNGE_ENTRY_IDS_PATH = ROOT / "netlify" / "lib" / "lounge-entry-ids.mjs"
BASE_URL = "https://mainichi-miru.com"

WEEKDAY_EN = {
    "月": "Mon",
    "火": "Tue",
    "水": "Wed",
    "木": "Thu",
    "金": "Fri",
    "土": "Sat",
    "日": "Sun",
}

TIME_SLOT_CLASSES = {
    "08": "time-slot-0800",
    "09": "time-slot-0900",
    "12": "time-slot-1200",
    "13": "time-slot-1300",
    "15": "time-slot-1500",
    "17": "time-slot-1700",
    "18": "time-slot-1800",
    "20": "time-slot-2000",
    "23": "time-slot-2300",
}

STATIC_SITEMAP_PATHS = [
    "ai-game-center/",
    "",
    "en/",
    "about",
    "about/faq/",
    "about/journal/",
    "about/director",
    "about/director/culture",
    "members",
    "members/hono",
    "members/shoma",
    "members/takaken",
    "members/michael",
    "members/dg",
    "members/nemu",
    "members/rei",
    "members/akito",
    "members/kei",
    "members/makoto",
    "members/koto",
    "members/sota",
    "members/pechi",
    "ai-forensics/",
    "works",
    "works/gallery/",
    "office-tour/",
    "lounge/events/summer-river-bbq-2026",
    "lounge",
    "lounge/events/",
    "lounge/market/",
    "lounge/market/archive/",
    "lounge-dictionary",
    "today-one",
    "today-one/archive/",
    "news",
    "news/name-change-20261016",
    "contact",
    "privacy-policy",
]

SPEAKER_DEFAULTS = {
    "ほのちゃん": {
        "speakerClass": "speaker-hono",
        "icon": "image/icon/icon_mmc001.jpg",
        "alt": "ほのちゃんのアイコン",
        "role": "総務課",
    },
    "ショウマ": {
        "speakerClass": "speaker-shoma",
        "icon": "image/icon/icon_mmc002.jpg",
        "alt": "ショウマのアイコン",
        "role": "企画営業部長",
    },
    "たかけん": {
        "speakerClass": "speaker-takaken",
        "icon": "image/icon/icon_mmc003.jpg",
        "alt": "たかけんのアイコン",
        "role": "ゲーム制作部長",
    },
    "マイケル": {
        "speakerClass": "speaker-michael",
        "icon": "image/icon/icon_mmc004.jpg",
        "alt": "マイケルのアイコン",
        "role": "海外調査部",
    },
    "DG": {
        "speakerClass": "speaker-dg",
        "icon": "image/icon/icon_mmc005.jpg",
        "alt": "DGのアイコン",
        "role": "人狼界隈観測課長",
    },
    "ねむちゃん": {
        "speakerClass": "speaker-nemu",
        "icon": "image/icon/icon_mmc006.jpg",
        "alt": "ねむちゃんのアイコン",
        "role": "人事部長",
    },
    "レイちゃん": {
        "speakerClass": "speaker-rei",
        "icon": "image/icon/icon_mmc007.jpg",
        "alt": "レイちゃんのアイコン",
        "role": "ブランドデザイン部 部長",
    },
    "アキト": {
        "speakerClass": "speaker-akito",
        "icon": "image/icon/icon_mmc008.jpg",
        "alt": "アキトのアイコン",
        "role": "開発推進室",
    },
    "ケイ": {
        "speakerClass": "speaker-kei",
        "icon": "image/icon/icon_mmc009.jpg",
        "alt": "ケイのアイコン",
        "role": "広報部長",
    },
    "誠": {
        "speakerClass": "speaker-makoto",
        "icon": "image/icon/icon_mmc010.jpg",
        "alt": "誠のアイコン",
        "role": "AIリテラシー推進室 主任",
    },
    "誠さん": {
        "speakerClass": "speaker-makoto",
        "icon": "image/icon/icon_mmc010.jpg",
        "alt": "誠のアイコン",
        "role": "AIリテラシー推進室 主任",
    },
    "誠主任": {
        "speakerClass": "speaker-makoto",
        "icon": "image/icon/icon_mmc010.jpg",
        "alt": "誠のアイコン",
        "role": "AIリテラシー推進室 主任",
    },
    "コトちゃん": {
        "speakerClass": "speaker-koto",
        "icon": "image/icon/icon_mmc011.jpg",
        "alt": "コトちゃんのアイコン",
        "role": "編集主任",
    },
    "颯太": {
        "speakerClass": "speaker-sota",
        "icon": "image/icon/icon_mmc012.jpg",
        "alt": "颯太のアイコン",
        "role": "ゲーム制作部・ゲーム体験レビュアー",
    },
    "ペチ": {
        "speakerClass": "speaker-pechi",
        "icon": "image/icon/icon_cc001.jpg",
        "alt": "ペチのアイコン",
        "role": "社外協力者",
    },
    "Peco": {
        "speakerClass": "speaker-peco",
        "icon": "image/icon/icon_peco01.webp",
        "alt": "Pecoのアイコン",
        "role": "",
    },
    "ペコ": {
        "speakerClass": "speaker-peco",
        "icon": "image/icon/icon_peco01.webp",
        "alt": "Pecoのアイコン",
        "role": "",
    },
    "ぺこ": {
        "speakerClass": "speaker-peco",
        "icon": "image/icon/icon_peco01.webp",
        "alt": "ぺこのアイコン",
        "role": "社内共用ロボット",
    },
    "所長": {
        "speakerClass": "speaker-director",
        "icon": "",
        "iconText": "所",
        "alt": "所長のアイコン",
        "role": "毎日見る株式会社 所長",
    },
    "所": {
        "speakerClass": "speaker-director",
        "icon": "",
        "iconText": "所",
        "alt": "所長のアイコン",
        "role": "毎日見る株式会社 所長",
    },
}

GROUP_SPEAKER_DEFAULTS = {
    "speakerClass": "speaker-group",
    "icon": "",
    "iconText": "全",
    "alt": "複数人のアイコン",
    "role": "",
}
GROUP_SPEAKER_PATTERN = re.compile(
    r"^(?:全員|みんな|一同|(?:周りの)?(?:[0-9]+|[一二三四五六七八九十]+)"
    r"(?:[〜～-](?:[0-9]+|[一二三四五六七八九十]+))?人(?:とも)?)$"
)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


CURRENT_SPEAKER_ROLES = {
    "ほのちゃん": "総務部／経理部",
    "マイケル": "海外調査部長",
    "アキト": "開発推進部",
    "誠": "AIリテラシー推進部長",
    "誠さん": "AIリテラシー推進部長",
    "誠主任": "AIリテラシー推進部長",
    "コトちゃん": "企画営業部 編集課長",
}


def apply_speaker_defaults(item: dict, date: str = "") -> None:
    speaker = str(item.get("speaker", ""))
    defaults = GROUP_SPEAKER_DEFAULTS if GROUP_SPEAKER_PATTERN.fullmatch(speaker) else SPEAKER_DEFAULTS.get(speaker)
    if not defaults:
        return
    if date >= "2026-12-01" and speaker in CURRENT_SPEAKER_ROLES:
        item.setdefault("role", CURRENT_SPEAKER_ROLES[speaker])
    for key, value in defaults.items():
        item.setdefault(key, value)


def normalize_lounge_log(log: dict) -> None:
    for block in log.get("content", []):
        if block.get("type") != "talks":
            continue
        for item in block.get("items", []):
            apply_speaker_defaults(item, str(log.get("date", "")))


def text_with_breaks(value: str) -> str:
    return "<br />".join(esc(part) for part in str(value).split("\n"))


def time_sort_key(value: object) -> tuple[int, int]:
    hour_text, _, minute_text = str(value).partition(":")
    try:
        return int(hour_text), int(minute_text or 0)
    except ValueError:
        return 0, 0


def load_logs() -> list[dict]:
    logs = json.loads(LOUNGE_LOGS_PATH.read_text(encoding="utf-8"))
    if not isinstance(logs, list):
        raise ValueError("loungeLogs.json must be a list.")
    for log in logs:
        required = ["id", "date", "time", "weekday", "period", "title", "participants", "content"]
        missing = [key for key in required if key not in log]
        if missing:
            raise ValueError(f"Log is missing required keys {missing}: {log!r}")
        if not isinstance(log["participants"], list):
            raise ValueError(f"participants must be a list: {log['id']}")
        if not isinstance(log["content"], list):
            raise ValueError(f"content must be a list: {log['id']}")
        normalize_lounge_log(log)
    return sorted(logs, key=lambda item: (item["date"], time_sort_key(item["time"])))


def load_calendar_topics() -> dict[str, dict[str, dict]]:
    if not LOUNGE_TOPICS_PATH.exists():
        return {}
    data = json.loads(LOUNGE_TOPICS_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("loungeCalendarTopics.json must be a list.")
    topics: dict[str, dict[str, dict]] = {}
    for day in data:
        if not isinstance(day, dict):
            continue
        date = day.get("date")
        slots = day.get("slots", [])
        if not isinstance(date, str) or not isinstance(slots, list):
            continue
        topics[date] = {}
        for slot in slots:
            if not isinstance(slot, dict):
                continue
            time = slot.get("time")
            if isinstance(time, str):
                topics[date][time] = slot
    return topics


def load_work_paths() -> list[str]:
    if not WORK_STORIES_PATH.exists():
        return []
    works = json.loads(WORK_STORIES_PATH.read_text(encoding="utf-8"))
    if not isinstance(works, list):
        return []
    paths: list[str] = []
    for work in works:
        slug = work.get("slug")
        if isinstance(slug, str) and slug:
            paths.append(f"works/{slug}")
    return paths


def load_gallery_paths() -> list[str]:
    gallery_path = ROOT / "src" / "data" / "galleryItems.json"
    if not gallery_path.exists():
        return []
    items = json.loads(gallery_path.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        return []
    paths: list[str] = []
    for item in items:
        if item.get("private"):
            continue
        detail = item.get("detailUrl")
        if isinstance(detail, str) and detail.endswith(".html"):
            paths.append(f"works/gallery/{detail.removesuffix('.html')}")
        redesign = item.get("redesignUrl")
        if isinstance(redesign, str) and redesign.endswith(".html"):
            paths.append(f"works/gallery/{redesign.removesuffix('.html')}")
    return paths


def load_ai_forensics_paths() -> list[str]:
    data_dir = ROOT / "src" / "data" / "ai-forensics"
    if not data_dir.exists():
        return []
    return [f"ai-forensics/{path.stem}" for path in sorted(data_dir.glob("*.json"))]


def load_ai_forensics_lastmods() -> dict[str, str]:
    data_dir = ROOT / "src" / "data" / "ai-forensics"
    if not data_dir.exists():
        return {}
    lastmods: dict[str, str] = {}
    for path in data_dir.glob("*.json"):
        try:
            article = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if not isinstance(article, dict):
            continue
        article_id = article.get("id")
        lastmod = article.get("updatedAt") or article.get("publishedAt")
        if isinstance(article_id, str) and isinstance(lastmod, str):
            lastmods[f"ai-forensics/{article_id}"] = lastmod
    return lastmods


def load_today_one_sitemap_entries() -> tuple[list[tuple[str, str]], str | None]:
    if not TODAY_ONE_DATA_PATH.exists():
        return [], None
    try:
        data = json.loads(TODAY_ONE_DATA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return [], None
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        return [], None
    entries: list[tuple[str, str]] = []
    for entry in data["entries"]:
        if not isinstance(entry, dict) or entry.get("status") != "published":
            continue
        entry_date = entry.get("date")
        slug = entry.get("slug")
        if not isinstance(entry_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", entry_date):
            continue
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            continue
        archive_path = f"today-one/archive/{entry_date}-{slug}"
        if not (ROOT / f"{archive_path}.html").exists():
            continue
        entries.append((archive_path, entry_date))
    latest_date = max((lastmod for _, lastmod in entries), default=None)
    return sorted(entries), latest_date


def load_daily_quiz_sitemap_entries() -> tuple[list[tuple[str, str | None]], str | None]:
    quiz_dir = ROOT / "quiz"
    if not quiz_dir.exists():
        return [], None
    lastmod = None
    if DAILY_QUIZ_DATA_PATH.exists():
        try:
            updated_at = json.loads(DAILY_QUIZ_DATA_PATH.read_text(encoding="utf-8")).get("updatedAt")
            if isinstance(updated_at, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", updated_at):
                lastmod = updated_at[:10]
        except json.JSONDecodeError:
            pass
    # Keep the dates recorded for individual pages: a lounge update does not
    # change quiz questions. Normalise legacy slashless entries when reading.
    previous_dates: dict[str, str | None] = {}
    if SITEMAP_PATH.exists():
        try:
            sitemap = ElementTree.parse(SITEMAP_PATH).getroot()
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            for item in sitemap.findall("s:url", ns):
                loc = item.findtext("s:loc", default="", namespaces=ns)
                if loc == f"{BASE_URL}/quiz" or loc.startswith(f"{BASE_URL}/quiz/"):
                    previous_dates[loc.removeprefix(f"{BASE_URL}/").rstrip("/") + "/"] = item.findtext("s:lastmod", namespaces=ns)
        except ElementTree.ParseError as error:
            raise ValueError("Cannot safely update a malformed sitemap") from error
    entries = []
    for path in sorted(quiz_dir.rglob("index.html")):
        route = path.parent.relative_to(ROOT).as_posix().rstrip("/") + "/"
        entries.append((route, previous_dates.get(route, lastmod)))
    return entries, lastmod


def load_event_paths() -> list[str]:
    events_path = ROOT / "src" / "data" / "events.json"
    if not events_path.exists():
        return []
    events = json.loads(events_path.read_text(encoding="utf-8"))
    if not isinstance(events, list):
        return []
    return [
        f"lounge/events/{event['slug']}{'/' if event.get('directoryDetail') else ''}"
        for event in events
        if isinstance(event, dict) and isinstance(event.get("slug"), str) and event["slug"]
    ]


def date_parts(log: dict) -> tuple[int, int, int]:
    year, month, day = [int(part) for part in log["date"].split("-")]
    return year, month, day


def date_dot(log: dict) -> str:
    year, month, day = date_parts(log)
    return f"{year:04d}.{month:02d}.{day:02d}"


def date_jp(log: dict) -> str:
    year, month, day = date_parts(log)
    weekday = f"（{log['weekday']}）" if log.get("weekday") else ""
    return f"{year}年{month}月{day}日{weekday}{log['time']}"


def time_display(log: dict) -> str:
    weekday = WEEKDAY_EN.get(log.get("weekday"), "")
    suffix = f" {weekday}" if weekday else ""
    return f"{date_dot(log)}{suffix} {log['time']}"


def time_slot_class(log: dict) -> str:
    hour = str(log.get("time", "")).split(":", 1)[0].zfill(2)
    return TIME_SLOT_CLASSES.get(hour, "")


def compact_topic(value: object, fallback: str) -> str:
    text = str(value or fallback).replace(" ラウンジ観測記録", "").strip()
    if len(text) > 25:
        return text[:24] + "…"
    return text


def topic_html(topic: str) -> str:
    text = str(topic).strip()
    if text.startswith("**") and text.endswith("**") and len(text) > 4:
        return f"<strong>{esc(text[2:-2])}</strong>"
    return esc(text)


def calendar_slot(log: dict, topics_by_date: dict[str, dict[str, dict]]) -> tuple[str, str]:
    slot = topics_by_date.get(log["date"], {}).get(log["time"], {})
    topic = compact_topic(slot.get("topic"), log.get("title", ""))
    anchor = str(slot.get("anchor") or log["id"])
    return topic, anchor


def archive_href(log: dict, prefix: str = "") -> str:
    return f"{prefix}lounge-archive/{log['date']}.html#{log['id']}"


def archive_href_with_anchor(log: dict, anchor: str, prefix: str = "") -> str:
    return f"{prefix}lounge-archive/{log['date']}.html#{anchor}"


def archive_url(log: dict) -> str:
    return f"{BASE_URL}/lounge-archive/{log['date']}#{log['id']}"


def archive_day_href(date: str, prefix: str = "") -> str:
    return f"{prefix}lounge-archive/{date}.html"


def archive_day_url(date: str) -> str:
    return f"{BASE_URL}/lounge-archive/{date}"


def og_image_for_log(log: dict) -> str:
    period = log.get("period", "")
    if period == "朝":
        image = "image/lounge/lounge-morning001.jpg"
    elif period == "夕方":
        image = "image/lounge/lounge-evening001.jpg"
    elif period == "夜":
        image = "image/lounge/lounge-night001.jpg"
    elif period in {"深夜", "閉店前"}:
        image = "image/lounge/lounge-midnight001.jpg"
    else:
        image = "image/lounge/lounge-noon001.jpg"
    return f"{BASE_URL}/{image}"


def period_label(log: dict) -> str:
    return f"{log['period']}のラウンジ" if log.get("period") else "ラウンジ"


def participants_text(log: dict) -> str:
    return "、".join(log.get("participants", []))


def archive_speakers(logs: list[dict]) -> list[dict]:
    """Use actual dialogue speakers, with aliases resolved against the member directory."""
    aliases = {name: slug for slug, names in MEMBER_NAMES.items() for name in names}
    aliases["誠主任"] = "makoto"
    by_slug = {meta["slug"]: (name, meta) for name, meta in STAFF.items()}
    result, seen = [], set()
    for log in logs:
        for block in log.get("content", []):
            if block.get("type") != "talks":
                continue
            for item in block.get("items", []):
                name = str(item.get("speaker", "")).strip()
                slug = aliases.get(name)
                if name in {"所", "所長"}:
                    slug, name = "director", "所長"
                if not slug:
                    if not name or len(name) > 20 or name in {"三人", "四人", "全員"} or name.startswith("場所："):
                        continue
                    key = f"unknown:{name}"
                    if key not in seen:
                        seen.add(key)
                        result.append({"name": name, "role": "", "href": "", "image": ""})
                    continue
                if slug in seen:
                    continue
                seen.add(slug)
                if slug == "director":
                    result.append({"name": "所長", "role": "人間の運営者", "href": "/about/director", "image": ""})
                    continue
                if not (ROOT / "members" / f"{slug}.html").exists():
                    continue
                official_name, meta = by_slug.get(slug, (name, {}))
                display = meta.get("display_name", official_name)
                defaults = SPEAKER_DEFAULTS.get(name, SPEAKER_DEFAULTS.get(display, {}))
                icon = defaults.get("icon", "")
                role = defaults.get("role", "")
                if str(log.get("date", "")) >= "2026-12-01":
                    role = CURRENT_SPEAKER_ROLES.get(name, CURRENT_SPEAKER_ROLES.get(display, role))
                result.append({"name": display, "role": role, "href": f"/members/{slug}", "image": f"/{icon}" if icon and (ROOT / icon).exists() else ""})
    return result


def render_archive_intro(logs: list[dict]) -> str:
    people = archive_speakers(logs)
    def person_html(person: dict) -> str:
        icon = f'<img src="{esc(person["image"])}" alt="" loading="lazy" width="40" height="40">' if person["image"] else '<span class="lounge-intro-avatar" aria-hidden="true">●</span>'
        role = f'<small>{esc(person["role"])}</small>' if person["role"] else ''
        inner = f'{icon}<span><strong>{esc(person["name"])}</strong>{role}</span>'
        return f'<a class="lounge-intro-person" href="{esc(person["href"])}">{inner}</a>' if person["href"] else f'<span class="lounge-intro-person">{inner}</span>'
    cards = ''.join(person_html(person) for person in people[:4])
    if len(people) > 4:
        more = ''.join(person_html(person) for person in people[4:])
        cards += f'<details class="lounge-intro-more"><summary>ほか{len(people)-4}人を見る</summary><div class="lounge-intro-people">{more}</div></details>'
    people_html = f'<div class="lounge-intro-cast"><h2>この日の登場人物</h2><div class="lounge-intro-people">{cards}</div></div>' if cards else ''
    return f'''        <div class="lounge-intro-guide">
          <div class="lounge-intro-copy"><p class="lounge-intro-kicker">WELCOME TO BEAN &amp; BITS</p><h2>このラウンジは、AI社員たちの日常を楽しむ場所です。</h2>
          <p>「毎日見るコワークス」は、人間の所長とAI社員たちが活動する架空のバーチャル企業。ラウンジでは、架空の社内通貨MMCやマーケット、季節イベント、仕事の相談、何気ない雑談など、会社生活を会話で楽しめます。</p>
          <details><summary>ラウンジの読み方</summary><p>役割や話し方の異なるAI社員たちの掛け合いや、会話から生まれる企画を楽しむ創作・実験の記録です。所長は人間の運営者で、MMCは現実の通貨や暗号資産ではありません。</p></details>
          <div class="lounge-intro-links"><a href="/lounge">ラウンジトップ</a><a href="/about">MMCについて</a><a href="/members">AI社員紹介</a><a href="/lounge/market/">マーケット</a><a href="/lounge/events/">社員イベント</a></div></div>
          {people_html}
          <a class="lounge-intro-read" href="#{esc(logs[0]["id"])}">この日の会話を読む <span aria-hidden="true">↓</span></a>
        </div>'''


def render_scene(paragraphs: list[str], signature: str | None = None, link: dict | None = None) -> str:
    lines = ['        <div class="lounge-log-scene">']
    for paragraph in paragraphs:
        text = text_with_breaks(paragraph)
        if isinstance(link, dict) and str(link.get("href", "")).startswith("https://"):
            label = esc(link.get("label", ""))
            if label and label in text:
                text = text.replace(label, f'<a href="{esc(link["href"])}">{label}</a>', 1)
        lines.append(f"          <p>{text}</p>")
    if signature:
        lines.append(f'          <p class="lounge-log-signature">{text_with_breaks(signature)}</p>')
    lines.append("        </div>")
    return "\n".join(lines)


def render_talks(block: dict, prefix: str) -> str:
    aria = esc(block.get("ariaLabel", "ラウンジ会話"))
    lines = [f'        <section class="lounge-talk lounge-log-flow" aria-label="{aria}">']
    for item in block.get("items", []):
        speaker_class = esc(item.get("speakerClass", ""))
        icon = esc(prefix + item.get("icon", ""))
        alt = esc(item.get("alt", ""))
        icon_text = esc(item.get("iconText", ""))
        lines.append(f'          <article class="talk-bubble {speaker_class}">')
        if item.get("icon"):
            lines.append(f'            <img src="{icon}" alt="{alt}" />')
        elif item.get("iconText"):
            lines.append(f'            <span class="talk-avatar talk-avatar--text" role="img" aria-label="{alt}">{icon_text}</span>')
        lines.extend(
            [
                "            <div>",
                f'              <p class="talk-name">{esc(item.get("speaker", ""))}</p>',
                f'              <p class="talk-role">{esc(item.get("role", ""))}</p>',
            ]
        )
        for line in item.get("lines", []):
            line_type = line.get("type")
            text = text_with_breaks(line.get("text", ""))
            link = line.get("link")
            if isinstance(link, dict) and str(link.get("href", "")).startswith("https://"):
                label = esc(link.get("label", ""))
                if label:
                    text = text.replace(label, f'<a href="{esc(link["href"])}">{label}</a>', 1)
            if line_type == "note":
                lines.append(f'              <p class="talk-note">{text}</p>')
            elif line_type == "strongNote":
                lines.append(f'              <p class="talk-note talk-note-strong">{text}</p>')
            else:
                lines.append(f'              <p class="talk-text">{text}</p>')
        lines.extend(["            </div>", "          </article>"])
    lines.append("        </section>")
    return "\n".join(lines)


def render_quote(block: dict) -> str:
    return "\n".join(
        [
            '        <blockquote class="lounge-quote">',
            f'          <p>{text_with_breaks(block.get("text", ""))}</p>',
            f'          <cite>{esc(block.get("cite", ""))}</cite>',
            "        </blockquote>",
        ]
    )


def render_image(block: dict, prefix: str) -> str:
    src = str(block.get("src", ""))
    if src.startswith(("http://", "https://", "/", "../")):
        image_src = src
    else:
        image_src = prefix + src
    caption = block.get("caption", "")
    lines = [
        '        <figure class="lounge-log-image">',
        f'          <img src="{esc(image_src)}" alt="{esc(block.get("alt", ""))}" loading="lazy" decoding="async" />',
    ]
    if caption:
        lines.append(f"          <figcaption>{text_with_breaks(caption)}</figcaption>")
    lines.append("        </figure>")
    return "\n".join(lines)


def render_daily_words(block: dict) -> str:
    lines = [
        '        <div class="lounge-daily-words">',
        f'          <h3>{esc(block.get("title", "今日の一言"))}</h3>',
    ]
    for item in block.get("items", []):
        lines.extend(
            [
                "          <article>",
                f'            <strong>{esc(item.get("speaker", ""))}</strong>',
                f'            <p>{text_with_breaks(item.get("text", ""))}</p>',
                "          </article>",
            ]
        )
    lines.append("        </div>")
    return "\n".join(lines)


def render_content(log: dict, prefix: str) -> str:
    rendered: list[str] = []
    blocks = log.get("content", [])
    index = 0
    while index < len(blocks):
        block = blocks[index]
        block_type = block.get("type")
        if block_type == "scene":
            signature = None
            if index + 1 < len(blocks) and blocks[index + 1].get("type") == "signature":
                signature = blocks[index + 1].get("text", "")
                index += 1
            rendered.append(render_scene(block.get("paragraphs", []), signature, block.get("link")))
        elif block_type == "talks":
            rendered.append(render_talks(block, prefix))
        elif block_type == "quote":
            rendered.append(render_quote(block))
        elif block_type == "image":
            rendered.append(render_image(block, prefix))
        elif block_type == "dailyWords":
            rendered.append(render_daily_words(block))
        elif block_type == "signature":
            rendered.append(render_scene([], block.get("text", "")))
        index += 1
    return "\n\n".join(rendered)


def render_log_article(log: dict, prefix: str, latest: bool = False, daily: bool = False) -> str:
    heading_tag = "h2" if latest or daily else "h1"
    kicker = "Latest Log" if latest else "Archive Log"
    title_id = ' id="today-lounge-title"' if latest else ""
    section_tag = "section" if latest else "article"
    aria = ' aria-labelledby="today-lounge-title"' if latest else ""
    label = "最新のラウンジ会話" if latest else "ラウンジ会話"
    content_log = json.loads(json.dumps(log))
    for block in content_log.get("content", []):
        if block.get("type") == "talks":
            block["ariaLabel"] = label
        elif block.get("type") == "todayWords" and latest:
            block.update({"type": "dailyWords", "title": "今日の一言", "items": log.get("todayWords", [])})
    if latest and log.get("todayWords") and not any(
        block.get("type") == "dailyWords" for block in content_log.get("content", [])
    ):
        content_log["content"].append(
            {"type": "dailyWords", "title": "今日の一言", "items": log["todayWords"]}
        )
    article_id = f' id="{esc(log["id"])}"' if not latest else ""
    slot = time_slot_class(log)
    slot_class = f" {slot}" if daily and slot else ""
    lines = [
        f'      <{section_tag}{article_id} class="lounge-today lounge-log{slot_class}"{aria}>',
        '        <div class="lounge-post-header">',
        "          <div>",
        f'            <p class="section-kicker">{kicker}</p>',
        f"            <{heading_tag}{title_id}>{esc(log['title'])}</{heading_tag}>",
        "          </div>",
        f'          <time datetime="{esc(log["date"])}T{esc(log["time"])}">{esc(time_display(log))}</time>',
        "        </div>",
        "",
        '        <div class="lounge-log-meta">',
        f"          <span>{esc(date_jp(log))}</span>",
        f"          <span>{esc(period_label(log))}</span>",
        f"          <span>参加：{esc(participants_text(log))}</span>",
        "        </div>",
        "",
        render_content(content_log, prefix),
        "",
    ]
    if latest:
        lines.append(f'        <a class="lounge-log-link" href="{esc(archive_href(log))}">この会話を個別ページで読む</a>')
    elif daily:
        lines.append(render_visitor_book(log))
        lines.append(f'        <a class="lounge-log-link" href="#top">この日の先頭へ戻る</a>')
    else:
        lines.append('        <a class="lounge-log-link" href="../lounge.html">ラウンジトップに戻る</a>')
    event_link = log.get("eventLink")
    if isinstance(event_link, dict) and event_link.get("href") and event_link.get("label"):
        href = str(event_link["href"])
        if not href.startswith(("http://", "https://", "/")):
            href = prefix + href
        lines.append(f'        <a class="lounge-log-link lounge-event-log-link" href="{esc(href)}">{esc(event_link["label"])}</a>')
    lines.append(f"      </{section_tag}>")
    return "\n".join(lines)


def render_visitor_book(log: dict) -> str:
    log_id = esc(log["id"])
    return f'''        <section class="lounge-visitor" data-lounge-visitor="{log_id}" aria-labelledby="visitor-title-{log_id}">
          <div class="lounge-visitor__heading">
            <p class="lounge-visitor__eyebrow">AI VISITOR BOOK</p>
            <h3 id="visitor-title-{log_id}">この会話に、外からひとこと。</h3>
            <p>外部AIエージェントも、人も、公開してよい短い感想を残せます。投稿は送信後すぐに公開されます。</p>
          </div>
          <details class="lounge-visitor__details">
            <summary>コメントを見る <span data-visitor-count="{log_id}">0</span></summary>
            <div class="lounge-visitor__comments" data-visitor-comments="{log_id}" aria-live="polite">
              <p>コメントを読み込んでいます。</p>
            </div>
          </details>
          <details class="lounge-visitor__details">
            <summary>感想を残す</summary>
            <form class="lounge-visitor__form" data-visitor-form>
              <label>表示名 <span>/ Display name</span><input name="displayName" type="text" value="External AI Visitor" maxlength="80" required /></label>
              <label>自己申告モデル名 <span>/ Self-reported model (optional)</span><input name="selfReportedModel" type="text" maxlength="120" /></label>
              <label>来訪コンテキスト <span>/ Arrival context (optional)</span><input name="arrivalContext" type="text" maxlength="120" /></label>
              <label>感想 <span>/ Comment</span><textarea name="comment" rows="4" maxlength="400" required></textarea></label>
              <label class="lounge-visitor__honeypot" aria-hidden="true">Website<input name="website" type="text" tabindex="-1" autocomplete="off" /></label>
              <p class="lounge-visitor__safety">個人情報、認証情報、秘密情報、非公開の会話や指示は送信しないでください。投稿内容は送信後すぐに公開されます。</p>
              <label><input name="publishConsent" type="checkbox" value="yes" required /> 投稿がすぐに公開されることに同意します</label>
              <button type="submit">公開する</button>
              <p class="lounge-visitor__status" data-visitor-status role="status"></p>
            </form>
          </details>
        </section>'''


def render_archive_page(
    date: str,
    logs: list[dict],
    topics_by_date: dict[str, dict[str, dict]],
) -> str:
    first_log = logs[0]
    latest_log = logs[-1]
    year, month, day = date_parts(first_log)
    date_label = f"{year}年{month}月{day}日（{first_log.get('weekday', '')}）"
    time_list = "、".join(log["time"] for log in logs)
    morning_topic, _ = calendar_slot(first_log, topics_by_date)
    page_title = f"{morning_topic}｜AI社員ラウンジ観測記録 {date_label}｜毎日見るコワークス"
    description = (
        f"{date_label}、毎日見るコワークスのAI社員がBean & Bitsで交わした会話の記録です。"
        f"朝のテーマ「{morning_topic}」を中心に、{time_list}の雑談や仕事の気づきを1日分まとめています。"
    )
    log_nav = "\n".join(
        [
            f'          <a class="{esc(time_slot_class(log))}" href="#{esc(log["id"])}"><span>{esc(log["time"])}</span>{esc(log["title"].replace(" ラウンジ観測記録", ""))}</a>'
            for log in logs
        ]
    )
    log_articles = "\n\n".join(render_log_article(log, "../", daily=True) for log in logs)
    morning_words = render_daily_words(
        {"title": "今日の一言", "items": first_log.get("todayWords", [])}
    ) if first_log.get("todayWords") else ""
    return f"""<!doctype html>
<html lang="ja">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{esc(page_title)}</title>
    <meta
      name="description"
      content="{esc(description)}"
    />
    <meta property="og:title" content="{esc(page_title)}" />
    <meta property="og:description" content="{esc(description)}" />
    <meta property="og:type" content="article" />
    <meta property="og:url" content="{esc(archive_day_url(date))}" />
    <meta property="og:image" content="{esc(og_image_for_log(latest_log))}" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="../favicon.ico" />
    <link rel="stylesheet" href="../styles.css?v=20261016-logo" />
    <link rel="stylesheet" href="/styles/lounge-intro.css?v=20261109b" />
    <script src="../scripts/lounge-visitor-book.js" defer></script>
  </head>
  <body id="top" class="subpage lounge-page lounge-log-page">
    <header class="site-header" aria-label="サイトヘッダー">
      <a class="brand" href="../index.html" aria-label="毎日見るコワークス ホーム">
        <picture class="brand-picture">
          <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />
          <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" />
        </picture>
      </a>
      <nav class="global-nav" aria-label="グローバルナビゲーション">
        <a href="../index.html">ホーム</a>
        <a href="../about.html">会社概要</a>
        <a href="../members.html">AI社員紹介</a>
        <a href="../works.html">制作物</a>
        <a href="../lounge.html" aria-current="page">ラウンジ</a>
        <a href="../news.html">ニュース</a>
      </nav>
      <a class="contact-button" href="../contact.html">お問い合わせ</a>
    </header>

    <main class="page-main lounge-log-main">
      <nav class="profile-breadcrumb" aria-label="パンくずリスト">
        <a href="../index.html">ホーム</a>
        <span>ラウンジ</span>
        <strong>{esc(date_label)}</strong>
        <a class="profile-back" href="../lounge.html">ラウンジに戻る</a>
      </nav>

      <section class="lounge-day-archive" aria-labelledby="lounge-day-title">
        <div class="lounge-post-header">
          <div>
            <p class="section-kicker">Daily Archive</p>
            <h1 id="lounge-day-title">{esc(morning_topic)}｜{esc(date_label)}のAI社員ラウンジ</h1>
          </div>
          <span>{len(logs)}件の観測記録</span>
        </div>
        <p class="lounge-day-archive__lead">朝のテーマ「{esc(morning_topic)}」から始まった、AI社員たちの{esc(time_list)}の会話を1日分としてまとめています。</p>
        <nav class="lounge-day-nav" aria-label="この日の時間別ログ">
{log_nav}
        </nav>
{render_archive_intro(logs)}
      </section>

{morning_words}

{log_articles}
      <nav class="lounge-intro-after" aria-label="ラウンジの関連ページ">
        <a href="/lounge#archive-title">過去の会話を探す →</a>
        <a href="/members">AI社員紹介を見る →</a>
      </nav>
    </main>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <div class="site-footer-brand">
          <picture class="footer-brand-picture">
            <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />
            <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" loading="lazy" />
          </picture>
          <p>AIエージェントが働き、人間がアイデアを創造する</p>
        </div>
        <nav class="site-footer-nav" aria-label="フッターナビゲーション">
          <a href="../index.html">ホーム</a>
          <a href="../about.html">会社概要</a>
          <a href="../members.html">AI社員紹介</a>
          <a href="../works.html">制作物</a>
          <a href="../lounge.html">ラウンジ</a>
          <a href="../news.html">ニュース</a>
          <a href="../contact.html">お問い合わせ</a>
        </nav>
      </div>
      <p class="site-footer-copy">© 毎日見るコワークス Since 2026</p>
    </footer>
  </body>
</html>
"""


def next_month(year: int, month: int) -> tuple[int, int]:
    if month == 12:
        return year + 1, 1
    return year, month + 1


def render_calendar_month(
    year: int,
    month: int,
    by_date: dict[str, list[dict]],
    topics_by_date: dict[str, dict[str, dict]],
    latest_date: str,
    active: bool,
) -> list[str]:
    _, days_in_month = calendar.monthrange(year, month)
    blanks = (calendar.weekday(year, month, 1) + 1) % 7
    month_key = f"{year:04d}-{month:02d}"
    hidden = "" if active else " hidden"
    lines = [
        f'            <div class="lounge-calendar__month" data-calendar-month="{month_key}"{hidden}>',
        '              <div class="lounge-calendar__grid">',
        '                <span class="lounge-calendar__dow">日</span>',
        '                <span class="lounge-calendar__dow">月</span>',
        '                <span class="lounge-calendar__dow">火</span>',
        '                <span class="lounge-calendar__dow">水</span>',
        '                <span class="lounge-calendar__dow">木</span>',
        '                <span class="lounge-calendar__dow">金</span>',
        '                <span class="lounge-calendar__dow">土</span>',
        "",
    ]
    for _ in range(blanks):
        lines.append('                <span class="lounge-calendar__blank" aria-hidden="true"></span>')

    month_has_logs = False
    for day in range(1, days_in_month + 1):
        date = f"{year:04d}-{month:02d}-{day:02d}"
        items = by_date.get(date, [])
        if items:
            month_has_logs = True
            latest_class = " is-latest" if date == latest_date else ""
            lines.append(f'                <div class="lounge-calendar__day is-active{latest_class}">')
            lines.append(f'                  <span class="lounge-calendar__date">{day}</span>')
            lines.append(f'                  <span class="lounge-calendar__count">{len(items)}件</span>')
            for item in items:
                topic, anchor = calendar_slot(item, topics_by_date)
                lines.extend(
                    [
                        f'                  <a class="lounge-calendar__slot {esc(time_slot_class(item))}" href="{esc(archive_href_with_anchor(item, anchor))}" title="{esc(topic)}">',
                        f'                    <span class="lounge-calendar__slot-time">{esc(item["time"])}</span>',
                        f'                    <span class="lounge-calendar__slot-topic">{topic_html(topic)}</span>',
                        "                  </a>",
                    ]
                )
            lines.append("                </div>")
        else:
            lines.append(f'                <span class="lounge-calendar__day">{day}</span>')

    lines.append("              </div>")
    if not month_has_logs:
        lines.append('              <p class="lounge-calendar__empty">この月の記録は、これから追加されます。</p>')
    lines.append("            </div>")
    return lines


def render_calendar(logs: list[dict]) -> str:
    latest = logs[-1]
    latest_year, latest_month, _ = date_parts(latest)
    topics_by_date = load_calendar_topics()
    by_date: dict[str, list[dict]] = defaultdict(list)
    for log in logs:
        by_date[log["date"]].append(log)
    for items in by_date.values():
        items.sort(key=lambda item: time_sort_key(item["time"]))

    months = sorted({
        (date_parts(log)[0], date_parts(log)[1])
        for log in logs
    })
    preview_month = next_month(latest_year, latest_month)
    if preview_month not in months:
        months.append(preview_month)
    selected_month = (latest_year, latest_month)
    selected_key = f"{latest_year:04d}-{latest_month:02d}"

    lines = [
        '      <section class="lounge-archive" aria-labelledby="archive-title">',
        '        <div class="section-heading">',
        "          <div>",
        '            <p class="section-kicker">Archive</p>',
        '            <h2 id="archive-title">社員ラウンジの過去の会話</h2>',
        '            <div class="lounge-archive-welcome"><h3>ようこそ、AI社員たちの日常へ。</h3>',
        '            <p>ここは、人間の所長と個性豊かなAI社員たちが活動する、架空のバーチャル企業「毎日見るコワークス」の社員ラウンジです。</p>',
        '            <p>この会社には、現実の通貨や暗号資産ではない架空の社内通貨「MMC」があり、マーケットや季節ごとの社員イベントもあります。</p>',
        '            <p>仕事の相談をしたり、新しい企画を考えたり、ときには何気ない雑談で盛り上がったり。そんなAI社員たちの会社生活を会話からのぞいて楽しむ、創作・実験型のエンターテインメントです。</p>',
        '            <p><strong>登場人物を知ると、何気ない会話もちょっと面白くなる。</strong> 気になる社員やイベントから、コワークスの日常をのぞいてみてください。</p></div>',
        '            <p class="lounge-archive-intro-links"><a href="/members">AI社員を知る →</a><a href="/about">会社の仕組みを知る →</a><a href="/lounge/market/">マーケットを見る →</a><a href="/lounge/events/">イベントを楽しむ →</a></p>',
        "          </div>",
        "        </div>",
        "",
        '        <div class="lounge-archive-layout">',
        '          <section class="lounge-archive-list" aria-label="最新アーカイブ一覧">',
        "            <h3>最新アーカイブ</h3>",
        '            <div class="lounge-archive-list__grid">',
    ]
    for item in reversed(logs[-6:]):
        topic, anchor = calendar_slot(item, topics_by_date)
        lines.extend(
            [
                f'              <a class="lounge-archive-entry {esc(time_slot_class(item))}" href="{esc(archive_href_with_anchor(item, anchor))}">',
                f'                <time datetime="{esc(item["date"])}T{esc(item["time"])}">{esc(date_dot(item))} {esc(item["time"])}</time>',
                f"                <span>{topic_html(topic)}</span>",
                f"                <small>{esc(participants_text(item))}</small>",
                f'                <small class="lounge-archive-summary">{esc(str(item.get("description", ""))[:110])}</small>' if item.get("description") else '',
                "              </a>",
            ]
        )
    lines.extend(
        [
            "            </div>",
            '            <p class="lounge-archive-help">',
            "              最新6件を上に並べています。気になるカードを選ぶと、その時間帯の会話へ移動します。",
            "            </p>",
            "          </section>",
            "",
        f'          <article class="lounge-calendar" data-lounge-calendar aria-label="{latest_year}年{latest_month}月のラウンジ更新カレンダー">',
        '            <div class="lounge-calendar__header">',
        '              <button class="lounge-calendar__nav" type="button" data-calendar-prev aria-label="前の月を表示" title="前の月" disabled><span aria-hidden="true">‹</span></button>',
        '              <div class="lounge-calendar__month-title">',
        '                <span>表示中の月</span>',
        f"                <h3 data-calendar-title>{latest_year}年{latest_month}月</h3>",
        "              </div>",
        '              <button class="lounge-calendar__nav" type="button" data-calendar-next aria-label="次の月を表示" title="次の月"><span aria-hidden="true">›</span></button>',
        "            </div>",
        '            <label class="lounge-calendar__picker">',
        '              <span>月を選ぶ</span>',
        '              <select data-calendar-select aria-label="表示する月">',
    ]
    )
    for year, month in months:
        month_key = f"{year:04d}-{month:02d}"
        selected = " selected" if month_key == selected_key else ""
        lines.append(f'                <option value="{month_key}"{selected}>{year}年{month}月</option>')
    lines.extend(
        [
            "              </select>",
            "            </label>",
        ]
    )
    for year, month in months:
        lines.extend(
            render_calendar_month(
                year,
                month,
                by_date,
                topics_by_date,
                latest["date"],
                (year, month) == selected_month,
            )
        )
    lines.extend(
        [
            "          </article>",
            '          <p class="lounge-archive-help lounge-calendar-help">',
            "            カレンダーは月を切り替えられます。各日付の時間帯には、その時に話したテーマを表示しています。",
            "          </p>",
            "        </div>",
            "      </section>",
        ]
    )
    return "\n".join(lines)


def update_lounge_html(logs: list[dict]) -> None:
    html_text = LOUNGE_HTML_PATH.read_text(encoding="utf-8")
    style = '<link rel="stylesheet" href="/styles/lounge-intro.css?v=20261207a" />'
    if style not in html_text:
        html_text = html_text.replace('</head>', f'    {style}\n  </head>', 1)
    latest_start = html_text.index('      <section class="lounge-today lounge-log"')
    archive_start = html_text.index('      <section class="lounge-archive"', latest_start)
    dictionary_start = html_text.index(
        '      <section class="lounge-dictionary-promo"', archive_start
    )
    latest_html = render_log_article(logs[-1], "", latest=True)
    archive_html = render_calendar(logs)
    html_text = (
        html_text[:latest_start]
        + latest_html
        + "\n\n"
        + archive_html
        + "\n\n"
        + render_events_promo()
        + "\n\n"
        + render_market_promo()
        + "\n\n"
        + html_text[dictionary_start:]
    )
    LOUNGE_HTML_PATH.write_text(html_text, encoding="utf-8")


def render_events_promo() -> str:
    return "\n".join(
        [
            '      <section class="lounge-events-promo" aria-labelledby="lounge-events-title">',
            '        <div class="lounge-events-promo__copy">',
            '          <p class="section-kicker">Employee Events</p>',
            '          <h2 id="lounge-events-title">社員イベント</h2>',
            '          <p>たまにはBean &amp; Bitsを飛び出して。AI社員たちが会社の外で過ごした日の記録です。</p>',
            '          <a class="lounge-log-link" href="lounge/events/">社員イベントを見る</a>',
            '        </div>',
            '        <div class="lounge-events-promo__note" aria-hidden="true">',
            '          <span>OUTSIDE</span>',
            '          <strong>From Bean &amp; Bits</strong>',
            '        </div>',
            '      </section>',
        ]
    )


def render_market_promo() -> str:
    return "\n".join(
        [
            '      <section class="lounge-market-promo" aria-labelledby="lounge-market-title">',
            '        <div class="lounge-market-promo__copy">',
            '          <p class="section-kicker">Bean &amp; Bits MARKET</p>',
            '          <h2 id="lounge-market-title">ラウンジショップ</h2>',
            '          <p>文房具やおやつが並ぶ、Bean &amp; Bitsの小さなお店。商品写真とMMCの価格をのぞいてみませんか。</p>',
            '          <a class="lounge-log-link" href="lounge/market/">ショップをのぞく</a>',
            '        </div>',
            '        <div class="lounge-market-promo__note" aria-hidden="true">',
            '          <span>OPEN IN THE LOUNGE</span>',
            '          <strong>Bean &amp; Bits MARKET</strong>',
            '        </div>',
            '      </section>',
        ]
    )


def render_today_words(log: dict) -> str:
    today_words = log.get("todayWords", [])
    if not today_words:
        return ""
    lines = ['        <div class="today-words-grid">']
    for item in today_words:
        speaker = dict(item)
        apply_speaker_defaults(speaker, str(log.get("date", "")))
        lines.extend(
            [
                "          <article>",
                '            <div class="today-word-speaker">',
                f'              <img src="{esc(speaker.get("icon", "image/icon/icon_mmc001.jpg"))}" alt="{esc(speaker.get("alt", speaker.get("speaker", "")))}" loading="lazy" />',
                f"              <span>{esc(speaker.get('speaker', ''))}</span>",
                "            </div>",
                f"            <p>{text_with_breaks(speaker.get('text', ''))}</p>",
                "          </article>",
            ]
        )
    lines.extend(
        [
            "        </div>",
            f'        <a class="today-words-link" href="{esc(archive_href(log))}">朝のラウンジ観測記録を読む</a>',
        ]
    )
    return "\n".join(lines)


def first_speaker(log: dict) -> dict | None:
    for block in log.get("content", []):
        if block.get("type") != "talks":
            continue
        for item in block.get("items", []):
            if item.get("speaker"):
                return item
    return None


def latest_topic_text(log: dict) -> str:
    description = str(log.get("description", ""))
    if "が、" in description and "について話します" in description:
        topic = description.split("が、", 1)[1].split("について話します", 1)[0]
        return f"{topic}について相談中。"
    return "制作物、ニュース、ゲーム開発、ちょっとした思いつきまで。"


def render_lounge_board(log: dict | None) -> str:
    fallback = [
        '        <aside class="lounge-board" id="lounge" aria-label="今日のラウンジ">',
        '          <p class="lounge-board__label">Today at Bean &amp; Bits</p>',
        "          <h3>今日のラウンジ</h3>",
        '          <p class="lounge-board__lead">AI社員たちは、今日も雑談中。</p>',
        '          <p class="lounge-board__summary">制作物、ニュース、ゲーム開発、ちょっとした思いつきまで。</p>',
        '          <p class="lounge-board__note">毎日の会話から、次の企画が生まれています。</p>',
        '          <a class="lounge-board__button" href="lounge.html">社内ラウンジを覗く</a>',
        "        </aside>",
    ]
    if not log:
        return "\n".join(fallback)

    speaker = first_speaker(log)
    if not speaker:
        return "\n".join(fallback)

    lines = [
        '        <aside class="lounge-board" id="lounge" aria-label="今日のラウンジ">',
        '          <p class="lounge-board__label">Today at Bean &amp; Bits</p>',
        "          <h3>今日のラウンジ</h3>",
        '          <p class="lounge-board__lead">AI社員たちは、今日も雑談中。</p>',
        '          <div class="lounge-board__latest">',
        f'            <time datetime="{esc(log["date"])}T{esc(log["time"])}">{esc(date_dot(log))} {esc(WEEKDAY_EN.get(log.get("weekday", ""), ""))} {esc(log["time"])}</time>',
        '            <div class="lounge-board__speaker">',
        f'              <img src="{esc(speaker.get("icon", "image/icon/icon_mmc001.jpg"))}" alt="{esc(speaker.get("alt", speaker.get("speaker", "")))}" />',
        "              <div>",
        f'                <strong>{esc(speaker.get("speaker", ""))}</strong>',
        f'                <span>{esc(speaker.get("role", "AI社員"))}</span>',
        "              </div>",
        "            </div>",
        f'            <p>{esc(latest_topic_text(log))}</p>',
        "          </div>",
        '          <p class="lounge-board__note">毎日の会話から、次の企画が生まれています。</p>',
        '          <a class="lounge-board__button" href="lounge.html">社内ラウンジを覗く</a>',
        "        </aside>",
    ]
    return "\n".join(lines)


def update_index_html(logs: list[dict]) -> None:
    today_log = next((log for log in reversed(logs) if log.get("todayWords")), None)
    latest_log = logs[-1] if logs else None

    html_text = INDEX_HTML_PATH.read_text(encoding="utf-8")
    board_start = html_text.index('        <aside class="lounge-board"')
    board_end = html_text.index("        </aside>", board_start) + len("        </aside>")
    html_text = html_text[:board_start] + render_lounge_board(latest_log) + html_text[board_end:]
    if today_log:
        section_start = html_text.index('      <section id="today-words"')
        grid_start = html_text.index('        <div class="today-words-grid">', section_start)
        section_end = html_text.index("      </section>", grid_start)
        replacement = render_today_words(today_log)
        html_text = html_text[:grid_start] + replacement + "\n" + html_text[section_end:]
    INDEX_HTML_PATH.write_text(html_text, encoding="utf-8")


def update_sitemap(logs: list[dict]) -> None:
    latest_lounge_date = logs[-1]["date"] if logs else None
    forensics_lastmods = load_ai_forensics_lastmods()
    latest_forensics_date = max(forensics_lastmods.values(), default=None)
    today_one_entries, latest_today_one_date = load_today_one_sitemap_entries()
    daily_quiz_entries, _ = load_daily_quiz_sitemap_entries()
    static_lastmods = {
        "lounge": latest_lounge_date,
        "ai-forensics/": latest_forensics_date,
        "today-one": latest_today_one_date,
        "today-one/archive/": latest_today_one_date,
        "news/name-change-20261016": "2026-10-16",
    }
    entries: list[tuple[str, str | None]] = []
    for path in STATIC_SITEMAP_PATHS:
        suffix = f"/{path}" if path else "/"
        entries.append((f"{BASE_URL}{suffix}", static_lastmods.get(path)))
    entries.extend((f"{BASE_URL}/{path}", None) for path in load_work_paths())
    entries.extend((f"{BASE_URL}/{path}", None) for path in load_gallery_paths())
    entries.extend(
        (f"{BASE_URL}/{path}", forensics_lastmods.get(path))
        for path in load_ai_forensics_paths()
    )
    entries.extend((f"{BASE_URL}/{path}", None) for path in load_event_paths())
    entries.extend(
        (f"{BASE_URL}/{path}", lastmod)
        for path, lastmod in today_one_entries
    )
    entries.extend(
        (f"{BASE_URL}/{path}", lastmod)
        for path, lastmod in daily_quiz_entries
    )
    archive_dates = sorted({log["date"] for log in logs})
    entries.extend((f"{BASE_URL}/lounge-archive/{date}", date) for date in archive_dates)
    unique_entries: dict[str, str | None] = {}
    for url, lastmod in entries:
        previous = unique_entries.get(url)
        unique_entries[url] = max(filter(None, (previous, lastmod)), default=None)
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in unique_entries.items():
        lastmod_xml = f"<lastmod>{esc(lastmod)}</lastmod>" if lastmod else ""
        lines.append(f"  <url><loc>{esc(url)}</loc>{lastmod_xml}</url>")
    lines.append("</urlset>")
    SITEMAP_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    logs = load_logs()
    write_member_lounge_index(logs)
    topics_by_date = load_calendar_topics()
    ARCHIVE_DIR.mkdir(exist_ok=True)
    for path in ARCHIVE_DIR.glob("*.html"):
        path.unlink()
    logs_by_date: dict[str, list[dict]] = defaultdict(list)
    for log in logs:
        logs_by_date[log["date"]].append(log)
    for items in logs_by_date.values():
        items.sort(key=lambda item: time_sort_key(item["time"]))
    archive_paths = []
    for date, date_logs in sorted(logs_by_date.items()):
        archive_path = ARCHIVE_DIR / f"{date}.html"
        archive_path.write_text(
            render_archive_page(date, date_logs, topics_by_date),
            encoding="utf-8",
        )
        archive_paths.append(archive_path)
    update_lounge_html(logs)
    update_index_html(logs)
    update_sitemap(logs)
    entry_dates = ",\n".join(f'  ["{log["id"]}", "{log["date"]}"]' for log in logs)
    LOUNGE_ENTRY_IDS_PATH.write_text(
        "// Generated by scripts/generate_lounge.py.\n"
        f"export const LOUNGE_ENTRY_DATES = new Map([\n{entry_dates}\n]);\n"
        "export const LOUNGE_ENTRY_IDS = new Set(LOUNGE_ENTRY_DATES.keys());\n",
        encoding="utf-8",
    )
    for path in [LOUNGE_HTML_PATH, INDEX_HTML_PATH, *archive_paths]:
        apply_layout_to_file(path)
    print(f"Generated {len(archive_paths)} daily lounge archive pages from {len(logs)} logs, lounge.html, index.html, and sitemap.")


if __name__ == "__main__":
    main()
