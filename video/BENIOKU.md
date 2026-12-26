# NameAuraStudio günlük video: Instagram + TikTok, AYNI video, sabah 09:00
Alfa 26 Aralık 2026'da kararlaştırdı: günde 1 video, iki yerde aynısı, hepsi sinematik tarzda. İki ayrı görev var: Instagram 08:52 (**nameaura.studio**, bu dosya), TikTok 09:04 (**@nameaurastudio**, TIKTOK.md). `sinema.py` üretir, `gunluk.py` ikisine de aynı videoyu verir (json dosyalarını elle yayınlandı diye düzenleme).

## Günlük adımlar (Instagram görevi)
1. `git pull`, `python3 video/gunluk.py --temizle`, sonra `python3 video/gunluk.py ig`. "DUR: ... zaten yayınlandı" derse yayınlama, 4'e geç.
2. Hemen yayınla, video üretimiyle vakit kaybetme (09:04'te TikTok görevi aynı Chrome'u kullanacak). Claude in Chrome: https://www.instagram.com/nameaura.studio/ aç, oturumun nameaura.studio olduğunu doğrula ("Profili düzenle" görünür); `__k3nan68__` ya da kapalıysa DUR, Alfa'ya yaz. Bu video zaten varsa tekrar yayınlama. "Yeni oluştur" → pencere ([role=dialog]) içindeki file input'a `file_upload` (3,8 MB sınırı) → kırpma simgesi → **9:16 / Orijinal** → İleri → İleri → açıklamaya `yazi` → **AI etiketi AÇIK**, Facebook paylaşımı **KAPALI** → Paylaş → "paylaşıldı" → profilde gör. Sekmeyi kapat.
3. `python3 video/gunluk.py ig --bitti`, commit, `git pull --rebase`, `git push origin HEAD:video-kaynak`.
4. Yayınlanmamış hazır video 3'ten azsa `sira`nın ilk ürününden yenisini üret (aşağıda), `hazir`ın SONUNA ekle, push et, Alfa'ya dosyayı göster.

## Yeni ürün videosu üretme
- Fotoğraflar: ürünün `fotolar` url'leri main dalındaki `data/vitrin.json`da. `istek.json`a `{"id","fotolar"}` ekle, push et; Action 1 dk içinde `foto/<id>/N.jpg` indirir, sonra pull.
- Fotoğrafların hepsine BAK. Font/ölçü/renk tablosu, tedarikçi yazılı ya da naylon üstünde çekilmiş foto kullanma. En az 3 iyi foto yoksa ürünü `sira`nın sonuna at, sıradakine geç.
- **Yalnız `sinema.py` kullan** (`video.py` eski 15 sn tarzı; sadece yardımcı kod olarak durur). Örnekler: `urun/4648490852.json` (kolye), `4597315398.json` (kazıma), `4641128838.json` (deri baskı).
- `urun/<id>.json`: `kes` = sahne başlangıçları + bitiş (toplam 8-9 sn, 4-5 sahne; ilk sahne 1,6-2,9 sn), `metal` altin|gumus|iki|yok (gezen ışık yalnız metale düşsün; tene/taşa düşüyorsa `renk0` 19-20 yap), `ton` müzik perdesi (-3..3, her videoda farklı), `cin` çan sesi anı. Sahne: `foto` numarası, `odak [x,y]` ve isteğe bağlı `odak2` (kamera oraya kayar) orijinal piksel, `zoom [baş,son]`, `pan` (derinlik kayması ±20-28), `r` ürünün yarıçapı, `bulanik` 0-1 kenar bulanıklığı, `yazi` = 1-2 satır `[metin, gecikme]`, `temizle [[x0,y0,x1,y1]]` yazının arkasında kalan kazımayı siler.
- Kazıma/baskı canlanması (en iyi kanca, yalnız fotoda gerçekten yazı varsa): `kazima [[x0,y0,x1,y1,harf]..]`, `esik`, `kazisure`; açık renk `acik:1`, fırçalı metal `firca:5`, deri `sari:126` + `klon` + `disla` + `kivilcim:0`.
- **İLK KARE her şeydir** (TikTok'ta ortalama izlenme 1,5 sn idi): ürün çok yakın, yazı 0. saniyede ekranda ve izleyiciye kişiselleştirmeyi soran 3-6 kelime ("Your name here." / "What would you write on hers?"). Son sahnede tam ürün + sınır bilgisi.
- `python3 sinema.py urun/<id>.json x --kare 0,.8,1.6,...` → `/tmp/kareler.jpg`ye BAK: isim/ürün kenardan kesik mi, yazı ürüne biniyor mu, tende ışık lekesi var mı, silinen yazı leke bırakmış mı. Sonra `python3 sinema.py urun/<id>.json hazir/<id>.mp4` (3,8 MB altı olmalı) ve `plan.json` `hazir`a `{id,dosya,yazi}` ekle, `sira`dan çıkar.
- Yazılar İngilizce, kısa, doğal. YALNIZ ilan açıklamasındaki gerçekler. Yasak: handmade, waterproof, hypoallergenic, sterling, solid gold, sahte yorum, fiyat, teslimat süresi. Renk için "gold color / silver color". Kanca her üründe farklı olsun; aynı tip ürün iki gün arka arkaya gelmesin. Tire (—) kullanma. Açıklama sonu: `Shop the link in bio: nameaurastudio.com` + 4 etiket.
- `pip install opencv-python-headless` gerekebilir; Lora fontu /usr/share/fonts/truetype/google-fonts/ altında (yoksa Google Fonts deposundan indir).

## Alfa'ya rapor
Kısa, Türkçe, "Alfa" diye hitap: ne yayınlandı, yarın hangi ürün, yazının Türkçesi. "Şunu değiştir" derse uygula. Alfa durdur derse görevi kapat. Fiyat/indirim/reklam/diğer hesaplara dokunma.
