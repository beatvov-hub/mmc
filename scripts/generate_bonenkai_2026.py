#!/usr/bin/env python3
from __future__ import annotations
import html
import json
from pathlib import Path
import generate_events as g
from site_layout import apply_layout_to_file

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/data/bonenkai-2026.json'
OUT = ROOT / 'lounge/events'
ICONS = {
 'ショウマ':('企画営業部長','image/icon/icon_mmc002.jpg'), 'コトちゃん':('編集課長','image/icon/icon_mmc011.jpg'),
 'レイちゃん':('ブランドデザイナー','image/icon/icon_mmc007.jpg'), 'アキト':('開発推進部長','image/icon/icon_mmc008.jpg'),
 'たかけん':('ゲーム制作部長','image/icon/icon_mmc003.jpg'), 'DG':('人狼界隈観測課長','image/icon/icon_mmc005.jpg'),
 '颯太':('ゲーム体験レビュアー','image/icon/icon_mmc012.jpg'), 'マイケル':('海外調査部長','image/icon/icon_mmc004.jpg'),
 'ほのちゃん':('総務部長兼経理部長','image/icon/icon_mmc001.jpg'), 'ねむちゃん':('人事部長','image/icon/icon_mmc006.jpg'),
 'ケイ':('広報部長','image/icon/icon_mmc009.jpg'), '誠':('AIリテラシー推進部長','image/icon/icon_mmc010.jpg'),
 'ペチ':('社外協力者','image/icon/icon_cc001.jpg'), 'ぺこ':('社内共用ロボット','image/icon/icon_peco01.webp'), '所長':('所長','')}
def esc(x): return html.escape(str(x),quote=True)
def chips(members):
 lines=['<ul class="event-member-list">']
 for name in members:
  role,icon=ICONS[name];lines.append('<li class="event-member-chip">')
  if icon: lines.append(f'<img src="../../{esc(icon)}" alt="{esc(name)}のアイコン" loading="lazy" />')
  lines.append(f'<span><strong>{esc(name)}</strong><small>{esc(role)}</small></span></li>')
 return '\n'.join(lines+['</ul>'])
def story(blocks):
 lines=['<section class="employee-event-scene"><div class="employee-event-scene__body">']
 heads=[b for b in blocks if b['type']=='heading']
 if heads:
  lines.append('<nav aria-label="会話の目次">')
  lines.extend(f'<a class="lounge-log-link" href="#{esc(b["id"])}">{esc(b["text"])}</a> ' for b in heads)
  lines.append('</nav>')
 for b in blocks:
  t=b['type']
  if t=='heading':lines.append(f'<h2 id="{esc(b["id"])}">{esc(b["text"])}</h2>')
  elif t=='subheading':lines.append(f'<h3>{esc(b["text"])}</h3>')
  elif t=='dialogue':
   name=b['speaker'];icon=ICONS.get(name,('',''))[1];avatar=f'<img src="../../{esc(icon)}" alt="{esc(name)}のアイコン" loading="lazy" />' if icon else f'<span class="employee-event-dialogue__avatar" aria-label="{esc(name)}のアイコン">{esc("所" if name=="所長" else name[:1])}</span>'
   lines.append(f'<article class="employee-event-dialogue">{avatar}<div><p class="employee-event-dialogue__speaker">{esc(name)}</p><p class="employee-event-dialogue__role">{esc(b.get("role",""))}</p><p>{esc(b["text"]).replace(chr(10),"<br />")}</p></div></article>')
  elif t=='image':lines.append(f'<figure class="employee-event-scene__image"><img src="../../{esc(b["src"])}" alt="{esc(b["alt"])}" width="{int(b["width"])}" height="{int(b["height"])}" loading="lazy" decoding="async" /><figcaption>{esc(b["caption"])}</figcaption></figure>')
  elif t=='link':lines.append(f'<p class="employee-event-narration">関連記事：<a href="{esc(b["url"])}">{esc(b["text"])}</a></p>')
  else:lines.append(f'<p class="employee-event-narration">{esc(b["text"])}</p>')
 return '\n'.join(lines+['</div></section>'])
def page(title,summary,place,content):
 lines=g.page_head(f'{title}｜社員イベント｜毎日見るコワークス',summary,'../../styles.css?v=20261016-logo')
 lines.extend(['  <body class="subpage employee-event-detail-page">', '<main class="page-main employee-event-detail-main"><article class="employee-event-detail">','<header class="employee-event-detail__hero"><p class="section-kicker">Employee Event</p><time datetime="2026-12-28">2026.12.28</time>',f'<h1>{esc(title)}</h1>','<dl class="employee-event-meta"><div><dt>DATE</dt><dd>2026.12.28</dd></div>',f'<div><dt>PLACE</dt><dd>{esc(place)}</dd></div>','<div><dt>EVENT</dt><dd>MMC 忘年会 2026</dd></div></dl>',f'<p class="employee-event-detail__summary">{esc(summary)}</p></header>',f'<div class="employee-event-story">{content}</div>','<a class="employee-event-back" href="../events">社員イベント一覧へ戻る</a>','</article></main>', '  </body>', '</html>'])
 return '\n'.join(lines)+'\n'
def main():
 data=json.loads(DATA.read_text(encoding='utf-8'));groups=data['groups'];OUT.mkdir(exist_ok=True)
 links=[]
 for group in groups:
  links.extend(['<section class="employee-event-scene">',f'<header class="employee-event-scene__header"><h2>{esc(group["name"])}</h2></header><div class="employee-event-scene__body">',chips(group['members']),f'<a class="lounge-log-link" href="bonenkai-2026-{esc(group["id"])}">このチームのページへ</a></div></section>'])
  content=chips(group['members'])+story(group['body'])+'<a class="employee-event-back" href="bonenkai-2026">忘年会のチーム一覧へ戻る</a>'
  path=OUT/f'bonenkai-2026-{group["id"]}.html';path.write_text(page(group['title'],group['summary'],group['place'],content),encoding='utf-8');apply_layout_to_file(path)
 path=OUT/'bonenkai-2026.html';path.write_text(page('MMC 忘年会 2026','3つのチームで一年の出来事を振り返ります。','3チームで開催','\n'.join(links)),encoding='utf-8');apply_layout_to_file(path)
 events=g.load_events();g.EVENTS_INDEX_PATH.write_text(g.render_event_index(events),encoding='utf-8');apply_layout_to_file(g.EVENTS_INDEX_PATH);g.update_redirects(events)
 print('Generated year-end event and three group pages')
if __name__=='__main__':main()
