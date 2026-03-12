# 🎬 Medya Araç Kutusu

YouTube, Instagram ve LinkedIn videolarını indiren, iPhone fotoğraflarını (HEIC) dönüştüren CLI aracı.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

## Özellikler

📥 **Video İndirme**
- YouTube, Instagram, LinkedIn desteği
- Kalite ve format seçimi (240p, 360p, 480p, 720p, 1080p...)
- Video+Ses birleştirme (H.264 + AAC codec)
- Sadece ses indirme (MP3)
- İlerleme çubuğu ile indirme takibi

📷 **HEIC Dönüştürme**
- iPhone fotoğraflarını (HEIC/HEIF) dönüştürme
- JPEG, PNG, WEBP çıktı formatları
- Tekli dosya veya toplu klasör dönüştürme

## Kurulum

```bash
git clone https://github.com/BeratYumak/Medya-arac-kutusu.git
cd medya-arac-kutusu

python3 -m venv venv
source venv/bin/activate
pip install yt-dlp rich pillow pillow-heif
```

### Gereksinimler

- Python 3.10+
- ffmpeg (video birleştirme ve ses dönüştürme için)

```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

## Kullanım

```bash
python3 downloader.py
```

### Bash Alias (Opsiyonel)

`~/.bashrc` dosyasına ekleyin:

```bash
alias video_download="source /path/to/venv/bin/activate && python3 /path/to/downloader.py"
```

Ardından terminalden doğrudan:

```bash
video_download
```

## Ekran Görüntüleri

```
┌──────────────────────────────────┐
│      Medya Araç Kutusu           │
│  Video İndirme • HEIC Dönüştürme │
└──────────────────────────────────┘

┌─────────────────────────────────────────────┐
│        Ne yapmak istiyorsunuz?               │
├────┬────────────────────────────────────────┤
│ 1  │ 📥  Video İndir                        │
│ 2  │ 📷  iPhone Fotoğraf Dönüştür (HEIC)    │
│ 0  │ 🚪  Çıkış                              │
└────┴────────────────────────────────────────┘
```

## Lisans

MIT
