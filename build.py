#!/usr/bin/env python3
"""Builds product pages (/p/<listing id>/), /shipping-returns/, sitemap.xml and pinterest-feed.csv.
   python3 build.py [path/to/vitrin.json]   refresh data/vitrin.json from the shop export, then build
   python3 build.py --images                also create the 1000x1500 feed images (needs network + Pillow)
Sources: products.json (category, short name, tags) + data/vitrin.json (Etsy price, stock, photos, text).
Prices are what a buyer pays on Etsy today: list price minus the shop-wide sale in data/sale.json, before local taxes."""
import csv, datetime, html, io, json, os, re, shutil, sys, urllib.request
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
SITE = "https://nameaurastudio.com"
CAT = {"n": ("Necklaces", "Apparel & Accessories > Jewelry > Necklaces"), "b": ("Bracelets", "Apparel & Accessories > Jewelry > Bracelets"),
       "r": ("Rings", "Apparel & Accessories > Jewelry > Rings"), "e": ("Earrings", "Apparel & Accessories > Jewelry > Earrings"),
       "l": ("Leather", "Apparel & Accessories > Handbags, Wallets & Cases")}
e = lambda s: html.escape(str(s), quote=True)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if args:
    v = json.load(open(args[0]))
    keep = ("listing_id", "title", "description", "fiyat", "birim", "adet", "malzeme", "islemGun")
    out = {"tarih": v["tarih"], "ilanlar": [{**{k: x[k] for k in keep}, "fotolar": x["fotolar"][:12]} for x in sorted(v["ilanlar"], key=lambda x: x["listing_id"])]}
    json.dump(out, open("data/vitrin.json", "w"), ensure_ascii=False, indent=1)
D = json.load(open("data/vitrin.json")); E = {x["listing_id"]: x for x in D["ilanlar"]}
P = json.load(open("products.json"))
S = json.load(open("data/sale.json")) if os.path.exists("data/sale.json") else {}
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
OFF = S["percent"] if S and S["start"] <= today <= S["end"] else 0
now_price = lambda x: round(x["fiyat"] * (100 - OFF) / 100 + 1e-9, 2)

SEASON = re.compile(r",\s*(Valentine'?s Day|Mother'?s Day|Father'?s Day|Christmas|Wedding)( Gift| Day Gift)?s?\s*$", re.I)
title = lambda x: SEASON.sub("", x["title"]).strip()
HEAD = re.compile(r"^\W*([A-Z][A-Z'’&\s]{3,})\W*$")
SKIP = re.compile(r"HOW TO ORDER|PROCESSING|SHIPPING|FAQ|NAMEAURA")

def sections(text):
    """[(heading|None, [('p'|'li', text)])] without ordering steps, shipping lines and the shop signature."""
    secs = [(None, [])]
    for raw in text.replace("\r", "").split("\n"):
        l = raw.strip()
        if not l or re.fullmatch(r"\W*NameAuraStudio\W*", l): continue
        m = HEAD.match(l)
        if m: secs.append((re.sub(r"\s+", " ", m[1]).strip(), [])); continue
        b = re.match(r"^[•\-–*]\s*(.+)$", l)
        secs[-1][1].append(("li", b[1]) if b else ("p", l))
    return [(h, i) for h, i in secs if i and not (h and SKIP.search(h))]

def nice(h):
    s = h.replace("’", "'").capitalize()
    return s.replace("faq", "FAQ")

def body(text):
    out = []
    for h, items in sections(text):
        if h: out.append(f"<h2>{e(nice(h))}</h2>")
        ul = []
        for k, t in items + [(None, "")]:
            if k == "li": ul.append(f"<li>{e(t)}</li>"); continue
            if ul: out.append("<ul>" + "".join(ul) + "</ul>"); ul = []
            if k: out.append(f"<p>{e(t)}</p>")
    return "\n".join(out)

def plain(text, n=900):
    first = next((i for h, i in sections(text) if h is None), [])
    why = next((i for h, i in sections(text) if h and "WHY" in h), [])
    s = " ".join(t for _, t in first)
    for _, t in why:
        s += (" " if re.search(r"[.!?]$", s) else ". ") + t
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",;") + "…"

imgid = lambda u: re.search(r"fullxfull\.(\d+)", u)[1]
feedimg = lambda i, x: f"img/pin/{i}-{imgid(x['fotolar'][0]['url'])}-c.jpg"
small = lambda u, s: u.replace("il_fullxfull", s)
def days(x):
    a, b = x["islemGun"]
    return f"{a}–{b} business days" if a and b and a != b else (f"{b or a} business days" if (a or b) else "")

