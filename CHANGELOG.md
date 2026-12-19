# Değişiklik Günlüğü / Changelog

Bu proje [Semantic Versioning](https://semver.org/lang/tr/) kullanır.

## [1.0.0] — 2026-12-19

İlk herkese açık sürüm.

### Eklenenler
- **EchoSmith** adı ve marka kimliği (yeni simgeler: SVG, PNG, ICO, ICNS).
- **Yankı / eko azaltma**: konuşma aralarındaki yankı kuyruklarını `agate` tabanlı aşağı doğru
  genişletici ile kısar; `Miktar` (0–100 %) ve `Yankı eşiği` (0–+12 dB) ayarları.
- **"Yankılı ortam"** ön ayarı.
- **Bölüm başına sıfırlama**: SEVİYE, GÜRÜLTÜ VE YANKI, TON, PITCH VE FORMAT başlıklarındaki `↺`.
- **Bölge seçimi**: dalga formunda sürükleyerek alan seçme; oynatma/önizleme/spektrum/LUFS
  yalnızca bölge için çalışır, döngü modu, `Esc` ile temizleme.
- **Oynatma kısayolları**: dalga formuna çift tık = oynat, oynarken tek tık = duraklat,
  `Boşluk` = oynat/duraklat.
- **Normalizasyon** artık tüm dosyanın ölçülen LUFS değerine göre sabit kazanç olarak uygulanır
  (önizleme = kayıt); `loudnorm` yalnızca ölçüm için kullanılır.
- **Paketleme**: PyInstaller spec'i, platforma göre statik ffmpeg indiren `packaging/fetch_ffmpeg.py`,
  derleme betiği `packaging/build.py`, gömülü ikili çözümleme ve Windows'ta konsol penceresi gizleme.
- **GitHub Actions**: `CI` (birim + arayüz testleri) ve `Build & Release` (Windows x64, Linux x64,
  macOS arm64/x64 paketleri).
- **Belgeler**: Türkçe ve İngilizce README, yeni başlayanlar için kurulum rehberleri
  (`docs/KURULUM.md`, `docs/INSTALL.md`), ekran görüntüleri, lisans ve üçüncü taraf bildirimleri.
- **Testler**: `tests/test_core.py` (çekirdek birim testleri), genişletilmiş `tests/smoke_test.py`.

### Düzeltilenler
- Kayıt tamamlandı / uyarı pencerelerinin koyu temada okunamayan metin rengi.
- Ayarlar panelindeki yatay taşma ve etiket kırpılması.

### İlk sürümden devralınanlar
- Sürükle-bırak, dalga formu, küçük video önizlemesi, spektrum, LUFS/true-peak analizi.
- Seviye, gürültü azaltma (`afftdn`), high-pass/low-pass, 3 bant EQ, pitch (`rubberband`),
  örnekleme frekansı, limiter ve ön ayarlar.
- Videoyu yeniden kodlamadan kopyalayıp işlenmiş sesi AAC olarak ekleyen kayıt akışı.
