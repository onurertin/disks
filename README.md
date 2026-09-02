# DIKS 🚀

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)](https://github.com/onurertin/diks)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Standard%20Lib)-brightgreen.svg)](requirements.txt)

> **DIKS**, işletim sisteminizdeki tüm depolama birimlerini (SSD, NVMe, HDD, USB) donanım modelleri, dosya sistemleri, doluluk oranları ve I/O hızlarıyla birlikte tespit eden, modern ve şık arayüzlerle görselleştiren çapraz platform bir disk analiz aracıdır.

---

## ✨ Özellikler (Features)

- 🌐 **Tam Çapraz Platform (Cross-Platform):** macOS, Windows ve Linux üzerinde yerel araçlarla (`statvfs`, `diskutil`, `system_profiler`, Win32 API, `lsblk`) %100 uyumlu çalışır.
- ⚡ **Sıfır Zorunlu Bağımlılık (Zero Required Dependencies):** Yalnızca Python Standart Kütüphanesi ile dahi zengin ANSI renkli CLI, tablolar ve Tkinter arayüzü sunar.
- 📊 **Modern Koyu Tema Görselleştirme:** Matplotlib donut (halka) grafikleri veya yerel koyu temalı GUI kartları.
- ⏱️ **Canlı Terminal İzleme (`--watch`):** Disk kullanımını ve okuma/yazma I/O hızlarını gerçek zamanlı olarak terminalde izleme.
- 📄 **İnteraktif HTML Raporlama (`--export`):** Tek dosyalık, tarayıcıda çalışan, SVG animasyonlu halka grafiklere ve responsive kartlara sahip modern web raporu üretimi.
- 🤖 **Otomasyon Dostu (`--json`):** CI/CD veya harici scriptler için yapılandırılmış JSON çıktısı.
- 🛡️ **Sağlık & Doluluk Uyarıları:** %75 üzeri (Uyarı) ve %90 üzeri (Kritik) doluluk durumları için otomatik renkli rozetler.

---

## 🖥️ Terminal Önizlemesi (Terminal Preview)

```text
  ┌────────────────────────────────────────────────────────────────────────┐
  │  DIKS v2.0 - Modern Disk Monitörü & Depolama Analizörü                 │
  │  Sistem: Darwin 25.3.0 (arm64)               Zaman: 2026-09-02 20:04:11│
  └────────────────────────────────────────────────────────────────────────┘

  GENEL DEPOLAMA ÖZETİ
  ┌───────────────────────┬───────────────────────┬───────────────────────┬───────────────────────┐
  │ Toplam Kapasite       │ Kullanılan Alan       │ Boş Depolama          │ Toplam Disk Sayısı    │
  │ 456.55 GB             │ 408.52 GB             │ 48.03 GB              │ 2                     │
  └───────────────────────┴───────────────────────┴───────────────────────┴───────────────────────┘
  Genel Doluluk: ████████████████████████████████████░░░░  89.5% ▲

  SÜRÜCÜ VE BÖLÜNTÜ BİLGİLERİ
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  SÜRÜCÜ / MOUNT         MODEL / MEDYA              FS       TOPLAM     KULLANILAN   BOŞ ALAN   DOLULUK ORANI         
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  /dev/disk3s3s1 (/)     APPLE SSD AP0256Q [ssd]    APFS     228.27 GB  204.26 GB    24.01 GB   ███████████░  89.5% ▲
  /dev/disk3s1 (/Data)   APPLE SSD AP0256Q [ssd]    APFS     228.27 GB  204.26 GB    24.01 GB   ███████████░  89.5% ▲
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
```

---

## 🚀 Kurulum (Installation)

### 1. Doğrudan Çalıştırma
Herhangi bir paket yüklemeden doğrudan çalıştırabilirsiniz:
```bash
git clone https://github.com/onurertin/diks.git
cd diks
python3 diks.py
```

### 2. Gelişmiş Özellikler İçin (Opsiyonel)
Matplotlib grafikleri ve donanım I/O sayaçları için:
```bash
pip install -r requirements.txt
```

### 3. Paket Olarak Kurulum
```bash
pip install -e .
diks --help
```

---

## 📖 Kullanım Kılavuzu (Usage)

| Komut | Açıklama |
|---|---|
| `python3 diks.py` | Terminalde şık renkli tablo ve özet gösterir |
| `python3 diks.py -w` / `--watch` | Canlı terminal izleme ve I/O hız monitörünü başlatır |
| `python3 diks.py -g` / `--gui` | Modern koyu temalı görsel pencereyi açar |
| `python3 diks.py -p` / `--plot` | Matplotlib donut grafik görselleştirmesini çalıştırır |
| `python3 diks.py -o rapor.html` | İnteraktif HTML analiz raporu üretir |
| `python3 diks.py -j` / `--json` | Disk bilgilerini JSON formatında stdout'a aktarır |
| `python3 diks.py -a` / `--all` | Sanal ve sistem dosya sistemlerini de dahil eder |

---

## 🧪 Testleri Çalıştırma (Running Tests)

```bash
python3 -m unittest discover tests
```

---

## 📜 Lisans (License)

Bu proje [MIT](LICENSE) lisansı ile lisanslanmıştır.