# --- shared chrome taken from index.html so there is one design and one consent banner ---
I = open("index.html", encoding="utf-8").read()
cut = lambda a, b, s=I: s[s.index(a):s.index(b, s.index(a)) + len(b)]
fix = lambda s: re.sub(r'href="#', 'href="/#', re.sub(r'(src|href)="img/', r'\1="/img/', s))
fonts = '<link rel="icon" href="img/favicon.png">\n'
base = cut("<style>\n:root", "</style>")
top = cut("<style>\nheader{", "</header>")
foot = cut("<style>\nfooter{", "</footer>").replace('id="yr"', "")
ck = I[I.index('<div class="ck" id="ck"'):I.index("</body>")]
priv = lambda s: s.replace('href="/#privacy"', 'href="#privacy"')
top, foot, ck = fix(top), priv(fix(foot)), priv(fix(ck))

CSS = """<style>
.bc{font-size:14px;color:var(--mut);padding-top:20px}.bc a{color:inherit;text-decoration:none}.bc a:hover{text-decoration:underline}
.pd{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(26px,5vw,84px);padding-block:18px clamp(56px,7vw,100px);align-items:start}
.pd .main{width:100%;aspect-ratio:1;object-fit:contain;background:var(--card)}
.th{display:flex;gap:8px;margin-top:8px;overflow-x:auto;scrollbar-width:thin}
.th button{flex:0 0 76px;border:0;border-bottom:2px solid transparent;padding:0 0 4px;background:none;cursor:pointer}
.th button[aria-pressed=true]{border-color:var(--ink)}
.th img{aspect-ratio:1;object-fit:cover;width:100%}
.pd h1{font-size:clamp(26px,2.7vw,38px);line-height:1.18;margin:0 0 14px}
.price{font-size:25px;margin:0}.price s{font-size:18px;color:var(--mut);margin-left:8px}
.pn{font-size:14px;color:var(--mut);margin:4px 0 20px}
.pd .btn{width:100%}
.facts{list-style:none;margin:24px 0 0;padding:0;font-size:15.5px;border-top:1px solid var(--line)}
.facts li{padding:11px 0;border-bottom:1px solid var(--line)}
.desc{margin-top:28px}.desc h2,.txt h2{font-size:23px;margin:32px 0 8px}
.desc ul,.txt ul{margin:0;padding-left:18px}.desc li,.txt li{margin-bottom:6px}.desc p,.txt p{margin:0 0 12px}
.txt{max-width:760px;padding-block:20px clamp(56px,7vw,100px)}.txt h1{font-size:clamp(32px,4vw,50px);line-height:1.1;margin:0 0 18px}
.rel{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:30px 18px;margin-top:26px}
.rel a{text-decoration:none;font:400 18px/1.3 Marcellus,serif}
.rel img{aspect-ratio:4/5;object-fit:cover;width:100%;margin-bottom:12px}
.buy{display:none}
@media(max-width:820px){.pd{grid-template-columns:minmax(0,1fr);padding-top:12px}.pd .main{width:calc(100% + 2*max(4vw,20px));max-width:none;margin:0 calc(-1*max(4vw,20px))}.th button{flex-basis:62px}.rel{grid-template-columns:repeat(2,minmax(0,1fr))}
.buy{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:1px solid var(--line);padding:10px 16px;gap:14px;align-items:center}.buy b{font:400 20px Marcellus,serif}.buy .btn{flex:1;min-height:50px;padding:0 12px}footer{padding-bottom:110px}}
</style>"""

