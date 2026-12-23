#!/usr/bin/env python3
"""Build Goodfield from public RSS feeds. No API keys or accounts required."""
import argparse, datetime as dt, email.utils, hashlib, html, json, random, re
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEEDS = [
    ("Reasons to be Cheerful", "https://reasonstobecheerful.world/rss/", "reasonstobecheerful.world"),
    ("Good News Network", "https://www.goodnewsnetwork.org/feed/", "goodnewsnetwork.org"),
    ("The Optimist Daily", "https://www.optimistdaily.com/feed/", "optimistdaily.com"),
]
LENSES = {
    "Planet": (["ocean","forest","climate","energy","solar","seaweed","wildlife","species","reef","recycl","water","nature","plant","river","emissions","conservation"], ("#b8cbb0","#467b61","#254f42")),
    "Community": (["community","neighborhood","street","school","volunteer","teacher","students","city","public","housing","library","libraries","town","neighbors"], ("#f2bc86","#c97048","#843f34")),
    "Science": (["science","research","scientists","discovery","study","medical","health","surgery","medicine","treatment","vaccine","patients","technology","invention"], ("#a8c9d0","#578997","#34576e")),
    "People": (["kindness","help","raised","donat","rescue","family","teacher","neighbor","gift","volunteer","mentor","artist","achievement"], ("#f2d18f","#d7973e","#765729")),
}
BLOCK = [" killed"," death","deadly"," murder"," shooting"," war "," attack"," disaster"," tragedy"," traumatic"," outraged"," scandal"," shocking"," you won't"," click here"," lost boy"," sleep loss"," host gifts"," gifts to bring"," cancer diagnosis"," injuries"," surviving "," survived "," scandal"," podcast transcript"," murder"," outraged"]
def esc(s): return html.escape(str(s), quote=True)
def lens_for(title):
    t = " " + title.lower() + " "
    if any(x in t for x in BLOCK): return None
    scores = [(sum(w in t for w in words), name) for name,(words,_) in LENSES.items()]
    score, name = max(scores, key=lambda x:x[0])
    return name if score else None
def allowed_url(url, domain):
    p = urllib.parse.urlparse(url)
    return p.scheme == "https" and (p.hostname == domain or p.hostname == "www."+domain) and not p.username
def parse_feed(raw, name, domain):
    root=ET.fromstring(raw); result=[]
    for item in root.findall(".//item"):
        title=" ".join((item.findtext("title") or "").split())
        url=(item.findtext("link") or "").strip().split("?")[0]
        category=lens_for(title)
        if not title or not category or not allowed_url(url,domain): continue
        try: date=email.utils.parsedate_to_datetime(item.findtext("pubDate") or "").astimezone(dt.timezone.utc).date().isoformat()
        except (ValueError, TypeError, AttributeError): continue
        sid=hashlib.sha256(url.encode()).hexdigest()[:14]
        result.append(dict(id=sid,title=title,url=url,source=name,date=date,lens=category))
    return result
def fetch():
    rows=[]; status=[]
    for name,url,domain in FEEDS:
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Goodfield/1.0 public RSS reader"})
            with urllib.request.urlopen(req,timeout=25) as r: raw=r.read(4_000_000)
            items=parse_feed(raw,name,domain); rows.extend(items); status.append({"source":name,"count":len(items),"state":"ok"})
        except Exception as e: status.append({"source":name,"count":0,"state":"unavailable"}); print(name, type(e).__name__)
    return rows,status
