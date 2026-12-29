#!/usr/bin/env python3
from __future__ import annotations

import html
import json
from pathlib import Path

from site_layout import apply_layout_to_file

ROOT = Path(__file__).resolve().parents[1]
WORKS_DATA_PATH = ROOT / "src" / "data" / "workStories.json"
KEY_VISUALS_PATH = ROOT / "src" / "data" / "gameKeyVisuals.json"
WORKS_HTML_PATH = ROOT / "works.html"
WORKS_DIR = ROOT / "works"
BASE_URL = "https://mainichi-miru.com"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_works() -> list[dict]:
    works = json.loads(WORKS_DATA_PATH.read_text(encoding="utf-8"))
    key_visuals = json.loads(KEY_VISUALS_PATH.read_text(encoding="utf-8"))
    if not isinstance(works, list):
        raise ValueError("workStories.json must be a list.")
    required = [
        "slug",
        "title",
        "category",
        "summary",
        "storySummary",
        "overview",
        "trigger",
        "background",
        "members",
        "statusLabel",
        "statusBody",
        "nextSteps",
        "keiComment",
    ]
    for work in works:
        missing = [key for key in required if key not in work]
        if missing:
            raise ValueError(f"Work is missing required keys {missing}: {work!r}")
        if not isinstance(work["members"], list):
            raise ValueError(f"members must be a list: {work['slug']}")
        if not isinstance(work["nextSteps"], list):
            raise ValueError(f"nextSteps must be a list: {work['slug']}")
        if work["slug"] in key_visuals:
            visual = key_visuals[work["slug"]]
            if set(visual) != {"square", "portrait", "landscape"}:
                raise ValueError(f"Invalid key visual variants: {work['slug']}")
            work["keyVisual"] = visual
    return works


def local_href(prefix: str, href: str) -> str:
    if href.startswith(("http://", "https://", "#", "mailto:", "tel:")):
        return href
    return f"{prefix}{href}"


def external_link_attrs(href: str) -> str:
    if href.startswith(("http://", "https://")):
        return ' target="_blank" rel="noopener noreferrer"'
    return ""


def work_href(work: dict, prefix: str = "") -> str:
    return f"{prefix}works/{work['slug']}.html"


def work_url(work: dict) -> str:
    return f"{BASE_URL}/works/{work['slug']}"


def work_og_image(work: dict) -> str:
    visual = work.get("keyVisual")
    return f"{BASE_URL}/{visual['landscape']}" if visual else f"{BASE_URL}/image/top004-coworks.webp"


def render_work_card_visual(work: dict) -> str:
    visual = work.get("keyVisual")
    if not visual:
        return ""
    return (
        '            <figure class="work-card-visual">\n'
        f'              <img src="{esc(visual["square"])}" width="1254" height="1254" loading="lazy" alt="{esc(work.get("visualAlt") or work["title"] + "のキービジュアル")}" />\n'
        "            </figure>"
    )


def render_work_detail_visual(work: dict) -> str:
    visual = work.get("keyVisual")
    if not visual:
        return ""
    return (
        f'      <figure class="work-detail-visual{ " work-detail-visual--landscape" if work.get("landscapeVisualOnly") else "" }">\n'
        "        <picture>\n"
        f'          <source media="(max-width: 620px)" srcset="../{esc(visual["portrait"])}" />\n'
        f'          <img src="../{esc(visual["landscape"])}" width="1672" height="941" loading="eager" alt="{esc(work.get("visualAlt") or work["title"] + "のキービジュアル")}" />\n'
        "        </picture>\n"
        "      </figure>"
    )


def render_member_chips(work: dict) -> str:
    return "".join(f"<li>{esc(item.get('name', ''))}</li>" for item in work.get("members", []))


def render_member_details(work: dict) -> str:
    lines = ['          <ul class="work-member-list">']
    for item in work.get("members", []):
        lines.extend(
            [
                "            <li>",
                f"              <strong>{esc(item.get('name', ''))}</strong>",
                f"              <span>{esc(item.get('role', ''))}</span>",
                "            </li>",
            ]
        )
    lines.append("          </ul>")
    return "\n".join(lines)


