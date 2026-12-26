#!/usr/bin/env python3
"""Gunun videosu: AYNI video Instagram + TikTok.
   python3 video/gunluk.py            -> bugunku id, dosya, yazi ve hangi platformda bittigi
   python3 video/gunluk.py --bitti ig|tt  -> o platformu bugun yayinlandi diye yazar; ikisi bitince videoyu siradan cikarir"""
import datetime, json, os, shutil, sys
from zoneinfo import ZoneInfo
K = os.path.dirname(os.path.abspath(__file__)); PL = f"{K}/plan.json"; TT = f"{K}/tiktok.json"; HEDEF = "/home/claude/gunluk"
bugun = datetime.datetime.now(ZoneInfo("Europe/Brussels")).date().isoformat()
p = json.load(open(PL)); t = json.load(open(TT))
def yaz(): json.dump(p, open(PL, "w"), indent=1, ensure_ascii=False); json.dump(t, open(TT, "w"), indent=1, ensure_ascii=False)
def cikar(h):
    p["hazir"].remove(h); f = f"{K}/{h['dosya']}"
    if os.path.exists(f): os.remove(f)
# dunden yarim kalan (yalniz bir yerde cikan) video tekrar edilmez, siradan duser
for h in [h for h in p["hazir"] if any(h.get(k) and h[k] != bugun for k in ("ig", "tt"))]: print("not: yarim kalmisti, atlandi", h["id"], file=sys.stderr); cikar(h); yaz()
b = next((h for h in p["hazir"] if bugun in (h.get("ig"), h.get("tt"))), None)
if b is None:
    if any(x["tarih"] == bugun for x in p["yayinlanan"] + t["yayinlanan"]): print("DUR: bugun zaten yayinlandi"); sys.exit()
    if not p["hazir"]: print("DUR: hazir video yok, once uret (BENIOKU)"); sys.exit(1)
    b = p["hazir"][0]
if "--bitti" in sys.argv:
    k = sys.argv[sys.argv.index("--bitti") + 1]; assert k in ("ig", "tt")
    b[k] = bugun; L = (p if k == "ig" else t)["yayinlanan"]
    if all(x["id"] != b["id"] for x in L): L.append({"id": b["id"], "tarih": bugun})
    if b.get("ig") and b.get("tt"): cikar(b)
    yaz(); print("yazildi", b["id"], k); sys.exit()
os.makedirs(HEDEF, exist_ok=True); f = f"{HEDEF}/{b['id']}.mp4"; shutil.copy(f"{K}/{b['dosya']}", f)
assert 5e5 < os.path.getsize(f) < 3.8e6, "dosya boyutu uygun degil"
print(json.dumps({"id": b["id"], "dosya": f, "yazi": b["yazi"], "instagram": bool(b.get("ig")), "tiktok": bool(b.get("tt")), "sonraki_hazir": len(p["hazir"]) - 1}, ensure_ascii=False, indent=1))
