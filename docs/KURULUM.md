# EchoSmith Kurulum Rehberi (Yeni Başlayanlar İçin)

Bu rehber hiç terminal, Python veya ffmpeg bilmeyen birinin EchoSmith'i bilgisayarına kurup kullanabilmesi için yazıldı. Her adımı sırayla uygulamanız yeterli. Toplam süre: **5 dakika**.

> **Kısa yol:** Bilgisayarınız için hazır paketi indirip açmanız yeterli; ekstra hiçbir program kurmanız gerekmez. Paketler [GitHub Releases](https://github.com/ozicozy/echosmith/releases/latest) sayfasındadır.

---

## İçindekiler

1. [Hangi dosyayı indireceğim?](#1-hangi-dosyayı-indireceğim)
2. [Windows'a kurulum](#2-windowsa-kurulum)
3. [macOS'a kurulum](#3-macosa-kurulum)
4. [Linux'a kurulum (Linux Mint / Ubuntu)](#4-linuxa-kurulum-linux-mint--ubuntu)
5. [İlk kullanım: 5 adımda video düzeltme](#5-i̇lk-kullanım-5-adımda-video-düzeltme)
6. [Ayarlar ne işe yarar?](#6-ayarlar-ne-işe-yarar)
7. [Sorun giderme](#7-sorun-giderme)
8. [Kaldırma](#8-kaldırma)
9. [Kaynaktan çalıştırma (geliştiriciler için)](#9-kaynaktan-çalıştırma-geliştiriciler-için)

---

## 1. Hangi dosyayı indireceğim?

Tarayıcıda **Releases** sayfasını açın: <https://github.com/ozicozy/echosmith/releases/latest>

Sayfanın altındaki **Assets** (dosyalar) listesinden bilgisayarınıza uyanı indirin:

| Bilgisayarınız | Dosya adı |
|---|---|
| Windows 10 veya 11 (çoğu bilgisayar) | `EchoSmith-1.0.0-Windows-x64.zip` |
| Mac — yeni Apple çipli (M1, M2, M3, M4) | `EchoSmith-1.0.0-macOS-arm64.zip` |
| Mac — Intel işlemcili (2020 öncesi) | `EchoSmith-1.0.0-macOS-x64.zip` |
| Linux Mint 21+, Ubuntu 22.04+ | `EchoSmith-1.0.0-Linux-x64.tar.gz` |

**Mac'inizin hangi çip olduğunu nereden anlarım?** Sol üstteki elma logosu → "Bu Mac Hakkında". "Chip / Çip: Apple M1/M2/M3/M4" yazıyorsa `arm64`, "Processor / İşlemci: Intel" yazıyorsa `x64` sürümünü indirin.

> Dosyalar büyüktür (~115–275 MB) çünkü ses işleme motoru ffmpeg ve gereken her şey paketin içine gömülüdür. İnternetten başka hiçbir şey indirmeniz gerekmeyecek.

---

## 2. Windows'a kurulum

Windows 10 veya 11 (64-bit) gerekir.

### Adım 1 — Zip dosyasını indirin
`EchoSmith-1.0.0-Windows-x64.zip` dosyasını İndirilenler klasörüne indirin.

### Adım 2 — Zip'i bir klasöre çıkarın (ÖNEMLİ)
Zip'in içindeki dosyaları **çift tıklayarak tek tek açmayın**; uygulama yanındaki dosyalarla birlikte çalışır.

1. İndirilenler klasöründe zip dosyasına **sağ tıklayın**.
2. **Tümünü ayıkla…** (Extract All…) seçeneğine tıklayın.
3. Konum olarak `C:\EchoSmith` gibi kısa bir yol yazın (Türkçe karakter ve boşluk olmayan) ve **Ayıkla**'ya basın.

Sonuçta `C:\EchoSmith\EchoSmith\` klasörü içinde şunları görmelisiniz:

```
EchoSmith.exe        ← çift tıklayacağınız dosya
_internal\           ← bu klasör ve içindekiler aynı yerde kalmalı
OKUBENI.txt
```

### Adım 3 — Başlatın
`EchoSmith.exe` dosyasına **çift tıklayın**.

Windows ilk açılışta mavi bir pencere ile şunu diyebilir: **"Windows korumalı bilgisayarınızı korudu"**.
Bu, programın imzasız (ücretsiz, açık kaynak) olmasından kaynaklanır; virüs olduğu anlamına gelmez.

1. **Ek bilgi** (More info) bağlantısına tıklayın.
2. **Yine de çalıştır** (Run anyway) düğmesine basın.

Pencere açıldıysa kurulum bitti. 🎉

### Masaüstüne kısayol koymak isterseniz
`EchoSmith.exe`'ye sağ tıklayın → **Gönder → Masaüstü (kısayol oluştur)**. Bu, masaüstüne bir kısayol koyar.
**Dikkat:** `EchoSmith.exe`'yi tek başına masaüstüne sürüklemeyin; yanındaki `_internal` klasörü olmadan çalışmaz.

### Windows'ta kaldırma
`C:\EchoSmith` klasörünü ve masaüstü kısayolunu silmeniz yeterli. Kayıt defterine hiçbir şey yazılmaz.

---

## 3. macOS'a kurulum

macOS 11 (Big Sur) veya üzeri gerekir.

### Adım 1 — Doğru paketi indirin
- Apple çipli Mac (M1/M2/M3/M4): `EchoSmith-1.0.0-macOS-arm64.zip`
- Intel işlemcili Mac: `EchoSmith-1.0.0-macOS-x64.zip`

### Adım 2 — Zip'i açın
İndirilenler klasöründe zip dosyasına **çift tıklayın**. Yanında `EchoSmith` uygulaması (`.app`) çıkar.

### Adım 3 — Uygulamalar klasörüne taşıyın
`EchoSmith.app` dosyasını sürükleyip **Uygulamalar (Applications)** klasörüne bırakın.

### Adım 4 — İlk açılış (önemli)
Uygulama imzasız olduğu için macOS ilk seferde "geliştirici doğrulanamadı" diyebilir.

1. **Uygulamalar** klasöründe `EchoSmith`'e **sağ tıklayın** → **Aç** (Open).
2. Çıkan uyarıda tekrar **Aç** düğmesine basın.

Bu, yalnızca ilk seferde yapılır; sonraki açılışlarda normal çift tıklama çalışır.

**"EchoSmith hasar görmüş, Çöp Kutusu'na taşıyın" derse:** Terminal uygulamasını açın (Spotlight'ta "Terminal" yazın) ve şu satırı kopyalayıp Enter'a basın:

```bash
xattr -dr com.apple.quarantine /Applications/EchoSmith.app
```

Sonra uygulamayı tekrar açın.

### macOS'ta kaldırma
`Uygulamalar` klasöründen `EchoSmith`'i Çöp Kutusu'na sürükleyin.

---

## 4. Linux'a kurulum (Linux Mint / Ubuntu)

İki yol var; **A yolu** çoğu kullanıcı için en kolayıdır.

### A yolu — Hazır taşınabilir paket (önerilen)

Linux Mint 21 veya üzeri / Ubuntu 22.04 veya üzeri (64-bit) gerekir.

1. `EchoSmith-1.0.0-Linux-x64.tar.gz` dosyasını indirin.
2. Dosya yöneticisinde arşive **sağ tıklayın** → **Buraya Çıkar** (Extract Here). `EchoSmith` adlı bir klasör oluşur.
3. `EchoSmith` klasörünü açın. İçindeki `EchoSmith` dosyasına **çift tıklayın**.
   - Çalışmazsa: klasörde boş bir yere sağ tıklayın → **Terminalde Aç** (Open in Terminal) ve şunu yazın:
     ```bash
     ./EchoSmith
     ```
4. **Masaüstü ve menü kısayolu isterseniz** aynı terminalde bir kez şunu çalıştırın:
   ```bash
   ./install-desktop.sh
   ```
   Artık masaüstünde ve uygulama menüsünde **EchoSmith** simgesi görünür. (Klasörü başka yere taşırsanız bu betiği tekrar çalıştırın.)

### B yolu — Kaynaktan kurulum (Linux Mint / Ubuntu, tek komut)

Bu yol proje klasörünü bilgisayarınızda tutar; `install.sh` gerekli sistem paketlerini (ffmpeg, PyQt5, numpy) sizin yerinize kurar, masaüstü ve menü kısayollarını oluşturur.

1. Releases sayfasından `Source code (zip)` dosyasını indirin ya da projeyi klonlayın:
   ```bash
   git clone https://github.com/ozicozy/echosmith.git
   ```
2. Zip'i bir klasöre çıkarın (ör. `~/EchoSmith`).
3. Klasörde boş bir yere sağ tıklayıp **Terminalde Aç** deyin ve şunu çalıştırın:
   ```bash
   bash install.sh
   ```
   Parolanızı sorabilir (paket kurulumu için). Bittiğinde masaüstünde **EchoSmith** simgesi oluşur.
4. İleride açmak için masaüstündeki simgeye çift tıklayın veya terminalde `./run.sh` yazın.

> Linux Mint 20 gibi eski sürümlerde hazır paket çalışmayabilir (glibc sürümü); B yolunu kullanın.

### Linux'ta kaldırma
- A yolu: `EchoSmith` klasörünü silin; `~/.local/share/applications/echosmith.desktop` ve masaüstündeki `EchoSmith.desktop` dosyalarını silin.
- B yolu: proje klasörünü silin; aynı iki `.desktop` dosyasını silin.

---

## 5. İlk kullanım: 5 adımda video düzeltme

![EchoSmith ana ekranı](screenshots/editor.png)

### Adım 1 — Videonuzu içeri sürükleyin
EchoSmith penceresi açıldığında büyük bir kesikli çerçeve görürsünüz. **Videonuzu dosya yöneticisinden sürükleyip bu alana bırakın** (ya da tıklayıp dosyayı seçin). Ses çıkarılır, dalga formu, önizleme, LUFS analizi ve spektrum birkaç saniyede hazırlanır.

### Adım 2 — Dinleyin
- **Boşluk** tuşu veya yeşil **Oynat** düğmesi: başlat / duraklat.
- Dalga formuna **tek tık**: oynarken duraklatır; duraklatılmışken imleci tıkladığınız yere taşır.
- Dalga formuna **çift tık**: o noktadan oynatmaya başlar.
- **Baştan** düğmesi: en baştan dinle.

### Adım 3 — Kısa bir bölge seçin
Tüm videoyu baştan sona dinlemek yerine sorunlu yeri seçin: dalga formu üzerinde **farenin sol tuşuyla bir uçtan diğerine sürükleyin**. Örneğin 3 saniyelik bir konuşma parçası seçin.

- Seçim yeşil çerçeveyle gösterilir; dışı karartılır.
- Artık **oynatma, ayarlar, LUFS ve spektrum yalnızca bu bölge için** çalışır.
- "Döngü" açıkken bölge baştan sona tekrar eder — ayarı değiştirdikçe aynı cümleyi tekrar tekrar duyarsınız.
- Seçimi kaldırmak için **Esc** tuşuna basın veya **Seçimi temizle** düğmesine tıklayın.
- Bölge dışına yapılan tek/çift tık da seçimi kaldırır.

### Adım 4 — Ayarları deneyin
Sağ alttaki düğmelerden bir **ön ayar** seçin: `Konuşma`, `Müzik`, `Gürültülü ortam`, `Yankılı ortam`, `Hafif dokunuş`. Ardından slider'ları oynatın; sonuç 0,3 saniye içinde dalga formuna yeşil olarak yansır ve oynatırken anında duyulur.

Beğendiğiniz bir ayarı bozmak istemezseniz, o bölümün başlığındaki küçük **↺** düğmesi yalnızca o bölümü varsayılan ayarlara döndürür (diğerlerine dokunmaz).

> **İpucu:** Bölgede bulduğunuz ayarlar kayıtta **tüm videoya** uygulanır. Otomatik seviye (LUFS normalizasyonu) ise her zaman videonun tamamına göre hesaplanır; bu yüzden bölgede duyduğunuz ses dengesi tüm videoda aynı kalır.

### Adım 5 — Kaydedin
1. **Esc** ile seçimi kaldırın, tüm sesi bir kez dinleyin.
2. **Geliştirilmiş videoyu kaydet** düğmesine basın.
3. Dosya adı önerisi `video-adınız-enhanced.mp4` şeklinde gelir (kaynağınız MOV ise `.mov`, ses dosyasıysa `.m4a`). **Kaydet**'e basın.
4. Bittiğinde bir bilgi penceresi açılır; **Klasörü aç** ile çıktıyı hemen görebilirsiniz.

Kaydedilen dosyada görüntü **yeniden kodlanmaz** (hızlıdır, kalite kaybı yoktur); düzeltilmiş ses AAC 256 kbps olarak yeni ses parçası şeklinde eklenir. Orijinal dosyanıza asla dokunulmaz.

---

## 6. Ayarlar ne işe yarar?

### SEVİYE
| Ayar | Ne yapar? | Öneri |
|---|---|---|
| Otomatik normalizasyon (LUFS) | Sesi hedef ses yüksekliğine getirir | Açık bırakın |
| Hedef (LUFS) | Ulaşılacak yükseklik | Konuşma: **-16**, müzik: **-14** |
| Kazanç | Normalizasyonun üstüne ek/düşük dB | Genelde 0 |
| Kompresör / Oran | Yüksek ve sessiz kısımları birbirine yaklaştırır | Konuşmada açın, oran 2,5–3 |
| Pik limiter | Sesin kırpılmasını (-1 dB altında tutar) engeller | Açık kalsın |

### GÜRÜLTÜ VE YANKI
| Ayar | Ne yapar? | Öneri |
|---|---|---|
| Arkaplan gürültüsü azaltma | Sürekli vınlama, rüzgar, oda sesi gibi sabit gürültüyü azaltır | Gürültü varsa açın |
| Azaltma (dB) | Ne kadar gürültü kırpılacağı | 10–18 arası başlayın; çok yükseltmek sesi boğar |
| Gürültü tab. (dB) | Gürültünün yaklaşık seviyesi | Gürültü belirginse -40 yerine -35 deneyin |
| **Yankı / eko azaltma** | Konuşma aralarındaki yankı/eko kuyruklarını kısar | Yankı varsa açın |
| Miktar (%) | Yankının ne kadar kısılacağı | 50 ile başlayın; daha net olsun derse 65–80 |
| Yankı eşiği (dB) | Yankının kesilmeye başladığı seviye | **Küçük** = az müdahale; **büyük** = agresif. Konuşmanın sonları kesiliyorsa düşürün (1 veya 0,5) |

### TON (EQUALIZER)
| Ayar | Ne yapar? | Öneri |
|---|---|---|
| Bas (120 Hz) | Kalınlık / gürleme | Gürleyen sesi azaltmak için -2…-4 dB |
| Orta (1 kHz) | Konuşma netliği | +1…+2 dB anlaşılırlığı artırır |
| Tiz (6 kHz) | Parlaklık | Boğuk sesi açmak için +1…+3 dB |
| High-pass | Alt uğultuyu (rüzgar, masa, trafik) keser | Konuşmada 80–100 Hz |
| Low-pass | Üst tıslama/cızırtıyı keser | Genelde kapalı (20000) bırakın |

### PITCH VE FORMAT
| Ayar | Ne yapar? | Öneri |
|---|---|---|
| Pitch (st) | Sesi tizleştirir/pesleştirir (±12 yarım ton) | Genelde 0; bozuk kayıtta ±0,5–2 deneyin. Videonun hızı/süresi değişmez |
| Örnekleme | Çıktı örnekleme frekansı | "Orijinal" bırakmak en güvenlisi |

---

## 7. Sorun giderme

**Windows: "Windows korumalı bilgisayarınızı korudu" uyarısı**
Normaldir (imzasız açık kaynak uygulama). **Ek bilgi → Yine de çalıştır**.

**Windows: Program açılmıyor / "ffmpeg bulunamadı" diyor**
Zip'i çıkarmadan içinden çalıştırmış olabilirsiniz. Sağ tık → **Tümünü ayıkla** ile bir klasöre çıkarın, `EchoSmith.exe` ile `_internal` klasörü aynı yerde olsun. Antivirüs `ffmpeg.exe`'yi karantinaya aldıysa dışlamalar listesine ekleyin.

**macOS: "Geliştirici doğrulanamadı" / "hasarlı" uyarısı**
Sağ tık → **Aç** → **Aç**; ya da Terminalde: `xattr -dr com.apple.quarantine /Applications/EchoSmith.app`

**Linux: `./EchoSmith` çalışmıyor / izin yok**
`chmod +x EchoSmith` yazıp tekrar deneyin. Eski Mint (20 ve öncesi) için "Kaynaktan kurulum (B yolu)"nu kullanın.

**Dosya açılmıyor: "Ses akışı bulunamadı"**
Videonun hiç sesi yok. Bu dosyada düzeltilecek ses bulunmuyor.

**Önizleme geç güncelleniyor / bilgisayar yavaşladı**
Uzun videolarda bir bölge seçin; işlem yalnızca seçili bölgeyle sınırlı kalır. "Göster" (spektrum) kutusunu kapatmak da biraz hızlandırır.

**Kaydetme başarısız oluyor**
Hedef klasörde yazma izniniz olduğundan ve diskte yer kaldığından emin olun. Kaynak dosyanın aynısının üzerine kaydetmeye izin verilmez; farklı bir ad seçin.

**Yankı azaltma sesi bozdu / kelimelerin sonu kesiliyor**
`Yankı eşiği` değerini düşürün (ör. +2 → +1 veya 0,5) ve/veya `Miktar`ı azaltın. Yankının çok yoğun olduğu kayıtlarda tam temizlik mümkün değildir; en iyi sonuç için bölgede deneyerek ayarlayın.

---

## 8. Kaldırma

- **Windows:** `C:\EchoSmith` klasörünü ve varsa masaüstü kısayolunu silin.
- **macOS:** `Uygulamalar` klasöründen `EchoSmith`'i Çöp Kutusu'na taşıyın.
- **Linux:** ilgili klasörü ve `~/.local/share/applications/echosmith.desktop` ile masaüstündeki `EchoSmith.desktop` dosyalarını silin.

EchoSmith hiçbir yere kayıt defteri/ayar dosyası bırakmaz; geçici çalışma dosyaları her kapanışta silinir.

---

## 9. Kaynaktan çalıştırma (geliştiriciler için)

Gerekenler: Python 3.10+, ffmpeg (ffprobe ve ffplay dahil), PyQt5, NumPy.

```bash
git clone https://github.com/ozicozy/echosmith.git
cd echosmith

# Linux Mint / Ubuntu / Debian — tek komut (sistem paketlerini kurar, kısayol oluşturur):
bash install.sh

# Ya da her platformda elle:
python3 -m pip install -r requirements.txt
python3 app.py
```

- **macOS:** `brew install ffmpeg` sonrası sanal ortam önerilir:
  `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python app.py`
- **Windows:** python.org'dan Python 3.12 kurun, PowerShell'de `winget install Gyan.FFmpeg`, sonra `py -m pip install -r requirements.txt` ve `py app.py`.

### Kendi paketinizi derleyin

```bash
python3 -m pip install -r requirements.txt pyinstaller
python3 packaging/build.py     # statik ffmpeg indirir, PyInstaller ile paketler, release/ klasörüne arşiv bırakır
```

`v1.0.0` gibi bir etiket (tag) push ettiğinizde GitHub Actions Windows, Linux ve macOS (Intel + Apple Silicon) paketlerini otomatik derleyip Release'e ekler: `.github/workflows/release.yml`.

### Testler

```bash
python3 tests/test_core.py                                     # birim testleri (GUI gerekmez)
QT_QPA_PLATFORM=offscreen python3 tests/smoke_test.py video.mp4 # arayüz duman testi
```
