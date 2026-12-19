# Üçüncü Taraf Bileşenler / Third-Party Notices

EchoSmith uygulama kodu MIT lisansı altındadır (bkz. `LICENSE`). Releases sayfasındaki
hazır paketler, ayrı programlar olarak aşağıdaki üçüncü taraf bileşenlerini içerir.
Bunlar EchoSmith'in kendi kaynak koduyla birleştirilmemiş, alt süreç (subprocess) olarak
çağrılan bağımsız çalıştırılabilir dosyalardır.

## ffmpeg / ffprobe / ffplay

Ses işleme, ölçüm, spektrum ve oynatma için kullanılır. Paketlerde gömülü ikililer
**GPLv3** lisanslı statik derlemelerdir (x264/x265 gibi GPL bileşenler içerir).

- Proje: https://ffmpeg.org/
- Lisans: GNU General Public License v3 — https://www.gnu.org/licenses/gpl-3.0.html
- Kaynak kod: https://github.com/FFmpeg/FFmpeg
- Kullanılan derlemeler:
  - Linux / Windows: [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) (`ffmpeg-n8.1-latest-*-gpl`)
  - macOS: [ffmpeg.martin-riedl.de](https://ffmpeg.martin-riedl.de/) statik anlık derlemeler

FFmpeg kaynak kodunu kendiniz derlemek isterseniz veya ilgili derlemenin tam kaynağını
talep etmek için yukarıdaki proje sayfalarını kullanabilirsiniz. `LICENSE.txt` dosyası
ffmpeg derlemelerinin eki olarak ilgili arşivlerden temin edilebilir.

## Python, PyQt5, Qt, NumPy

Hazır paketler Python yorumlayıcısını, PyQt5/Qt kütüphanelerini ve NumPy'yi de içerir:

- Python — PSF License — https://docs.python.org/3/license.html
- Qt / PyQt5 — LGPLv3 / GPLv3 (Qt) ve GPLv3 (PyQt5) — https://www.riverbankcomputing.com/software/pyqt/
- NumPy — BSD-3-Clause — https://numpy.org/

## PyInstaller

Paketleme aracı (dağıtılan paketlerde yalnızca bootloader kodu bulunur):

- PyInstaller — GPLv2 with bootloader exception — https://pyinstaller.org/
