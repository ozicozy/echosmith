# EchoSmith

**Video ses düzeltme stüdyosu** — kötü, kısık, gürültülü veya yankılı videoların sesini saniyeler içinde düzeltin. Tamamen bilgisayarınızda çalışır, internet gerektirmez.

[English](README.md) · **Türkçe**

![EchoSmith ekran görüntüsü](docs/screenshots/editor.png)

Video dosyanızı pencereye sürükleyin; küçük bir görüntü önizlemesi ve geniş bir ses dalga formu açılır. Dalga formunun bir bölümünü seçip ayarları yalnızca o bölümde deneyin, beğendiğinizde tek tuşla **aynı videonun geliştirilmiş kopyasını** (`video-enhanced.mp4`) kaydedin.

---

## İndir ve kur (3 adım)

İşletim sisteminize uygun paketi [**Releases**](https://github.com/ozicozy/echosmith/releases/latest) sayfasından indirin. Hazır paketlerde Python ve ffmpeg kurmanıza **gerek yoktur**, her şey paketin içindedir.

| Bilgisayarınız | İndireceğiniz dosya | Boyut |
|---|---|---|
| Windows 10/11 (64-bit) | `EchoSmith-1.0.0-Windows-x64.zip` | ~235 MB |
| Mac (M1/M2/M3/M4) | `EchoSmith-1.0.0-macOS-arm64.zip` | ~115 MB |
| Mac (Intel) | `EchoSmith-1.0.0-macOS-x64.zip` | ~130 MB |
| Linux (Mint 21+, Ubuntu 22.04+) | `EchoSmith-1.0.0-Linux-x64.tar.gz` | ~275 MB |

- **Windows:** Zip'i sağ tık → "Tümünü ayıkla" ile bir klasöre çıkarın (örn. `C:\EchoSmith`), `EchoSmith.exe`'ye çift tıklayın. "Windows korumalı bilgisayarınızı korudu" derse → **Ek bilgi → Yine de çalıştır**.
- **macOS:** Zip'ten çıkan `EchoSmith.app` dosyasını **Uygulamalar** klasörüne sürükleyin. İlk açılışta uygulamaya sağ tık → **Aç** → **Aç**. ("Geliştirici doğrulanamadı" uyarısı imzasız olduğu içindir.)
- **Linux:** Arşivi çıkarın, `EchoSmith` klasörüne girin, terminalde `./EchoSmith` yazın. Masaüstü kısayolu isterseniz bir kez `./install-desktop.sh` çalıştırın.

Ayrıntılı, adım adım, resimli anlatım (yeni başlayanlar için): **[docs/KURULUM.md](docs/KURULUM.md)**

> Kaynaktan çalıştırmak veya kendi paketinizi derlemek için: [README.md](README.md#run-from-source) (İngilizce) / [docs/KURULUM.md](docs/KURULUM.md#kaynaktan-çalıştırma-geliştiriciler-için).

---

## Neler yapabilir?

- **Sürükle-bırak:** MP4, MOV, MKV, WebM, AVI ve MP3/WAV/M4A/FLAC gibi ses dosyaları.
- **Geniş dalga formu:** Orijinal ses gri, işlenmiş ses yeşil. Tıkla konum değiştir, çift tıkla oynat, **Boşluk** ile oynat/duraklat.
- **Bölge seçimi:** Dalga formunda bir alanı sürükleyerek seçin. Oynatma, önizleme, spektrum ve tüm ayarlar yalnızca o bölüm için çalışır (döngü ile tekrar tekrar dinleyin). Kayıtta ayarlar **tüm sese** uygulanır; otomatik seviye (LUFS) her zaman tüm dosya için hesaplanır.
- **Seviye:** Otomatik LUFS normalizasyonu (EBU R128), kazanç, kompresör, pik limiter.
- **Gürültü ve yankı:** Arkaplan gürültüsü azaltma (ffmpeg `afftdn`), **yankı/eko azaltma** (konuşma aralarındaki kuyrukları kısar), high-pass / low-pass filtreler.
- **Ton:** Bas (120 Hz), orta (1 kHz), tiz (6 kHz) EQ.
- **Pitch:** ±12 yarım ton; videonun hızı ve süresi değişmez.
- **Format:** Örnekleme frekansı 22.05–96 kHz arası seçilebilir.
- **Analiz:** Orijinal ve işlenmiş ses için LUFS + true peak, hedef çizgili karşılaştırma çubuğu, kırpılma uyarısı, spektrum görüntüsü.
- **Ön ayarlar ve sıfırlama:** Konuşma, Müzik, Gürültülü ortam, Yankılı ortam, Hafif dokunuş; her bölümün başlığındaki `↺` ile o bölümü varsayılana döndürme.
- **Kayıt:** Video akışı yeniden kodlanmadan kopyalanır, ses AAC 256k olarak yeni parça eklenir → `xxx-enhanced.mp4` (MOV kaynağında `.mov`, ses dosyasında `.m4a`). Kaynak dosyanın üzerine asla yazılmaz.

## Nasıl kullanılır? (30 saniyelik özet)

1. Videoyu pencereye sürükleyin.
2. Dalga formunda sorunlu bir 3–5 saniyelik bölümü sürükleyerek seçin.
3. "Yankılı ortam" veya "Gürültülü ortam" ön ayarını deneyin; `Yankı eşiği`, `Miktar`, `Azaltma` gibi slider'larla oynayın. Oynat/Duraklat için **Boşluk**.
4. Bölgede ses temiz ve doğal gelince **Esc** ile seçimi kaldırın, tüm sesi bir kez dinleyin.
5. **Geliştirilmiş videoyu kaydet** → `video-enhanced.mp4`.

Daha fazlası: [docs/KURULUM.md](docs/KURULUM.md#kullanım).

---

## Nasıl çalışır?

Ses işleme tamamen [ffmpeg](https://ffmpeg.org/) filtre zinciriyle yapılır (`highpass`, `afftdn`, `agate`, `bass/equalizer/treble`, `acompressor`, `rubberband`, `volume`, `alimiter`, `aresample`, `loudnorm` ölçümü). Arayüz Python + PyQt5, grafikler NumPy ile çizilir. Normalizasyon, tüm dosyanın ölçülen yüksekliğine göre sabit kazanç olarak uygulanır; böylece **bölge önizlemesi ile nihai kayıt birebir aynı sonucu verir**.

## SSS

- **Tek dosyam var, sesi bozuk.** Hangi ayarla başlamalıyım? "Yankılı ortam" (yankı varsa) veya "Gürültülü ortam" (vınlama/tıslama varsa) ön ayarı iyi başlangıçtır.
- **Yankı azaltma konuşmanın sonlarını kısıyor.** `Yankı eşiği` değerini düşürün veya `Miktar`ı azaltın.
- **Antivirüs / SmartScreen uyarıyor.** Exe imzasız açık kaynak bir pakettir; "Yine de çalıştır" ile açabilirsiniz. İsterseniz kaynaktan kendiniz derleyebilirsiniz.
- **macOS "hasarlı, çöp kutusuna taşıyın" diyor.** Terminalde: `xattr -dr com.apple.quarantine /Applications/EchoSmith.app`
- **Videoda ses yoksa?** Uygulama "Ses akışı bulunamadı" uyarısı verir; bu tür dosyalarda yapılacak bir şey yoktur.
- **Çok uzun videolarda önizleme yavaşladı mı?** Bölge seçin; hesaplama yalnızca Seçili bölüm için yapılır.

## Yol haritası / bilinen sınırlar

- Yankı azaltma, sabit/gecikmeli eko ve orta seviye reverb'de etkilidir; konuşmayla tamamen üst üste binen yoğun reverb'de sınırlıdır.
- Uygulama imzasız ve notarize edilmemiştir (ücretli geliştirici hesapları gerektirir).
- Hazır paketlerdeki ffmpeg derlemeleri tüm codec'leri içerdiğinden paketler büyüktür (~115–275 MB); ileride daha küçük özel bir derleme düşünülebilir.
- Arayüz şu an Türkçe'dir; İngilizce çeviri katkılarına açıktır.

## Lisans

Kod: [MIT](LICENSE). Paketlerin içindeki ffmpeg/ffprobe/ffplay ikilileri ayrı programlardır ve kendi lisanslarına (GPLv3) tabidir; ayrıntılar: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
