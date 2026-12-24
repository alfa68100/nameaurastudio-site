# NameAuraStudio günlük Instagram videosu

Günde 1 video, 15 sn, 1080x1920, hesap: **nameaura.studio** (Alfa onayladı, 23 Aralık 2026). `video.py` üretir, `plan.json` sırayı tutar.

## Günlük adımlar
1. `plan.json`: bugünün tarihi (Europe/Brussels) `yayinlanan`da varsa DUR. `hazir` doluysa ilkini kullan. Boşsa `sira`nın ilk ürününü üret (aşağıda).
2. Yayınla (Claude in Chrome). Önce https://www.instagram.com/nameaura.studio/ aç ve oturumun **nameaura.studio** olduğunu doğrula ("Profili düzenle" görünür). Başka hesapsa (`__k3nan68__` kişisel) ya da oturum kapalıysa DUR, Alfa'ya yaz. Son gönderilere bak: bu video zaten varsa tekrar yayınlama.
   Sol menü "Yeni oluştur" (alt taraf) → pencere içindeki file input'a `file_upload` (3,8 MB sınırı; dosya önce /home/claude altına kopyalanır; [role=dialog] içindeki input) → kırpma simgesi → **9:16 / Orijinal** → İleri → (kapak/kes) İleri → açıklamaya `yazi` → **AI etiketi AÇIK**, Facebook paylaşımı **KAPALI** → Paylaş → "paylaşıldı" yazısını bekle → profilde göründüğünü doğrula. Sekmeyi kapat.
3. Yayınlananı `hazir`/`sira`dan çıkar, `yayinlanan`a `{id,tarih}` ekle, `hazir/<id>.mp4`ü sil, commit + `git push origin HEAD:video-kaynak`.
4. Yarının videosunu şimdiden üret, `hazir`a koy, push et ve Alfa'ya dosyayı göster.

## Yeni ürün videosu üretme
- Fotoğraflar: ürünün `fotolar` url'leri main dalındaki `data/vitrin.json`da. `istek.json`a `{"id","fotolar"}` ekle, push et; Action 1 dk içinde `foto/<id>/N.jpg` indirir, sonra pull.
- Fotoğrafların hepsine BAK. Font/ölçü/renk tablosu, tedarikçi yazılı ya da naylon üstünde çekilmiş foto kullanma. En az 3 iyi foto yoksa ürünü `sira`nın sonuna at, sıradakine geç.
- `urun/<id>.json`: `kes` = sahne başlangıçları + son kart başlangıcı (0,6'nın katları, son kart 11.4), `sahneler`: `foto, odak [x,y] (orijinal piksel), zoom [baş,son], yazi [2 kısa satır], an`. Kazıma sahnesi: `etiket, yazilan, sinir, kazima [[x0,y0,x1,y1,harf]..]` = fotodaki kazılı yazının kutuları; yazı silinip harf harf geri gelir. Açık renk kazıma `acik:1`, fırçalı metal `firca:5`, `esik`, dışarıda kalacak alan `disla`, tek harf `kazihiz:1.1`. Deri üstüne altın baskı: `sari:126` (maskeyi renkten alır) + `klon:[dx,dy]` (dokuyu yandaki temiz deriden alır), örnek `urun/4641128838.json`. Kare ürün fotosunda isim 9:16'ya sığmıyorsa o fotoyu kullanma.
- Kazıma örneği yalnız fotoda gerçekten kazılı metin varsa kullanılır.
- `python3 video.py urun/<id>.json x --kare 1.8,4,...` → `/tmp/kareler.jpg` ve `/tmp/kare1.jpg`ye bak: ürün kesik mi, yazı ürüne biniyor mu, silinen kazıma leke bırakmış mı. Sonra tam üret ve `bash kucult.sh`.
- Yazılar İngilizce, kısa, doğal. YALNIZ ilan açıklamasındaki gerçekler. Yasak: handmade, waterproof, hypoallergenic, sterling, solid gold, sahte yorum, fiyat, teslimat süresi. Renk için "gold color / silver color". Kanca her üründe farklı olsun. Tire (—) kullanma. Açıklama sonu: `Shop the link in bio: nameaurastudio.com` + 4 etiket.
- `pip install opencv-python-headless` gerekebilir; Lora fontu /usr/share/fonts/truetype/google-fonts/ altında (yoksa Google Fonts deposundan indir).

## Alfa'ya rapor
Kısa, Türkçe, "Alfa" diye hitap: ne yayınlandı, yarın hangi ürün, yazının Türkçesi. "Şunu değiştir" derse uygula. Alfa durdur derse görevi kapat. Fiyat/indirim/reklam/diğer hesaplara dokunma.