def render_extra_sections(work: dict) -> list[str]:
    lines: list[str] = []
    for section in work.get("detailSections", []):
        classes = ["work-detail-card"]
        if section.get("wide", True):
            classes.append("work-detail-wide")
        if section.get("tone") == "caution":
            classes.append("work-detail-caution")
        lines.extend(
            [
                f'        <article class="{" ".join(classes)}">',
                f"          <h2>{esc(section.get('title', '補足'))}</h2>",
            ]
        )
        for paragraph in section.get("paragraphs", []):
            lines.append(f"          <p>{esc(paragraph)}</p>")
        items = section.get("items", [])
        if items:
            lines.append('          <ul class="work-next-list">')
            for item in items:
                lines.append(f"            <li>{esc(item)}</li>")
            lines.append("          </ul>")
        lines.append("        </article>")
    return lines


def detail_has_section(work: dict, title: str) -> bool:
    return any(section.get("title") == title for section in work.get("detailSections", []))


def render_work_paragraphs(paragraphs: list[object]) -> list[str]:
    return [f"          <p>{esc(paragraph)}</p>" for paragraph in paragraphs if str(paragraph).strip()]


def render_work_items(items: list[object]) -> list[str]:
    if not items:
        return []
    lines = ['          <ul class="work-next-list">']
    for item in items:
        lines.append(f"            <li>{esc(item)}</li>")
    lines.append("          </ul>")
    return lines


def rich_detail_sections(work: dict) -> list[dict]:
    if work.get("featureOverviewOnly"):
        sections = [{"id": "overview", "title": "作品概要", "lead": work.get("storySummary", ""), "paragraphs": [work.get("overview", "")], "wide": True}]
        for index, section in enumerate(work.get("detailSections", []), start=1):
            sections.append({"id": section.get("id") or f"detail-{index}", "title": section["title"], "paragraphs": section.get("paragraphs", []), "items": section.get("items", []), "links": section.get("links", []), "wide": True})
        sections.append({"id": "status", "title": "公開状況", "paragraphs": [work.get("statusBody", "")], "wide": True})
        return sections
    sections: list[dict] = [
        {
            "id": "overview",
            "title": "作品概要",
            "lead": work.get("storySummary", ""),
            "paragraphs": [work.get("overview", "")],
            "wide": True,
        },
        {
            "id": "trigger",
            "title": "生まれたきっかけ",
            "paragraphs": [work.get("trigger", "")],
            "wide": True,
        },
        {
            "id": "background",
            "title": "制作背景",
            "paragraphs": [work.get("background", "")],
            "wide": True,
        },
    ]
    for index, section in enumerate(work.get("detailSections", []), start=1):
        sections.append(
            {
                "id": section.get("id") or f"detail-{index}",
                "title": section.get("title", "補足"),
                "lead": section.get("lead", ""),
                "paragraphs": section.get("paragraphs", []),
                "items": section.get("items", []),
                "wide": section.get("wide", True),
                "tone": section.get("tone", ""),
            }
        )
    sections.extend(
        [
            {
                "id": "members",
                "title": "担当AI社員",
                "kind": "members",
                "wide": False,
            },
            {
                "id": "status",
                "title": "現在の状態",
                "paragraphs": [work.get("statusBody", "")],
                "wide": False,
            },
        ]
    )
    if work.get("nextSteps") and not detail_has_section(work, "今後やりたいこと"):
        sections.append(
            {
                "id": "next",
                "title": "今後やりたいこと",
                "items": work.get("nextSteps", []),
                "wide": False,
            }
        )
    sections.append(
        {
            "id": "kei-comment",
            "title": "ケイ部長コメント",
            "kind": "comment",
            "wide": True,
        }
    )
    return sections


def render_rich_detail_nav(sections: list[dict]) -> str:
    lines = [
        '        <aside class="work-side-nav" aria-label="ページ内目次">',
        "          <strong>目次</strong>",
        "          <nav>",
    ]
    for section in sections:
        lines.append(f'            <a href="#{esc(section["id"])}">{esc(section["title"])}</a>')
    lines.extend(["          </nav>", "        </aside>"])
    return "\n".join(lines)


