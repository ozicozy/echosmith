# Katkı Rehberi / Contributing

Katkılar memnuniyetle karşılanır! Hata bildirimi, öneri veya kod katkısı için:

1. Hata/öneri için bir **Issue** açın (şablonu doldurun; işletim sisteminizi ve dosya türünüzü belirtin).
2. Kod katkısı için:
   ```bash
   git clone https://github.com/OWNER/echosmith.git
   cd echosmith
   python3 -m pip install -r requirements.txt
   python3 tests/test_core.py
   QT_QPA_PLATFORM=offscreen python3 tests/smoke_test.py ornek-video.mp4
   ```
3. Küçük, odaklı değişiklikler yapın; kod stili mevcut dosyalardaki gibi olsun (Türkçe arayüz metinleri,
   yorumlar sade).
4. `main` dalına karşı bir Pull Request açın; CI testlerinin geçmesi gerekir.

## Yeni ön ayar eklemek
`enhancer/core.py` içindeki `PRESETS` sözlüğüne bir kayıt ekleyin ve `enhancer/window.py`'deki ön ayar
düğmelerinden birine bağlayın. Arayüz metinleri Türkçe olmalıdır.

## Yeni filtre eklemek
1. `Params` veri sınıfına alan(lar) ekleyin.
2. `build_pre_chain` (normalizasyondan önce) veya `build_full_chain` (normalizasyondan sonra) içine
   ffmpeg filtresini ekleyin.
3. `enhancer/window.py` içinde slider/checkbox ekleyin ve `_read_params`, `_push_params_to_ui`,
   `_sync_dependent`, ilgili `SECTION_KEYS` grubuna ekleyin.
4. `tests/test_core.py` için filtre zinciri testi ekleyin.
