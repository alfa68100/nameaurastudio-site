#!/usr/bin/env python3
"""Brings products.json in line with the Etsy shop export, then runs build.py.
   python3 sync.py <son.json>          (Listra: node scripts/ajan-istek.js vitrin -> ajan/vitrin/son.json)
   python3 sync.py <son.json> --dry    only report, write nothing
Removes sold-out/removed listings, updates Etsy titles, adds new listings, clears "new" after 30 days.
Refuses to run on an empty, old or suspiciously short export."""
import datetime, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
CATS = [("e", r"earrings?|studs?"), ("b", r"bracelets?|bangle|cuff(?!link)"), ("l", r"leather|wallet|card holder|purse|pouch|bag|passport"),
        ("n", r"necklaces?|pendant|locket|dog tag"), ("r", r"rings?")]
TAGS = [("her", r"\bher\b|women|girlfriend|wife"), ("him", r"\bhim\b|\bmen\b|\bdad\b|husband|father"), ("mom", r"\bmom\b|mother|mama|grandma"),
        ("kids", r"baby|kids?\b|child"), ("memory", r"memorial|\burn\b|keepsake|ashes|photo|picture"), ("couple", r"couples?|matching")]

def category(t):
    if re.search(r"cufflink", t, re.I): return None
    head = t.split(",")[0]
    for text in (head, t):
        for c, rx in CATS:
            if re.search(rf"\b(?:{rx})\b", text, re.I): return c
    return None

def short(t):
    s = re.split(r",| for | with ", t)[0].strip()
    s = re.sub(r"^(Personalized|Custom)\s+", "", s) if len(s) > 40 else s
    return s if len(s) <= 40 else s[:40].rsplit(" ", 1)[0]

def plan(products, export, today):
    L = {x["listing_id"]: x for x in export["ilanlar"]}
    r = {"added": [], "removed": [], "retitled": [], "check": []}
    if (today - datetime.date.fromisoformat(export["tarih"][:10])).days > 2: raise SystemExit("STOP: export is older than 2 days")
    if not L or len(L) < 0.7 * len(products): raise SystemExit(f"STOP: export has {len(L)} listings, site has {len(products)}")
    out = []
    for p in products:
        x = L.get(p["id"])
        if not x: r["removed"].append((p["id"], p["t"])); continue
        p = dict(p)
        if p.get("etsy") != x["title"]:
            if p.get("etsy"): r["retitled"].append((p["id"], p["etsy"], x["title"]))
            p["etsy"] = x["title"]
        if p.get("new"):
            p.setdefault("since", today.isoformat())
            if (today - datetime.date.fromisoformat(p["since"])).days > 30: p["new"] = False; p.pop("since")
        out.append(p)
    have = {p["id"] for p in products}
    for i, x in L.items():
        if i in have: continue
        c = category(x["title"])
        if not c or not x["fotolar"] or not x["fiyat"]: r["check"].append((i, x["title"], "no category/photo/price, not added")); continue
        g = " ".join(k for k, rx in TAGS if re.search(rx, x["title"], re.I)) or "her"
        out.append({"id": i, "c": c, "t": short(x["title"]), "g": g, "img": f"img/{i}.jpg", "new": True, "etsy": x["title"], "since": today.isoformat()})
        r["added"].append((i, short(x["title"]), c, g))
    return out, r

if __name__ == "__main__":
    src = os.path.abspath(next(a for a in sys.argv[1:] if not a.startswith("--"))); dry = "--dry" in sys.argv
    os.chdir(ROOT)
    products = json.load(open("products.json")); export = json.load(open(src))
    out, r = plan(products, export, datetime.date.today())
    ids = {p["id"] for p in out}; page = open("index.html", encoding="utf-8").read()
    for i in {int(i) for i in re.findall(r"\b4\d{9}\b", page)} - ids: r["check"].append((i, "", "featured in index.html but no longer on Etsy, replace it"))
    if not dry:
        open("products.json", "w", encoding="utf-8").write("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in out) + "\n]\n")
        subprocess.run([sys.executable, "build.py", src], check=True)
    for k, v in r.items():
        print(f"{k}: {len(v)}")
        for row in v: print("  ", *row, sep=" | ")
    print("total:", len(out), "(dry run, nothing written)" if dry else "")