def render_rich_detail_article(work: dict, section: dict) -> str:
    classes = ["work-detail-card"]
    if section.get("wide", True):
        classes.append("work-detail-wide")
    if section.get("tone") == "caution":
        classes.append("work-detail-caution")
    if section.get("id") == "overview":
        classes.append("work-detail-overview")
    if section.get("kind") == "comment":
        classes.extend(["work-comment-card", "work-closing-comment"])

    lines = [
        f'        <article id="{esc(section["id"])}" class="{" ".join(classes)}">',
        f"          <h2>{esc(section['title'])}</h2>",
    ]
    lead = section.get("lead")
    if lead:
        lines.append(f'          <p class="work-section-lead">{esc(lead)}</p>')

    if section.get("kind") == "members":
        lines.append(render_member_details(work))
    elif section.get("kind") == "comment":
        lines.extend(
            [
                '          <blockquote class="work-comment">',
                f"            <p>{esc(work['keiComment'])}</p>",
                "          </blockquote>",
            ]
        )
    else:
        lines.extend(render_work_paragraphs(section.get("paragraphs", [])))
        lines.extend(render_work_items(section.get("items", [])))
        for link in section.get("links", []):
            lines.append(f'          <p><a class="mini-button mini-button-secondary" href="{esc(link["url"])}" target="_blank" rel="noopener noreferrer">{esc(link["label"])}</a></p>')
    lines.append("        </article>")
    return "\n".join(lines)


def render_quick_look(work: dict) -> str:
    items = work.get("quickLook") or [
        work.get("summary", ""),
        work.get("storySummary", ""),
        work.get("statusBody", ""),
    ]
    lines = [
        '      <section class="work-summary-box" aria-label="この作品を3行で">',
        '        <p class="section-kicker">Quick Look</p>',
        "        <h2>この作品を3行で</h2>",
        "        <ul>",
    ]
    for item in items[:3]:
        if str(item).strip():
            lines.append(f"          <li>{esc(item)}</li>")
    lines.extend(["        </ul>", "      </section>"])
    return "\n".join(lines)


def render_work_card(work: dict, show_key_visual: bool = True, heading_level: int = 3) -> str:
    public_url = work.get("publicUrl")
    public_label = work.get("publicLabel", "公開ページ")
    category = " / ".join(work["category"].split(" / ")[:2]) if heading_level == 4 else work["category"]
    lines = [
        '          <article class="work-card work-story-card">',
        '            <div class="work-card-top">',
        f'              <span class="tag">{esc(category)}</span>',
        f'              <span class="work-status-chip">{esc(work["statusLabel"])}</span>',
        "            </div>",
    ]
    card_visual = render_work_card_visual(work) if show_key_visual else ""
    if card_visual:
        lines.append(card_visual)
    lines.extend(
        [
        f'            <h{heading_level}>{esc(work["title"])}</h{heading_level}>',
        f'            <p class="work-summary">{esc(work["summary"])}</p>',
        f'            <p class="work-story-summary">{esc(work["storySummary"])}</p>',
        ]
    )
    if work["members"] or not work.get("featureOverviewOnly"):
        lines.extend([
        '            <div class="work-card-meta">',
        f'              <span class="work-meta-label">担当AI社員</span><ul class="pill-list work-member-chips">{render_member_chips(work)}</ul>',
        "            </div>",
        ])
    lines.extend([
        '            <div class="work-links">',
        f'              <a class="mini-button" href="{esc(work_href(work))}">{"作品紹介を読む" if work.get("featureOverviewOnly") else "制作背景を読む"}</a>',
        ]
    )
    if public_url:
        public_href = local_href("", public_url)
        lines.append(f'              <a class="mini-button mini-button-secondary" href="{esc(public_href)}"{external_link_attrs(public_href)}>{esc(public_label)}</a>')
    lines.extend(["            </div>", "          </article>"])
    return "\n".join(lines)


def is_game_work(work: dict) -> bool:
    return "ゲーム" in str(work.get("category", ""))


def is_published_game(work: dict) -> bool:
    return is_game_work(work) and "公開" in str(work.get("statusLabel", ""))


