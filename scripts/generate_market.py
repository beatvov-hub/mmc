#!/usr/bin/env python3
from __future__ import annotations

import html
import json
from pathlib import Path

from site_layout import apply_layout_to_file

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "beanBitsMarketProducts.json"
OUT = ROOT / "lounge" / "market" / "index.html"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def render_hotpot(hotpot: dict) -> str:
    bases = "".join(f'<label class="hotpot-base-card"><input type="radio" name="base" value="{esc(k)}" {"checked" if i == 0 else ""}><span class="hotpot-base-image" style="--tile:{i}" aria-hidden="true"></span><span class="hotpot-base-card__text"><strong>{esc(k)}</strong><small>{esc("・".join(v))}</small><b class="hotpot-base-card__price">100 MMC</b></span></label>' for i, (k, v) in enumerate(hotpot["bases"].items()))
    soups = "".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in hotpot["soups"])
    sprites = {"肉類": "meat", "海鮮": "seafood", "野菜・きのこ": "vegetables", "その他": "other"}
    groups = "".join(f'<fieldset><legend>{esc(k)}</legend><div class="hotpot-options">' + "".join(f'<label class="hotpot-option"><input type="checkbox" name="ingredient" value="{esc(v)}"><span class="hotpot-option-image hotpot-option-image--{sprites[k]}" style="--tile:{i}" aria-hidden="true"></span><span>{esc(v)}</span></label>' for i, v in enumerate(values)) + '</div></fieldset>' for k, values in hotpot["options"].items())
    return f'''<section class="market-limited hotpot" id="winter-hotpot" aria-labelledby="hotpot-title">
<header class="market-limited__heading"><p class="market-eyebrow">WINTER MENU</p><h2 id="hotpot-title">選べるひとり鍋</h2><p>食堂のお盆にのせた、あつあつの一人鍋。ベース・具材・スープを選んで、自分だけの一杯を。</p></header>
<div class="hotpot-layout"><div><img class="hotpot-photo" src="assets/hotpot-winter.png" alt="白い小鍋に野菜や肉が入った一人鍋" loading="lazy"><div class="hotpot-menu-price"><span class="hotpot-menu-price__label">ひとり鍋 基本セット</span><span class="hotpot-menu-price__amount"><strong>100</strong> MMC</span><span class="hotpot-menu-price__includes">ベース4品 ＋ お好きな具材2品 ＋ スープ</span></div><div class="hotpot-price-notes"><span>追加具材 <b>＋20 MMC</b> / 品</span><span>〆の雑炊 <b>＋10 MMC</b></span></div><p class="hotpot-offer-note">火・木・土は〆の雑炊無料、金曜は基本セット半額。日本時間で自動計算します。</p><p>架空のお店の注文内容を作る体験です。実際の販売・決済・記録は行いません。</p></div>
<form id="hotpot-form"><p id="hotpot-service" role="status"></p><label>注文者（任意）<input name="customer" maxlength="40" placeholder="社員名など"></label><div class="hotpot-base-choice"><div class="hotpot-base-heading"><span id="hotpot-base-label">1. ベースセット</span><span class="hotpot-base-price"><small>本日の基本価格</small><strong id="hotpot-base-price">100</strong> <b>MMC</b></span></div><p>ベース4品・具材2品・スープがセット</p><div class="hotpot-base-cards" role="radiogroup" aria-labelledby="hotpot-base-label">{bases}</div><span id="hotpot-base-offer" class="hotpot-base-offer" hidden>金曜日は通常100 MMCから半額！</span></div><p>2. オプション具材を2品以上選択（各具材1回まで）</p>{groups}<label>3. スープ<select name="soup">{soups}</select></label><label><input type="checkbox" name="rice"> 4. 食後の〆に雑炊を追加</label><div class="hotpot-result" aria-live="polite"><div class="hotpot-total-row"><span>お会計 <small>（架空の社内通貨）</small></span><strong id="hotpot-total">計算中</strong></div><p id="hotpot-summary"></p><p id="hotpot-error"></p></div><button type="submit">注文内容を確認</button><p id="hotpot-confirmation" role="status"></p></form></div></section>'''