def art(lens, seed):
    rng=random.Random(seed); light,mid,dark=LENSES[lens][1]
    sunx=rng.randint(250,540); suny=rng.randint(65,125)
    lines=[]
    for i in range(8):
        y=151+i*17; a=rng.randint(32,80); b=rng.randint(28,68)
        d=f"M -30 {y} C 95 {y-a}, 180 {y+b}, 295 {y-12} S 470 {y-a}, 640 {y+10} L 640 380 L -30 380 Z"
        lines.append(f'<path d="{d}" fill="{mid if i%2==0 else dark}" opacity="{0.35+i*.075:.2f}"/>')
    motif = {
      "Planet": '<g stroke="currentColor" stroke-width="3" fill="none"><path d="M100 216 Q140 143 174 102 M124 172 Q91 157 91 128 Q123 129 139 153 M143 142 Q145 105 184 88 Q186 121 158 143"/></g>',
      "Community": '<g stroke="currentColor" stroke-width="3" fill="none"><path d="M86 207 V150 L120 125 L154 150 V207 M154 207 V166 L184 144 L214 166 V207 M104 207 V171 H128 V207"/></g>',
      "Science": '<g stroke="currentColor" stroke-width="3" fill="none"><ellipse cx="139" cy="156" rx="49" ry="18"/><ellipse cx="139" cy="156" rx="49" ry="18" transform="rotate(60 139 156)"/><ellipse cx="139" cy="156" rx="49" ry="18" transform="rotate(120 139 156)"/><circle cx="139" cy="156" r="5" fill="currentColor"/></g>',
      "People": '<g stroke="currentColor" stroke-width="3" fill="none"><circle cx="121" cy="141" r="15"/><circle cx="164" cy="141" r="15"/><path d="M88 205 Q89 162 121 163 Q145 163 151 184 M135 183 Q141 163 164 163 Q197 164 198 205"/></g>'
    }[lens]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 340" role="img" aria-label="Abstract {lens.lower()} editorial illustration"><defs><pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="{dark}" opacity=".25"/></pattern></defs><rect width="600" height="340" fill="{light}"/><circle cx="{sunx}" cy="{suny}" r="48" fill="#fff3cb"/><rect width="600" height="340" fill="url(#dots)"/>{"".join(lines)}<g color="#fff1d1">{motif}</g></svg>'''
