# NameAuraStudio günlük TikTok videosu
Hesap **@nameaurastudio** (Alfa 25 Aralık 2026'da onayladı). Günde 1 video: Instagram'da çıkan videonun aynısı, aynı yazı.
**Özel video:** `tiktok.json` içindeki `ozel` listesi (Alfa'nın onayladığı, yalnız TikTok için yapılan videolar) sırada öne geçer; betik çıktısında `"ozel": true` yazar. Instagram'da çıkmamış olması normaldir, olduğu gibi yayınla.
1. `git pull` (tam geçmiş gerekli, `--depth` kullanma), sonra `python3 video/tiktok.py`. "DUR" derse dur; sebebi Alfa'ya kısaca yaz.
2. Claude in Chrome: https://www.tiktok.com/tiktokstudio/content aç. Hesap nameaurastudio değilse ya da oturum kapalıysa DUR, Alfa'ya yaz (şifre girme). Bu yazı listede zaten varsa tekrar yükleme, 5'e geç.
3. https://www.tiktok.com/tiktokstudio/upload → file input'a `file_upload` (dosya /home/claude/tiktok altında) → "Yüklendi" yazısını bekle. Açıklamadaki dosya adını sil, `yazi`yı yapıştır (sonuna bir boşluk).
4. Daha fazla göster → **AI ile oluşturulmuş içerik AÇIK** (çıkan pencerede "Aç") → **Gönderi içeriğini açıklayın AÇIK + "Markanız"** (Markalı içerik değil). Herkes, Şimdi. İçerik kontrolü "Sorun tespit edilmedi" desin; sorun varsa DUR, Alfa'ya yaz. Ekran görüntüsüyle kontrol et → Paylaş → Gönderiler listesinde göründüğünü doğrula ("İçerik inceleniyor" normaldir). Bir önceki videonun "Herkes" olduğuna ve izlenmesine de bak.
5. `python3 video/tiktok.py --bitti <id>`, commit, `git push origin HEAD:video-kaynak`. Açtığın sekmeyi kapat.
Dokunma: "Gönderiyi tanıt"/reklam, mesajlar, yorumlar, takip, profil ayarları. CAPTCHA çıkarsa çözme, Alfa'ya yaz.
Rapor: kısa Türkçe, "Alfa": hangi ürün çıktı, yazının Türkçesi, önceki videonun izlenmesi.