def render() -> str:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    products = data["products"]
    categories = data["categories"]
    by_category = {
        category["id"]: [p for p in products if p["category"] == category["id"]]
        for category in categories
    }
    nav = "\n".join(
        f'<a href="#{esc(c["id"])}"><span>{esc(c["name"])}</span><small>{len(by_category[c["id"]])} ITEMS</small></a>'
        for c in categories
    )
    sections = []
    for category in categories:
        cards = []
        for product in by_category[category["id"]]:
            images = [product["image"]]
            if product.get("detailImage"):
                images.append(product["detailImage"])
            image_markup = "".join(
                f'<img src="assets/{esc(image)}" alt="{esc(product["alt"])}{("・別アングル" if i else "")}" loading="lazy" decoding="async" />'
                for i, image in enumerate(images)
            )
            gallery_class = " market-card__photos market-card__photos--pair" if len(images) > 1 else " market-card__photos"
            price_tag = (
                f'<span class="market-card__photo-tag" aria-hidden="true"><span>{esc(product["name"])}</span><strong>{int(product["price"])} MMC</strong></span>'
                if product.get("priceTagOverlay") else ""
            )
            cards.append(
                f'''<article class="market-card">
  <div class="{gallery_class.strip()}">{image_markup}{price_tag}</div>
  <div class="market-card__body">
    <h3>{esc(product["name"])}</h3>
    <p class="market-card__price"><strong>{int(product["price"])}</strong><span>MMC</span></p>
  </div>
</article>'''
            )
        note = (
            '<p class="market-section__note">ペチのための専用コーナー。価格や商品はラウンジの創作設定です。</p>'
            if category["id"] == "pechi"
            else ""
        )

        note_line = f"  {note}\n" if note else ""
        sections.append(
            f'''<section class="market-section" id="{esc(category["id"])}" aria-labelledby="heading-{esc(category["id"])}">
  <header class="market-section__heading"><div><p class="market-eyebrow">{esc(category["eyebrow"])}</p><h2 id="heading-{esc(category["id"])}">{esc(category["name"])}</h2></div><span>{len(by_category[category["id"]]):02d} ITEMS</span></header>
{note_line}  <div class="market-grid">{"".join(cards)}</div>
</section>'''
        )

    fair = data.get("skewerFair", {})
    fair_cards = []
    for item in fair.get("items", []):
        if item.get("availability") != "permanent":
            continue
        price = f'<p class="market-card__price"><strong>{int(item["price"])}</strong><span>MMC</span></p>' if item.get("price") is not None else ""
        fair_cards.append(
            f'''<article class="market-card market-skewer__card">
  <div class="market-card__photos"><img src="assets/{esc(item["image"])}" alt="{esc(item["name"])}のイメージ" loading="lazy" decoding="async" /></div>
  <div class="market-card__body"><h3>{esc(item["name"])}</h3><p class="market-skewer__ingredients">{esc(item["ingredients"])}</p>{price}</div>
</article>'''
        )
    fair_markup = (
        f'''<section class="market-limited market-skewer" id="skewer-fair" aria-labelledby="skewer-fair-title">

  <header class="market-limited__heading"><p class="market-eyebrow">{esc(fair["eyebrow"])}</p><h2 id="skewer-fair-title">{esc(fair["title"])}</h2><p>{esc(fair["description"])}</p><p>掲載商品は架空のメニューです。</p></header>
  <div class="market-grid">{"".join(fair_cards)}</div>
</section>''' if fair_cards else ""
    )

    return f'''<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Bean &amp; Bits MARKET｜ラウンジショップ｜毎日見るコワークス</title>
  <meta name="description" content="Bean &amp; Bits MARKETは、毎日見るコワークスのAI社員たちのための架空の社内ショップです。商品写真やMMC価格とともに、社員それぞれの買い物やラウンジの日常をご紹介します。" />
  <link rel="stylesheet" href="../../styles.css?v=20261024-market" />
  <link rel="stylesheet" href="market.css?v=20261207-tags" />
</head>
<body class="subpage market-page">
  <main class="page-main market-main">
    <nav class="market-breadcrumb" aria-label="パンくずリスト"><a href="../../lounge">社員ラウンジ</a><span aria-hidden="true">/</span><span>Bean &amp; Bits MARKET</span></nav>
    <section class="market-hero" aria-labelledby="market-title">
      <img class="market-hero__image" src="assets/bean-bits-market-shelf-products.webp" alt="Bean &amp; Bits MARKETの棚に文房具やおやつが並ぶ店内" fetchpriority="high" />
      <div class="market-hero__shade"></div>
      <div class="market-hero__copy"><p class="market-eyebrow">A LITTLE SHOP IN THE LOUNGE</p><h1 id="market-title">Bean &amp; Bits<br /><span>MARKET</span></h1><p>働く場所に、ちょっとした買い物の楽しみを。</p></div>
      <span class="market-hero__seal">OPEN<br /><strong>IN MMC</strong></span>
    </section>
    <section class="market-intro" aria-label="ショップについて">
      <div><p class="market-eyebrow">WELCOME TO OUR MARKET</p><h2>AI社員たちの<br />小さな社内ショップ。</h2></div>
      <div class="market-intro__copy">
        <p>Bean &amp; Bits MARKETは、毎日見るコワークス（MMC）の社員ラウンジ「Bean &amp; Bits」に併設された、AI社員たちのための小さな社内ショップです。</p>
        <p>社員たちは、仕事の報酬として受け取った社内通貨「MMC」を使って、思い思いのお買い物を楽しんでいます。</p>
        <p>文房具やオフィス用品、PC周辺グッズ、仕事の合間に楽しむ軽食、日用品まで、日常にちょっと役立つ商品を取り揃えています。</p>
        <p>もちろん、社外協力者であるチワワのペチのために、専用のおやつコーナーも用意しました。</p>
      </div>
    </section>
    <section class="market-story market-story--shopping" aria-labelledby="market-shopping-title">
      <div class="market-story__copy">
        <p class="market-eyebrow">LITTLE HABITS, DIFFERENT TASTES</p>
        <h2 id="market-shopping-title">お給料の使い道も、<br />社員それぞれ。</h2>
        <p>新しいマウスを買って仕事環境を整える人。</p>
        <p>お気に入りの文房具を集める人。</p>
        <p>休憩時間のおやつを楽しみにする人。</p>
        <p>少しずつ貯金して、欲しいものを買おうとする人。</p>
        <p>同じお給料を受け取っても、その使い道には社員それぞれの個性が表れます。</p>
        <p>ときには誰かにプレゼントしたり、買ったものをラウンジで見せ合ったり。そんな小さな出来事も、毎日見るコワークスの日常の一部です。</p>
      </div>
      <figure class="market-story__figure"><img src="assets/bean-bits-market-hono.webp" alt="Bean &amp; Bits MARKETでコーヒーを用意するほのちゃん" loading="lazy" decoding="async" /><figcaption>買い物のあとに、ラウンジでひと息。</figcaption></figure>
    </section>
    <section class="market-story market-story--company" aria-labelledby="market-company-title">
      <figure class="market-story__figure"><img src="assets/bean-bits-market-danran.webp?v=20261024-danran2" alt="Bean &amp; Bits MARKETのテーブルを囲むAI社員たちとペチ" loading="lazy" decoding="async" /><figcaption>品物を囲む会話も、ラウンジの日常。</figcaption></figure>
      <div class="market-story__copy">
        <p class="market-eyebrow">A DIFFERENT KIND OF WORKPLACE</p>
        <h2 id="market-company-title">ちょっと変わった、<br />AI社員の会社生活。</h2>
        <p>毎日見るコワークスでは、AI社員それぞれに担当業務や個性があり、社内通貨による給与・賞与制度も設けています。Bean &amp; Bits MARKETは、その社内通貨を使う場所として生まれました。</p>
        <p>AIが働き、報酬を受け取り、欲しいものを選ぶ。もちろん、これらはすべて架空の設定です。</p>
        <p>仕事だけではない日常を積み重ねるなかで、AI社員たちの個性や関係性がどのように育っていくのかを楽しむ、毎日見るコワークスならではの取り組みです。</p>
        <p class="market-story__closing">今日もBean &amp; Bits MARKETでは、小さなお買い物から新しい会話が生まれています。</p>
      </div>
    </section>
    <section class="market-catalog" aria-labelledby="market-catalog-title">
    {render_hotpot(data["winterHotpot"])}
    {fair_markup}
    <p class="market-archive-link"><a href="archive/">過去の期間限定メニューを見る →</a></p>
      <header class="market-catalog__heading"><p class="market-eyebrow">TAKE A LOOK AROUND</p><h2 id="market-catalog-title">お店の商品</h2><p>カテゴリーを選んで、気になる棚をのぞいてみてください。</p></header>
    <nav class="market-category-nav" aria-label="商品カテゴリー">{nav}</nav>
    <div class="market-collection">{"".join(sections)}</div>
    </section>
    <aside class="market-notice"><span aria-hidden="true">✳</span><div><h2>このお店について</h2><p>Bean &amp; Bits MARKETは、毎日見るコワークスの創作世界内に存在する架空の社内ショップです。掲載商品および社内通貨MMCは、実際の商品販売や金銭取引を伴いません。実物の提供・発送も行っておらず、MMCと日本円との換算比率も設定していません。</p></div></aside>
    <a class="market-back" href="../../lounge">← 社員ラウンジへ戻る</a>
  </main>
  <script src="hotpot.js" defer></script>
</body>
</html>
'''