def story_html(s, prefix=""):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(s['title'])} | Goodfield</title><meta name="description" content="Source receipt for a Goodfield story from {esc(s['source'])}."><meta property="og:title" content="{esc(s['title'])}"><meta property="og:image" content="https://akashjadon04.github.io/goodfield-1627/assets/og.png"><link rel="stylesheet" href="../style.css"></head><body><header class="top"><a class="brand" href="../index.html"><span class="mark">✳</span> Goodfield</a><a href="../index.html">← Back to edition</a></header><main class="receipt"><p class="eyebrow">SOURCE RECEIPT / {esc(s['lens'])}</p><h1>{esc(s['title'])}</h1><img class="receipt-art" src="../assets/{s['id']}.svg" alt="Abstract editorial illustration"><p>Published by <strong>{esc(s['source'])}</strong> · {esc(s['date'])}</p><p>Read the original reporting for evidence and context. This illustration is editorial, not a photograph of the event.</p><a class="button" href="{esc(s['url'])}" rel="noopener noreferrer" target="_blank">Read original source ↗</a></main><footer><a href="https://www.gnars.com/community/bounties/8453/1627">POIDH bounty #1627</a></footer></body></html>'''
def render(rows,status):
    (ROOT/"data").mkdir(exist_ok=True); (ROOT/"assets").mkdir(exist_ok=True); (ROOT/"stories").mkdir(exist_ok=True)
    (ROOT/"data/stories.json").write_text(json.dumps({"stories":rows,"sources":status},ensure_ascii=False,indent=2)+"\n")
    cards=[]
    for s in rows:
        (ROOT/"assets"/(s["id"]+".svg")).write_text(art(s["lens"],s["id"]))
        (ROOT/"stories"/(s["id"]+".html")).write_text(story_html(s))
        cards.append(f'''<article class="card" data-id="{s['id']}" data-lens="{esc(s['lens'])}" data-search="{esc((s['title']+' '+s['source']).lower())}"><a class="art-link" href="stories/{s['id']}.html"><img src="assets/{s['id']}.svg" alt="Abstract {esc(s['lens'])} illustration" loading="lazy"></a><div class="card-body"><p class="eyebrow">{esc(s['lens'])} <span>·</span> {esc(s['date'])}</p><h3><a href="stories/{s['id']}.html">{esc(s['title'])}</a></h3><button class="save" type="button" aria-pressed="false">Save story</button><p class="source">{esc(s['source'])} <a href="{esc(s['url'])}" target="_blank" rel="noopener noreferrer" aria-label="Read original at {esc(s['source'])}">Source ↗</a></p></div></article>''')
    s=rows[0]
    state=" · ".join(f"{esc(x['source'])} {'connected' if x['state']=='ok' else 'unavailable'}" for x in status)
    page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A source-linked field guide to positive developments in science, community, people and the planet."><meta property="og:title" content="Goodfield — Proof of progress"><meta property="og:description" content="A live, source-linked positive news edition for POIDH bounty #1627."><meta property="og:image" content="https://akashjadon04.github.io/goodfield-1627/assets/og.png"><title>Goodfield — Proof of progress</title><link rel="stylesheet" href="style.css"><script defer src="app.js"></script></head><body><header class="top"><a class="brand" href="index.html"><span class="mark">✳</span> Goodfield</a><a href="#edition">Explore edition ↓</a></header><main><section class="hero"><div class="hero-copy"><p class="eyebrow">THE GOODFIELD EDITION / {esc(s['date'])}</p><h1>Proof of<br><em>progress.</em></h1><p>A field guide to good things happening around the world. Every story leads back to its source.</p><a class="button" href="stories/{s['id']}.html">Read the lead story ↗</a></div><div class="hero-art"><img src="assets/{s['id']}.svg" alt="Abstract {esc(s['lens'])} editorial artwork"><div><span class="eyebrow">LEAD / {esc(s['lens'])}</span><h2><a href="stories/{s['id']}.html">{esc(s['title'])}</a></h2><p>{esc(s['source'])} · {esc(s['date'])}</p></div></div></section><section id="edition" class="edition"><div class="section-head"><div><p class="eyebrow">THE READING ROOM</p><h2>Explore the edition</h2></div><label>Search stories <input id="search" type="search" placeholder="Search by title or source"></label></div><div class="filters" role="group" aria-label="Filter by topic"><button data-filter="All" aria-pressed="true">All</button>{''.join(f'<button data-filter="{x}" aria-pressed="false">{x}</button>' for x in LENSES)}<button data-filter="Saved" aria-pressed="false">Saved</button></div><p id="count" aria-live="polite"></p><div class="grid">{''.join(cards)}</div></section><section class="method"><p class="eyebrow">HOW THE EDITION WORKS</p><h2>Sources, with receipts.</h2><p>Public RSS feeds are checked on a six-hour schedule. Headlines are kept as published, filtered by topic and linked to the original reporting. Keyword filtering is imperfect; please check the source for context. Artwork is abstract and illustrative.</p><p class="status">Last build: {esc(dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))} · {state}</p></section></main><footer><span>Goodfield · Open source</span><a href="https://github.com/akashjadon04/goodfield-1627">Source code ↗</a><a href="https://www.gnars.com/community/bounties/8453/1627">POIDH bounty #1627 ↗</a></footer></body></html>'''
    (ROOT/"index.html").write_text(page)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--refresh",action="store_true"); a=p.parse_args()
    old=ROOT/"data/stories.json"; prior=json.loads(old.read_text()) if old.exists() else {"stories":[],"sources":[]}
    if a.refresh:
        rows,status=fetch()
        failed={s["source"] for s in status if s["state"]!="ok"}
        rows += [s for s in prior["stories"] if s["source"] in failed]
    else: rows,status=prior["stories"],prior["sources"]
    dedup={s["id"]:s for s in rows}
    rows=sorted(dedup.values(),key=lambda s:(s["date"],s["id"]),reverse=True)[:36]
    if not rows: raise SystemExit("No verified feed stories available; keeping previous edition.")
    render(rows,status); print(f"Built {len(rows)} stories from {len(status)} sources")
if __name__=="__main__": main()