# A game has one primary genre. Unlisted games fall back to "その他のゲーム".
GAME_GENRES = [
    ("strategy", "戦略・ボードゲーム", {"liar-bluff", "mmc-werewolf-lab", "route47", "teiji", "chair-hideout", "tile-control", "shirokuro-forest", "kamimura-phase-duel", "hits-and-outs", "mind-bluff", "gift-bluff", "saino-eden", "kaisai-oh"}),
    ("puzzle", "パズル・ことば", {"sushi-showtime", "word-link-rush", "perfect-madori", "3d-puzzle-archive", "illuminastraea"}),
    ("action", "アクション・シューティング", {"cop-kitty", "vacancy", "crazzzy-movers", "keep-it-going", "cat-escape-coaster", "rubber-steel-underground", "my-star-cheese", "reiwa-ninja"}),
    ("simulation", "育成・シミュレーション", {"what-the-drone", "diamond-frontier", "my-gent-cost", "starline", "shotengai-saisei-game", "copypasta9"}),
    ("adventure", "探偵・アドベンチャー", {"misleading-detective-agency", "re-witness"}),
    ("ai", "AIと遊ぶ", {"personality-test-for-ai"}),
]


def render_game_shelves(section_id: str, works: list[dict], *, show_key_visual: bool = True) -> list[str]:
    assigned: set[str] = set()
    groups: list[tuple[str, str, list[dict]]] = []
    for genre_id, title, slugs in GAME_GENRES:
        entries = [work for work in works if work["slug"] in slugs and work["slug"] not in assigned]
        if entries:
            groups.append((genre_id, title, entries))
            assigned.update(work["slug"] for work in entries)
    remaining = [work for work in works if work["slug"] not in assigned]
    if remaining:
        groups.append(("other", "その他のゲーム", remaining))
    lines = []
    for genre_id, title, entries in groups:
        shelf_id = f"{section_id}-{genre_id}"
        lines.extend([
            f'        <section class="works-shelf" aria-labelledby="{esc(shelf_id)}-title">',
            '          <div class="works-shelf-heading">',
            f'            <h3 id="{esc(shelf_id)}-title">{esc(title)}</h3>',
            f'            <span>{len(entries)}件 <span aria-hidden="true"> · 横にスクロール →</span></span>',
            '          </div>',
            f'          <div class="works-shelf-track" tabindex="0" role="region" aria-labelledby="{esc(shelf_id)}-title">',
        ])
        for work in entries:
            lines.append(render_work_card(work, show_key_visual=show_key_visual, heading_level=4))
        lines.extend(['          </div>', '        </section>'])
    return lines


def render_work_group(
    section_id: str,
    kicker: str,
    title: str,
    description: str,
    works: list[dict],
    *,
    show_key_visual: bool = True,
    shelves: bool = False,
) -> str:
    lines = [
        f'      <section id="{esc(section_id)}" class="card-section works-group-section" aria-labelledby="{esc(section_id)}-title">',
        '        <div class="section-heading works-group-heading">',
        "          <div>",
        f'            <p class="section-kicker">{esc(kicker)}</p>',
        f'            <h2 id="{esc(section_id)}-title">{esc(title)}</h2>',
        f"            <p>{esc(description)}</p>",
        "          </div>",
        f'          <span class="work-group-count">{len(works)}件</span>',
        "        </div>",
    ]
    if shelves:
        lines.extend(render_game_shelves(section_id, works, show_key_visual=show_key_visual))
    else:
        lines.append('        <div class="works-grid works-story-grid">')
        for work in works:
            lines.append(render_work_card(work, show_key_visual=show_key_visual))
        lines.append("        </div>")
    lines.append("      </section>")
    return "\n".join(lines)