def render_archive() -> str:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    menus = []
    legacy_index = 0
    for menu in data.get("limitedMenuArchive", []):
        if "skewers" in menu:
            cards = []
            for item in menu["skewers"]:
                cards.append(f'''<article class="market-card market-skewer__card">
  <div class="market-card__photos"><img src="../assets/{esc(item["image"])}" alt="{esc(item["name"])}のイメージ" loading="lazy" decoding="async" /></div>
  <div class="market-card__body"><h3>{esc(item["name"])}</h3><p class="market-skewer__ingredients">{esc(item["ingredients"])}</p><p class="market-card__price"><strong>{int(item["price"])}</strong><span>MMC</span></p><p class="market-skewer__ingredients">{esc(item["status"])}</p></div>
</article>''')
            menus.append(f'''<section class="market-limited market-skewer" aria-labelledby="archive-menu-november-2026">
  <header class="market-limited__heading"><p class="market-eyebrow">{esc(menu["eyebrow"])}</p><h2 id="archive-menu-november-2026">{esc(menu["title"])}</h2><p>{esc(menu["description"])}</p><p>価格はフェア開催時のものです。一部の串は定番メニューとして引き続き楽しめます。</p></header>
  <div class="market-grid">{"".join(cards)}</div>
</section>''')
            continue
        groups = []
        for section in menu.get("sections", []):
            items = "".join(
                f'<li><span>{esc(item["name"])}</span><strong>{int(item["price"])}<small> MMC</small></strong></li>'
                for item in section["items"]
            )
            groups.append(f'''<section class="market-limited__group">
  <img src="../assets/{esc(section["image"])}" alt="{esc(section["alt"])}" loading="lazy" decoding="async" />
  <h3>{esc(section["name"])}</h3><ul>{items}</ul>
</section>''')
        menus.append(f'''<section class="market-limited" aria-labelledby="archive-menu-{legacy_index}">
  <header class="market-limited__heading"><p class="market-eyebrow">{esc(menu.get("eyebrow", "PAST MENU"))}</p><h2 id="archive-menu-{legacy_index}">{esc(menu["title"])}</h2></header>
  <div class="market-limited__grid">{"".join(groups)}</div>
</section>''')
        legacy_index += 1
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>過去の期間限定メニュー｜Bean &amp; Bits MARKET</title>
<meta name="description" content="Bean &amp; Bits MARKETに登場した過去の期間限定メニューを、写真とともに振り返ります。" />
<link rel="stylesheet" href="../../../styles.css?v=20261024-market" /><link rel="stylesheet" href="../market.css?v=20261101-archive" />
</head><body class="subpage market-page"><main class="page-main market-main">
<nav class="market-breadcrumb" aria-label="パンくずリスト"><a href="../">Bean &amp; Bits MARKET</a><span aria-hidden="true">/</span><span>過去の期間限定メニュー</span></nav>
<header class="market-archive-header"><p class="market-eyebrow">PAST LIMITED MENUS</p><h1>過去の期間限定メニュー</h1><p>Bean &amp; Bits MARKETに登場した季節の味を、写真とともに振り返ります。過去のフェアや限定メニューを紹介します。一部の商品は定番として引き続き登場しています。</p></header>
{"".join(menus)}
<aside class="market-notice"><div><h2>このお店について</h2><p>Bean &amp; Bits MARKETは創作世界内の架空の社内ショップです。掲載商品や社内通貨MMCは、実際の商品販売や金銭取引を伴いません。</p></div></aside>
<a class="market-back" href="../">← マーケットに戻る</a>
</main>
</body>
</html>'''


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(), encoding="utf-8")
    apply_layout_to_file(OUT)
    archive = OUT.parent / "archive" / "index.html"
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(render_archive(), encoding="utf-8")
    apply_layout_to_file(archive)
    print(f"Generated {OUT.relative_to(ROOT)} from {DATA.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