def page(path, ttl, desc, main, extra="", ogimg=SITE + "/img/og.jpg", ogtype="website"):
    os.makedirs(path, exist_ok=True)
    open(f"{path}/index.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(ttl)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}/">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="NameAuraStudio">
<meta property="og:title" content="{e(ttl)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{path}/">
<meta property="og:image" content="{e(ogimg)}">
{extra}<meta name="theme-color" content="#0e2b23">
{fix(fonts)}{base}
{CSS}
</head>
<body>
{top}
{main}
{foot}
{ck}</body>
</html>
""")

if os.path.isdir("p"): shutil.rmtree("p")
rows, urls, warn = [], [SITE + "/", SITE + "/shipping-returns/"], []
for p in P:
    x = E.get(p["id"])
    if not x or not x["fiyat"] or not x["fotolar"]: warn.append(f"skipped {p['id']}: no Etsy data"); continue
    i, t, (cn, gcat) = p["id"], title(x), CAT[p["c"]]
    url, etsy = f"{SITE}/p/{i}/", f"https://www.etsy.com/listing/{i}"
    stock, price, img = x["adet"] and x["adet"] > 0, f"{now_price(x):.2f}", f"{SITE}/{feedimg(i, x)}"
    text = plain(x["description"]); F = x["fotolar"]
    ld = {"@context": "https://schema.org", "@type": "Product", "name": t, "sku": str(i), "description": text, "image": [f["url"] for f in F[:6]],
          "brand": {"@type": "Brand", "name": "NameAuraStudio"}, "category": cn,
          "offers": {"@type": "Offer", "url": url, "price": price, "priceCurrency": x["birim"], "itemCondition": "https://schema.org/NewCondition",
                     "availability": "https://schema.org/" + ("InStock" if stock else "OutOfStock")}}
    extra = (f'<meta property="product:price:amount" content="{price}">\n<meta property="product:price:currency" content="{x["birim"]}">\n'
             f'<meta property="og:availability" content="{"instock" if stock else "out of stock"}">\n'
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>\n')
    th = "".join(f'<button type="button" aria-pressed="{"true" if n == 0 else "false"}" aria-label="Photo {n+1}" data-full="{e(small(f["url"], "il_1588xN"))}"><img src="{e(small(f["url"], "il_340x270"))}" alt="" loading="lazy"></button>' for n, f in enumerate(F))
    same = [q for q in P if q["c"] == p["c"] and q["id"] != i and q["id"] in E]
    k = [q["id"] for q in P].index(i)
    rel = (sorted(same, key=lambda q: (-len(set(q["g"].split()) & set(p["g"].split())), ([z["id"] for z in P].index(q["id"]) - k) % len(P))))[:4]
    d = days(x)
    main = f"""<main class="w">
<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/#shop-{p['c']}">{cn}</a> / {e(p['t'])}</nav>
<div class="pd">
<div><img class="main" id="mi" src="{e(small(F[0]['url'], 'il_1588xN'))}" alt="{e(F[0]['alt'] or t)}">
<div class="th" id="th">{th}</div></div>
<div><h1>{e(t)}</h1>
<p class="price" id="pr" data-s="{price}" data-l="{f'{x["fiyat"]:.2f}' if OFF else ''}">€{price}{f' <s>€{x["fiyat"]:.2f}</s>' if OFF else ""}</p>
<p class="pn">{'Current Etsy sale price' if OFF else 'Etsy price'} for the lowest-priced option, <span id="tx">before local taxes</span>. Etsy shows the final price for your options and country.</p>
<a class="btn" href="{etsy}">{"Personalize & order on Etsy" if stock else "See it on Etsy"}</a>
<p class="pn" style="margin:12px 0 0"><b>Sold by NameAuraStudio.</b> Checkout opens in our own Etsy shop. We are the seller, not an affiliate.</p>
<ul class="facts">
<li><b>{"In stock" if stock else "Out of stock"}</b>{", made to order" if stock else ""}</li>
{f"<li>Ready to ship in {d}</li>" if d else ""}
<li>Secure checkout on Etsy</li>
<li><a href="/shipping-returns/">Shipping, returns & contact</a></li>
</ul>
<div class="desc">
{body(x['description'])}
</div></div></div>
<section style="padding-bottom:clamp(44px,6vw,84px)"><h2>You may also like</h2><div class="rel">{"".join(f'<a href="/p/{q["id"]}/"><img src="/{q["img"]}" alt="" loading="lazy">{e(q["t"])}</a>' for q in rel)}</div></section>
</main>
<div class="buy"><b id="pb">€{price}</b><a class="btn" href="{etsy}">Personalize on Etsy</a></div>
<script>
if(NAV){{const g=i=>document.getElementById(i),p=g("pr"),v=NAP(p.dataset.s,p.dataset.l);p.innerHTML="€"+v[0]+(v[1]?" <s>€"+v[1]+"</s>":"");g("pb").textContent="€"+v[0];g("tx").textContent="VAT included"}}
document.getElementById("th").addEventListener("click",ev=>{{const b=ev.target.closest("button");if(!b)return;document.getElementById("mi").src=b.dataset.full;document.querySelectorAll("#th button").forEach(x=>x.setAttribute("aria-pressed",x===b))}});
</script>"""
    page(f"p/{i}", f"{t} | NameAuraStudio", text[:155].rsplit(" ", 1)[0] + "…", main, extra, F[0]["url"], "product")
    urls.append(url)
    rows.append({"id": i, "title": t, "description": text, "link": url, "image_link": img,
                 "additional_image_link": ",".join(f["url"] for f in F[1:6]), "price": f"{price} {x['birim']}",
                 "availability": "in stock" if stock else "out of stock", "condition": "new", "brand": "NameAuraStudio",
                 "google_product_category": gcat if p["c"] != "l" else gcat + (" > Handbags" if re.search(r"\bbag\b", p["t"], re.I) else " > Wallets & Money Clips"), "product_type": f"Personalized Gifts > {cn}"})

json.dump({str(x["listing_id"]): [f"{now_price(x):.2f}", f'{x["fiyat"]:.2f}' if OFF else ""] for x in E.values() if x["fiyat"]}, open("data/prices.json", "w"))
page("shipping-returns", "Shipping, Returns & Contact | NameAuraStudio", "How NameAuraStudio orders are made, shipped and supported, and how to reach us.", """<main class="w"><nav class="bc"><a href="/">Home</a> / Shipping, returns & contact</nav><div class="txt">
<h1>Shipping, returns & contact</h1>
<h2>Orders and payment</h2>
<p>You choose your options and personalization on our <a href="https://www.etsy.com/shop/NameAuraStudio">Etsy shop</a> and pay through Etsy's secure checkout. NameAuraStudio is the seller of every piece shown on this website: we set the prices, handle the orders and answer your questions. We are not an affiliate, we earn no commission and we don't list other sellers' products.</p>
<h2>Production and shipping</h2>
<ul><li>Every piece is made to order. The time we need before shipping is shown on each product page.</li>
<li>Our production partners make your piece and ship it directly to you, usually from China.</li>
<li>Etsy shows the shipping cost and an estimated delivery date for your address before you pay.</li>
<li>You receive tracking information through Etsy once your parcel ships.</li></ul>
<h2>Returns and exchanges</h2>
<p>Each piece is personalized for you, so we don't accept returns or exchanges. Please check spelling, capitals, dates and size before ordering.</p>
<h2>If something is wrong with your order</h2>
<p>If your order arrives damaged, isn't what you ordered or doesn't arrive, message us on Etsy with your order number and, if possible, a photo. Eligible orders are also covered by Etsy's Purchase Protection Program for Buyers. Your legal consumer rights always apply.</p>
<h2>Contact</h2>
<p>NameAuraStudio, Antwerp, Belgium. The fastest way to reach us is the “Contact shop owner” button on our <a href="https://www.etsy.com/shop/NameAuraStudio">Etsy shop</a>.</p>
</div></main>""")

with open("pinterest-feed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n")

if "--images" in sys.argv:
    from PIL import Image, ImageOps
    os.makedirs("img/pin", exist_ok=True); want = set()
    for p in P:
        x = E.get(p["id"])
        if not x or not x["fotolar"]: continue
        out = feedimg(p["id"], x); want.add(os.path.basename(out))
        if os.path.exists(out): continue
        req = urllib.request.Request(x["fotolar"][0]["url"], headers={"User-Agent": "Mozilla/5.0"})
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read()))).convert("RGB")
        # whole photo stays visible; the rest of the 2:3 frame is the brand cream
        bg = Image.new("RGB", (1000, 1500), "#fbf0ea")
        fg = ImageOps.contain(im, (1000, 1500), Image.LANCZOS)
        bg.paste(fg, ((1000 - fg.width) // 2, (1500 - fg.height) // 2)); bg.save(out, quality=88)
    # square card photo for listings added by sync.py
    for p in P:
        x = E.get(p["id"])
        if not x or not x["fotolar"] or os.path.exists(p["img"]): continue
        req = urllib.request.Request(small(x["fotolar"][0]["url"], "il_1588xN"), headers={"User-Agent": "Mozilla/5.0"})
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read()))).convert("RGB")
        ImageOps.fit(im, (496, 496), Image.LANCZOS).save(p["img"], quality=86)
    for f in os.listdir("img/pin"):
        if f not in want: os.remove("img/pin/" + f)
print(len(rows), "products; sale", OFF, "%;", len(set(E) - {p["id"] for p in P}), "Etsy listings missing from products.json;", *warn)
