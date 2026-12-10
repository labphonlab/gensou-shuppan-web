#!/usr/bin/env python3
"""公開前の点検。python3 tools/check.py

1. サイト内リンクの切れ（href・src が指すファイルがあるか）
2. 掲載物と正本の食い違い（data/catalog.json と goon-press works.yaml・series.yaml）
3. 旧屋号・旧窓口の残り（言叢出版・語音研究所・goonresearch.jp・info@ アドレス）

正本が手元にない環境（CI など）では 2 を飛ばす。食い違いは警告で、直すのは人が判断する。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
WORKS = Path.home() / "Projects/business/goon-press/data/works.yaml"
SERIES = Path.home() / "Projects/books/_shared/series/onseigaku-library/series.yaml"
LEGACY = re.compile(r"言叢|GENSOU SHUPPAN|語音研究所|goonresearch\.jp|info@goonresearch|go\.on\.research|Go-on Research")

problems = 0


def warn(msg: str) -> None:
    global problems
    problems += 1
    print("!!", msg)


def check_links() -> None:
    for page in ROOT.glob("**/*.html"):
        if "src" in page.relative_to(ROOT).parts:
            continue
        text = page.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:href|src)="([^"]+)"', text):
            url = m.group(1)
            if url.startswith(("http:", "https:", "mailto:", "#", "data:")):
                continue
            path = unquote(urlparse(url).path)
            if page.name == "404.html" and path.startswith("/gensou-shuppan-web/"):
                target = ROOT / path[len("/gensou-shuppan-web/"):]
            else:
                target = (page.parent / path).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                warn(f"{page.relative_to(ROOT)}: リンク切れ {url}")
        if LEGACY.search(text.replace("旧称「語音研究所」", "")):  # 引き継ぎの告知だけは残す
            warn(f"{page.relative_to(ROOT)}: 旧屋号・旧窓口の表記が残っている")


def check_catalog() -> None:
    if not (WORKS.exists() and SERIES.exists()):
        print("-- 正本が見つからないので掲載物の突き合わせを飛ばす")
        return
    import yaml  # 正本の点検にだけ使う
    cat = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
    works = {w["id"]: w for w in yaml.safe_load(WORKS.read_text(encoding="utf-8"))["works"]}
    vols = {v["vol"]: v for v in yaml.safe_load(SERIES.read_text(encoding="utf-8"))["volumes"]}
    listed = set()
    for b in cat["books"]:
        listed.add(b["vol"])
        v = vols.get(b["vol"])
        if not v:
            warn(f"第{b['vol']}巻が series.yaml にない")
            continue
        if v["title"] != b["title"]:
            warn(f"第{b['vol']}巻の書名が series.yaml と違う：{b['title']} / {v['title']}")
        if v["status"] != "published":
            warn(f"第{b['vol']}巻を刊行済として載せているが、series.yaml では {v['status']}")
        w = works.get(b["works_id"])
        if w and w.get("stage") != "published":
            warn(f"第{b['vol']}巻：works.yaml の段階は {w.get('stage')}")
        if w and w.get("subtitle") and w["subtitle"] != b["subtitle"]:
            warn(f"第{b['vol']}巻の副題が works.yaml と違う：{b['subtitle']} / {w['subtitle']}")
        asin = ((w or {}).get("kdp", {}).get("ebook", {}) or {}).get("asin")
        if asin and asin not in b["store"]["url"]:
            print(f"-- 第{b['vol']}巻：works.yaml の ASIN {asin} があるのに、販売先が {b['store']['url'][:40]}…")
    for n, v in vols.items():
        if v["status"] == "published" and n not in listed:
            warn(f"series.yaml で刊行済の第{n}巻（{v['title']}）がサイトに載っていない")
    up = {u["vol"]: u["title"] for u in cat["upcoming"]}
    for n, t in up.items():
        if n in vols and vols[n]["title"] != t:
            warn(f"続刊 第{n}巻の書名が series.yaml と違う：{t} / {vols[n]['title']}")


if __name__ == "__main__":
    check_links()
    check_catalog()
    print("OK" if not problems else f"{problems} 件")
    sys.exit(1 if problems else 0)