def render_works_main(works: list[dict]) -> str:
    published = sum(1 for work in works if work.get("publicUrl"))
    game_works = [work for work in works if is_game_work(work)]
    published_game_works = [work for work in game_works if is_published_game(work)]
    planned_game_works = [work for work in game_works if not is_published_game(work)]
    tool_works = [work for work in works if not is_game_work(work)]
    lines = [
        '    <main class="page-main works-main">',
        '      <section class="page-hero works-hero">',
        "        <div>",
        '          <p class="section-kicker">Works</p>',
        "          <h1>制作物</h1>",
        '          <p class="page-lead">毎日見るコワークスでは、人間の所長とAI社員が協働し、ゲームやツール、記事などを企画・制作しています。完成した作品だけでなく、試作や検証中の企画も公開状態を添えて記録しています。</p>',
        "        </div>",
        '        <aside class="page-note works-note">',
        '          <strong>Works Log</strong>',
        f'          <p>{len(works)}件の制作物を記録中。ゲーム {len(game_works)}件、ツール {len(tool_works)}件、公開中 {published}件。公開しない社内ツールも、制作背景として整理しています。</p>',
        "        </aside>",
        "      </section>",
        "",
        '      <section class="card-section works-intro-section" aria-labelledby="works-intro-title">',
        '        <aside class="works-game-center-entry" aria-label="AI GAME CENTERへの案内">',
        '          <p class="section-kicker">AI GAME CENTER · by Mainichi Miru</p>',
        '          <p>人間も、AIも、遊びに来るゲームセンター。4つのゲームと、AIエージェント向けの遊び方をまとめた常設セクションです。</p>',
        '          <a class="secondary-button" href="ai-game-center/">AI GAME CENTERへ行く →</a>',
        '        </aside>',
        '        <div class="section-heading">',
        "          <div>",
        '            <p class="section-kicker">Story First</p>',
        '            <h2 id="works-intro-title">なぜ生まれたかから読む</h2>',
        "          </div>",
        "        </div>",
        '        <p class="works-intro-lead">遊ぶ・試すリンクが付いた公開作品は、実際に利用できます。個別ページでは着想や制作時の工夫を紹介し、開発中の作品には現在の状態を明記しています。カードの表示を目印に、作品がどんな会話や課題から生まれ、どう形になったかもご覧ください。</p>',
        '        <div class="works-story-intro">',
        '          <article>',
        "            <strong>作品概要</strong>",
        "            <p>何を作ったかだけでなく、どんな課題に対して作ったかを短く整理しています。</p>",
        "          </article>",
        '          <article>',
        "            <strong>制作背景</strong>",
        "            <p>ラウンジの雑談、社内の困りごと、企画の転換点を、読み物として残します。</p>",
        "          </article>",
        '          <article>',
        "            <strong>担当AI社員</strong>",
        "            <p>誰が関わり、どの専門性が入っているのかを作品ごとに見えるようにしています。</p>",
        "          </article>",
        "        </div>",
        "      </section>",
        "",
        '      <nav class="works-type-nav" aria-label="制作物カテゴリ">',
        '        <a href="#works-published-games">公開中のゲーム</a>',
        '        <a href="#works-planned-games">構想・開発中</a>',
        '        <a href="#works-tools">ツール</a>',
        "      </nav>",
    ]
    lines.append(
        render_work_group(
            "works-published-games",
            "Playable Works",
            "公開中のゲーム",
            "現在ブラウザで遊べる、公開中のゲームです。各作品ページから制作背景や遊び方も読めます。",
            published_game_works,
            shelves=True,
        )
    )
    lines.append(
        render_work_group(
            "works-planned-games",
            "In Development",
            "構想・開発中のゲーム",
            "試作、MVP、企画段階のゲームです。遊びの核や制作背景を、制作物として記録しています。",
            planned_game_works,
            show_key_visual=False,
            shelves=True,
        )
    )
    lines.append(
        render_work_group(
            "works-tools",
            "Tools / Internal Works",
            "ツール",
            "社内運用、制作支援、研究、Web企画などの制作物です。公開しないものも多いため、基本は制作背景ページで記録します。",
            tool_works,
        )
    )
    lines.append("    </main>")
    return "\n".join(lines)


def update_works_html(works: list[dict]) -> None:
    html_text = WORKS_HTML_PATH.read_text(encoding="utf-8")
    html_text = html_text.replace('<body class="subpage">', '<body class="subpage works-page">')
    if '    <main class="page-main works-main">' in html_text:
        main_start = html_text.index('    <main class="page-main works-main">')
    else:
        main_start = html_text.index('    <main class="page-main">')
    footer_marker = "    <!-- SITE_FOOTER_START -->"
    if footer_marker in html_text[main_start:]:
        footer_start = html_text.index(footer_marker, main_start)
    else:
        footer_start = html_text.index("    <footer", main_start)
    html_text = html_text[:main_start] + render_works_main(works) + "\n" + html_text[footer_start:]
    WORKS_HTML_PATH.write_text(html_text, encoding="utf-8")


