# -*- coding: utf-8 -*-
"""Kitiya only: PICK UP + лимитки"""
import re, time, urllib.request, urllib.parse, json, html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
def _get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Language": "ja,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

KITIYA_NAME = "Kitiya"
KITIYA_URL = "https://www.kitiya.jp"
_TAG_RE = re.compile(r"<[^>]+>")

_KI_TTL_RE = re.compile(r'<div class="c-item-list__ttl">.*?<a href="\?pid=(\d+)">(.*?)</a>', re.S)
_KI_PRICE_RE = re.compile(r'<div class="c-item-list__price([^"]*)">(.*?)</div>', re.S)

def _kitiya_cards(html, base, prefix, shop_name, prefiltered=True, tag=""):
    items = []
    for block in html.split('<li class="c-item-list__item">')[1:]:
        nm = _KI_TTL_RE.search(block)
        if not nm: continue
        pid, name_html = nm.group(1), nm.group(2)
        title = re.sub(r"\s+", " ", _TAG_RE.sub("", name_html)).strip()
        title = re.sub(r"^(新色入荷|新入荷|再入荷|予約|SALE|NEW|■)\s*", "", title).strip()
        if not title: continue
        pm = _KI_PRICE_RE.search(block)
        sold = bool(pm and "is-soldout" in pm.group(1))
        price_str = re.sub(r"\s+", " ", _TAG_RE.sub("", pm.group(2))).strip() if pm else ""
        if sold: price_str = ""
        price = None
        if price_str:
            m = re.search(r"[0-9,]+", price_str)
            if m:
                try: price = int(m.group(0).replace(",", ""))
                except: price = None
        items.append({"uid": f"{prefix}{pid}", "name": title, "price": price, "link": f"{base}/?pid={pid}", "shop": shop_name, "extra": "распродано" if sold else "", "prefiltered": prefiltered, "tag": tag})
    return items

def _kitiya_page(base, keyword, page, prefix, shop_name):
    kw = urllib.parse.quote(keyword.encode("euc_jp"))
    url = f"{base}/?mode=srh&sort=n&keyword={kw}"
    if page > 1: url += f"&page={page}"
    raw = _get(url)
    try: html = raw.decode("euc_jisx0213")
    except: html = raw.decode("euc_jp", "replace")
    return _kitiya_cards(html, base, prefix, shop_name)

_KI_PICKUP_RE = re.compile(r'<h3[^>]*class="ktya-sub"[^>]*>.*?ピックアップ商品.*?</h3>\s*(<ul class="c-item-list">.*?</ul>)', re.S)
def fetch_kitiya():
    raw = _get(KITIYA_URL + "/")
    try: html = raw.decode("euc_jisx0213")
    except: html = raw.decode("euc_jp", "replace")
    items, seen = [], set()
    for block in _KI_PICKUP_RE.findall(html):
        for c in _kitiya_cards(block, KITIYA_URL, "ki", KITIYA_NAME, tag="⭐ рекомендует магазин"):
            if c["uid"] in seen: continue
            seen.add(c["uid"]); items.append(c)
    return items

LIMITED_KEYWORDS = ["1091", "限定", "オリカラ", "HERO'S"]
def fetch_kitiya_limited(max_pages=3):
    items, seen = [], set()
    for kw in LIMITED_KEYWORDS:
        for page in range(1, max_pages+1):
            chunk = _kitiya_page(KITIYA_URL, kw, page, "ki", KITIYA_NAME)
            if not chunk: break
            fresh = [c for c in chunk if c["uid"] not in seen]
            if not fresh: break
            seen.update(c["uid"] for c in fresh); items.extend(fresh)
    return items

SOURCES = [("Kitiya", fetch_kitiya), ("Kitiya Limited", fetch_kitiya_limited)]
