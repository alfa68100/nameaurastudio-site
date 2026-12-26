#!/usr/bin/env python3
"""Sıradaki TikTok videosunu hazırlar. Instagram'da yayınlanmış ama TikTok'ta olmayan ilk ürünü seçer.
   python3 video/tiktok.py             -> <klasor>/<id>.mp4 ve yazıyı basar
   python3 video/tiktok.py --bitti ID  -> tiktok.json'a bugünün tarihiyle yazar"""
import datetime, json, os, subprocess, sys
from zoneinfo import ZoneInfo
K = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(K, "tiktok.json"); HEDEF = "/home/claude/tiktok"
bugun = datetime.datetime.now(ZoneInfo("Europe/Brussels")).date().isoformat()
git = lambda *a: subprocess.run(["git", "-C", K, *a], capture_output=True, check=True).stdout
t = json.load(open(D))
if "--bitti" in sys.argv:
    i = int(sys.argv[sys.argv.index("--bitti") + 1])
    if all(x["id"] != i for x in t["yayinlanan"]): t["yayinlanan"].append({"id": i, "tarih": bugun})
    json.dump(t, open(D, "w"), indent=1, ensure_ascii=False); print("yazıldı", i); sys.exit()
if any(x["tarih"] == bugun for x in t["yayinlanan"]): print("DUR: bugün TikTok'ta zaten yayınlandı"); sys.exit()
var = {x["id"] for x in t["yayinlanan"]}
ozel = [x for x in t.get("ozel", []) if x["id"] not in var]  # Alfa'nin onayladigi, yalniz TikTok'a ozel videolar once
if ozel:
    x = ozel[0]; os.makedirs(HEDEF, exist_ok=True); v = open(f"{K}/tiktok-ozel/{x['id']}.mp4", "rb").read(); open(f"{HEDEF}/{x['id']}.mp4", "wb").write(v)
    print(json.dumps({"id": x["id"], "dosya": f"{HEDEF}/{x['id']}.mp4", "boyut": len(v), "yazi": x["yazi"], "ozel": True}, ensure_ascii=False, indent=1)); sys.exit()
sira = [x["id"] for x in json.load(open(os.path.join(K, "plan.json")))["yayinlanan"] if x["id"] not in var]
if not sira: print("DUR: Instagram'da çıkmış, TikTok'ta olmayan video yok"); sys.exit()
i = sira[0]; os.makedirs(HEDEF, exist_ok=True); yol = f"video/hazir/{i}.mp4"; video = yazi = None
for c in git("log", "--format=%H", "--", "hazir", "plan.json").decode().split():
    if video is None:
        r = subprocess.run(["git", "-C", K, "show", f"{c}:{yol}"], capture_output=True)
        if r.returncode == 0: video = r.stdout
    if yazi is None:
        r = subprocess.run(["git", "-C", K, "show", f"{c}:video/plan.json"], capture_output=True)
        if r.returncode == 0: yazi = next((h["yazi"] for h in json.loads(r.stdout).get("hazir", []) if h["id"] == i), None)
    if video and yazi: break
if not (video and yazi): print(f"DUR: {i} için video ya da yazı git geçmişinde yok"); sys.exit(1)
open(f"{HEDEF}/{i}.mp4", "wb").write(video)
print(json.dumps({"id": i, "dosya": f"{HEDEF}/{i}.mp4", "boyut": len(video), "yazi": yazi, "kalan": len(sira)}, ensure_ascii=False, indent=1))