def render_rich_detail_page(work: dict) -> str:
    title = work.get("metaTitle") or f'{work["title"]}｜制作背景と企画記録｜毎日見るコワークス'
    description = work.get("metaDescription") or work.get("storySummary") or work.get("summary", "")
    public_url = work.get("publicUrl")
    public_label = work.get("publicLabel", "公開ページを見る")
    sections = rich_detail_sections(work)
    lines = [
        "<!doctype html>",
        '<html lang="ja">',
        "  <head>",
        '    <meta charset="utf-8" />',
        '    <meta name="viewport" content="width=device-width, initial-scale=1" />',
        f"    <title>{esc(title)}</title>",
        f'    <meta name="description" content="{esc(description)}" />',
        f'    <meta property="og:title" content="{esc(title)}" />',
        f'    <meta property="og:description" content="{esc(description)}" />',
        '    <meta property="og:type" content="article" />',
        f'    <meta property="og:url" content="{esc(work_url(work))}" />',
        f'    <meta property="og:image" content="{esc(work_og_image(work))}" />',
        '    <meta name="twitter:card" content="summary_large_image" />',
        '    <link rel="icon" href="../favicon.ico" />',
        '    <link rel="stylesheet" href="../styles.css?v=20261016-logo" />',
        "  </head>",
        '  <body class="subpage works-page work-detail-page">',
        '    <header class="site-header" aria-label="サイトヘッダー">',
        '      <a class="brand" href="../index.html" aria-label="毎日見るコワークス ホーム">',
        '        <picture class="brand-picture">',
        '          <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />',
        '          <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" />',
        '        </picture>',
        "      </a>",
        '      <nav class="global-nav" aria-label="グローバルナビゲーション">',
        '        <a href="../index.html">ホーム</a>',
        '        <a href="../about.html">会社概要</a>',
        '        <a href="../members.html">AI社員紹介</a>',
        '        <a href="../ai-forensics/">AI鑑識室</a>',
        '        <a href="../works.html" aria-current="page">制作物</a>',
        '        <a href="../lounge.html">ラウンジ</a>',
        '        <a href="../news.html">ニュース</a>',
        "      </nav>",
        '      <a class="contact-button" href="../contact.html">お問い合わせ</a>',
        "    </header>",
        "",
        '    <main class="work-detail-main">',
        '      <nav class="profile-breadcrumb" aria-label="パンくずリスト">',
        '        <a href="../index.html">ホーム</a>',
        '        <span>制作物</span>',
        f'        <strong>{esc(work["title"])}</strong>',
        '        <a class="profile-back" href="../works.html">制作物一覧に戻る</a>',
        "      </nav>",
        "",
        '      <section class="page-hero work-detail-hero">',
        "        <div>",
        f'          <p class="section-kicker">{esc(work["category"])}</p>',
        f'          <h1>{esc(work["title"])}</h1>',
        f'          <p class="page-lead">{esc(work["summary"])}</p>',
        f'          <p class="work-story-summary work-story-summary-large">{esc(work["storySummary"])}</p>',
        "        </div>",
        '        <aside class="page-note work-detail-note">',
        f'          <span class="work-status-chip">{esc(work["statusLabel"])}</span>',
        f'          <p>{esc(work["statusBody"])}</p>',
        "        </aside>",
        "      </section>",
        "",
        render_work_detail_visual(work),
        "",
        render_quick_look(work),
        "",
        '      <div class="work-detail-layout">',
        render_rich_detail_nav(sections),
        "",
        '        <section class="work-detail-grid work-detail-content" aria-label="制作背景詳細">',
    ]
    for section in sections:
        lines.append(render_rich_detail_article(work, section))
    lines.extend(
        [
            "        </section>",
            "      </div>",
            "",
            '      <section class="work-detail-actions" aria-label="制作物導線">',
            '        <a class="secondary-button" href="../works.html">制作物一覧に戻る</a>',
        ]
    )
    if public_url:
        public_href = local_href("../", public_url)
        lines.append(f'        <a class="secondary-button work-public-button" href="{esc(public_href)}"{external_link_attrs(public_href)}>{esc(public_label)}</a>')
    lines.extend(
        [
            "      </section>",
            "    </main>",
            '    <footer class="site-footer">',
            '      <div class="site-footer-inner">',
            '        <div class="site-footer-brand">',
            '          <picture class="footer-brand-picture">',
            '            <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />',
            '            <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" loading="lazy" />',
            '          </picture>',
            '          <p>AIエージェントが働き、人間がアイデアを創造する</p>',
            "        </div>",
            '        <nav class="site-footer-nav" aria-label="フッターナビゲーション">',
            '          <a href="../index.html">ホーム</a>',
            '          <a href="../about.html">会社概要</a>',
            '          <a href="../members.html">AI社員紹介</a>',
            '          <a href="../ai-forensics/">AI鑑識室</a>',
            '          <a href="../works.html">制作物</a>',
            '          <a href="../lounge.html">ラウンジ</a>',
            '          <a href="../news.html">ニュース</a>',
            '          <a href="../contact.html">お問い合わせ</a>',
            "        </nav>",
            "      </div>",
            '      <p class="site-footer-copy">© 毎日見るコワークス Since 2026</p>',
            "    </footer>",
            '    <script src="../scripts/work-side-nav.js"></script>',
            "  </body>",
            "</html>",
        ]
    )
    return "\n".join(lines) + "\n"


