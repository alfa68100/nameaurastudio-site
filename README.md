# nameaurastudio.com

Showcase website for the NameAuraStudio Etsy shop (personalized jewelry and leather gifts). Every product links to its Etsy listing.

- `index.html` – the page (design)
- `products.json` – one record per product: Etsy listing id, category, short name, gift tags, image, `new` flag, full Etsy title
- `img/` – product photos (496×496) and page photos

- `data/vitrin.json` – Etsy price, stock, photos and text (from the shop export, Listra `ajan/vitrin/son.json`)
- `data/sale.json` – current shop-wide Etsy sale (percent, start, end); site and feed show the price after this sale
- `build.py` – builds `p/<listing id>/`, `shipping-returns/`, `sitemap.xml`, `pinterest-feed.csv` and `img/pin/` (never edit those by hand)

To refresh: `python3 sync.py <son.json>` (compares with Etsy, updates products.json, runs build.py), commit, push. No browser needed. The GitHub Action then makes the feed images. Pinterest reads https://nameaurastudio.com/pinterest-feed.csv daily; prices must be refreshed at least weekly.

Hosted on GitHub Pages with the custom domain in `CNAME`. Product data is kept in sync with the Etsy shop weekly.
