# -*- coding: utf-8 -*-
"""Фильтр Kitiya: только блесна и воблеры"""
import re

# японские названия приманок
LURE_KW = [
    "スプーン", "スプーン", "スリム", "シャース", "ノア", "モカ", "キビパニ", "パニクラ",
    "ミノー", "ミノウ", "プラグ", "クランク", "シャッド", "バイブ", "バイブレーション",
    "ワウ", "ディープ", "シャッド", "ジョイント", "リップ", "シンキング", "フローティング",
    "リップレス", "トップ", "ポッパー", "ペンシル", "ジグ", "スプーン"
]
# английские/русские дубли
LURE_KW += ["spoon", "Spoon", "crank", "Crank", "minnow", "Minnow", "vibe", "Vibe", "plug", "Plug"]

PAT = re.compile("|".join(map(re.escape, LURE_KW)), re.I)

def is_wanted(item):
    # item is dict with name/title
    name = item.get("name") or item.get("title") or ""
    return bool(PAT.search(name))