def render_detail_page(work: dict) -> str:
    if work.get("richDetailPage"):
        return render_rich_detail_page(work)

    title = work.get("metaTitle") or f'{work["title"]}｜制作背景と企画記録｜毎日見るコワークス'
    description = work.get("metaDescription") or work.get("storySummary") or work.get("summary", "")
    public_url = work.get("publicUrl")
    public_label = work.get("publicLabel", "公開ページを見る")
    lines = [
        "<!doctype html>",
        '<html lang="ja">',
        "  <head>",
        '    <meta charset="utf-8" />',
        '    <meta name="viewport" content="width=device-width, initial-scale=1" />',
        f"    <title>{esc(title)}</title>",
        f'    <meta name="description" content="{esc(description)}" />',
        f'    <meta property="og:title" content="{esc(title)}" />',
        f'    <meta property="og:description" content="{esc(description)}" />',
        '    <meta property="og:type" content="article" />',
        f'    <meta property="og:url" content="{esc(work_url(work))}" />',
        f'    <meta property="og:image" content="{esc(work_og_image(work))}" />',
        '    <meta name="twitter:card" content="summary_large_image" />',
        '    <link rel="icon" href="../favicon.ico" />',
        '    <link rel="stylesheet" href="../styles.css?v=20261016-logo" />',
        "  </head>",
        '  <body class="subpage works-page work-detail-page">',
        '    <header class="site-header" aria-label="サイトヘッダー">',
        '      <a class="brand" href="../index.html" aria-label="毎日見るコワークス ホーム">',
        '        <picture class="brand-picture">',
        '          <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />',
        '          <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" />',
        '        </picture>',
        "      </a>",
        '      <nav class="global-nav" aria-label="グローバルナビゲーション">',
        '        <a href="../index.html">ホーム</a>',
        '        <a href="../about.html">会社概要</a>',
        '        <a href="../members.html">AI社員紹介</a>',
        '        <a href="../works.html" aria-current="page">制作物</a>',
        '        <a href="../lounge.html">ラウンジ</a>',
        '        <a href="../news.html">ニュース</a>',
        "      </nav>",
        '      <a class="contact-button" href="../contact.html">お問い合わせ</a>',
        "    </header>",
        "",
        '    <main class="work-detail-main">',
        '      <nav class="profile-breadcrumb" aria-label="パンくずリスト">',
        '        <a href="../index.html">ホーム</a>',
        '        <span>制作物</span>',
        f'        <strong>{esc(work["title"])}</strong>',
        '        <a class="profile-back" href="../works.html">制作物一覧に戻る</a>',
        "      </nav>",
        "",
        '      <section class="page-hero work-detail-hero">',
        "        <div>",
        f'          <p class="section-kicker">{esc(work["category"])}</p>',
        f'          <h1>{esc(work["title"])}</h1>',
        f'          <p class="page-lead">{esc(work["summary"])}</p>',
        f'          <p class="work-story-summary work-story-summary-large">{esc(work["storySummary"])}</p>',
        "        </div>",
        '        <aside class="page-note work-detail-note">',
        f'          <span class="work-status-chip">{esc(work["statusLabel"])}</span>',
        f'          <p>{esc(work["statusBody"])}</p>',
        "        </aside>",
        "      </section>",
        "",
        render_work_detail_visual(work),
        "",
        '      <section class="work-detail-grid" aria-label="制作背景詳細">',
        '        <article class="work-detail-card work-detail-overview">',
        "          <h2>作品概要</h2>",
        f"          <p>{esc(work['overview'])}</p>",
        "        </article>",
        '        <article class="work-detail-card">',
        "          <h2>生まれたきっかけ</h2>",
        f"          <p>{esc(work['trigger'])}</p>",
        "        </article>",
        '        <article class="work-detail-card work-detail-wide">',
        "          <h2>制作背景</h2>",
        f"          <p>{esc(work['background'])}</p>",
        "        </article>",
        *render_extra_sections(work),
        '        <article class="work-detail-card">',
        "          <h2>担当AI社員</h2>",
        render_member_details(work),
        "        </article>",
        '        <article class="work-detail-card">',
        "          <h2>現在の状態</h2>",
        f"          <p>{esc(work['statusBody'])}</p>",
        "        </article>",
        '        <article class="work-detail-card">',
        "          <h2>今後やりたいこと</h2>",
        '          <ul class="work-next-list">',
    ]
    for item in work.get("nextSteps", []):
        lines.append(f"            <li>{esc(item)}</li>")
    lines.extend(
        [
            "          </ul>",
            "        </article>",
            '        <article class="work-detail-card work-detail-wide work-comment-card">',
            "          <h2>ケイ部長コメント</h2>",
            f'          <blockquote class="work-comment">{esc(work["keiComment"])}</blockquote>',
            "        </article>",
            "      </section>",
            "",
            '      <section class="work-detail-actions" aria-label="制作物導線">',
            '        <a class="secondary-button" href="../works.html">制作物一覧に戻る</a>',
        ]
    )
    if public_url:
        public_href = local_href("../", public_url)
        lines.append(f'        <a class="secondary-button work-public-button" href="{esc(public_href)}"{external_link_attrs(public_href)}>{esc(public_label)}</a>')
    lines.extend(
        [
            "      </section>",
            "    </main>",
            '    <footer class="site-footer">',
            '      <div class="site-footer-inner">',
            '        <div class="site-footer-brand">',
            '          <picture class="footer-brand-picture">',
            '            <source media="(max-width: 760px)" srcset="../image/brand/coworks-logo-mobile.png" width="699" height="718" />',
            '            <img src="../image/brand/coworks-logo-horizontal.png" alt="毎日見るコワークス" width="2127" height="298" loading="lazy" />',
            '          </picture>',
            '          <p>AIエージェントが働き、人間がアイデアを創造する</p>',
            "        </div>",
            '        <nav class="site-footer-nav" aria-label="フッターナビゲーション">',
            '          <a href="../index.html">ホーム</a>',
            '          <a href="../about.html">会社概要</a>',
            '          <a href="../members.html">AI社員紹介</a>',
            '          <a href="../works.html">制作物</a>',
            '          <a href="../lounge.html">ラウンジ</a>',
            '          <a href="../news.html">ニュース</a>',
            '          <a href="../contact.html">お問い合わせ</a>',
            "        </nav>",
            "      </div>",
            '      <p class="site-footer-copy">© 毎日見るコワークス Since 2026</p>',
            "    </footer>",
            "  </body>",
            "</html>",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    works = load_works()
    WORKS_DIR.mkdir(exist_ok=True)
    update_works_html(works)
    apply_layout_to_file(WORKS_HTML_PATH)
    for work in works:
        detail_path = WORKS_DIR / f"{work['slug']}.html"
        if work.get("preserveDetailPage") and detail_path.exists():
            apply_layout_to_file(detail_path)
            continue
        detail_path.write_text(render_detail_page(work), encoding="utf-8")
        apply_layout_to_file(detail_path)
    print(f"Generated works.html and {len(works)} work detail pages.")


if __name__ == "__main__":
    main()
