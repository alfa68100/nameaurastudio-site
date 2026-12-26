#!/usr/bin/env python3
"""Gunun videosu: Instagram ve TikTok gorevleri AYNI videoyu buradan alir.
   python3 video/gunluk.py ig|tt               -> dosya + yazi, ya da DUR
   python3 video/gunluk.py ig|tt --bitti [id]  -> bugun yayinlandi diye yazar (ig yalniz plan.json, tt yalniz tiktok.json degistirir, cakisma olmaz)
   python3 video/gunluk.py --temizle           -> onceki gunlerde cikan videolari 'hazir'dan siler (Instagram gorevi yapar)"""
import datetime, json, os, shutil, sys
from zoneinfo import ZoneInfo
K = os.path.dirname(os.path.abspath(__file__)); PL = f"{K}/plan.json"; TT = f"{K}/tiktok.json"; HEDEF = "/home/claude/gunluk"
bugun = datetime.datetime.now(ZoneInfo("Europe/Brussels")).date().isoformat()
p = json.load(open(PL)); t = json.load(open(TT)); Y = {"ig": p["yayinlanan"], "tt": t["yayinlanan"]}
def yaz(d, f): json.dump(d, open(f, "w"), indent=1, ensure_ascii=False)
if "--temizle" in sys.argv:
    eski = {x["id"] for L in Y.values() for x in L if x["tarih"] < bugun} - {x["id"] for L in Y.values() for x in L if x["tarih"] == bugun}
    for h in [h for h in p["hazir"] if h["id"] in eski]:
        p["hazir"].remove(h); f = f"{K}/{h['dosya']}"; os.path.exists(f) and os.remove(f); print("silindi", h["id"])
    yaz(p, PL); print("hazir kalan:", len(p["hazir"])); sys.exit()
k = sys.argv[1]; diger = "tt" if k == "ig" else "ig"
if any(x["tarih"] == bugun for x in Y[k]): print(f"DUR: bugun burada ({k}) zaten yayinlandi"); sys.exit()
obur = next((x["id"] for x in Y[diger] if x["tarih"] == bugun), None)   # digerinde bugun cikan video neyse o
cikan = {x["id"] for L in Y.values() for x in L}
b = next((h for h in p["hazir"] if (h["id"] == obur if obur else h["id"] not in cikan)), None)
if b is None: print("DUR: hazir video yok", "(digerinde cikan: %s)" % obur if obur else "", "- BENIOKU'ya gore uret"); sys.exit(1)
if "--bitti" in sys.argv:
    v = sys.argv[sys.argv.index("--bitti") + 1:]; assert not v or int(v[0]) == b["id"], "id bugunun videosu degil"
    Y[k].append({"id": b["id"], "tarih": bugun}); yaz(*((p, PL) if k == "ig" else (t, TT))); print("yazildi", k, b["id"]); sys.exit()
os.makedirs(HEDEF, exist_ok=True); f = f"{HEDEF}/{b['id']}.mp4"; shutil.copy(f"{K}/{b['dosya']}", f)
assert 5e5 < os.path.getsize(f) < 3.8e6, "dosya boyutu uygun degil"
print(json.dumps({"id": b["id"], "dosya": f, "yazi": b["yazi"], "digerinde_cikti": bool(obur)}, ensure_ascii=False, indent=1))
