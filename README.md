# DISKLY 🚀

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)](https://github.com/onurertin/diskly)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Standard%20Lib)-brightgreen.svg)](requirements.txt)

> **DISKLY**, işletim sisteminizdeki tüm depolama birimlerini (SSD, NVMe, HDD, USB) donanım modelleri, dosya sistemleri, doluluk oranları ve I/O hızlarıyla birlikte tespit eden, modern ve şık arayüzlerle görselleştiren çapraz platform bir disk analiz aracıdır.

---

## ✨ Özellikler (Features)

- 🌐 **Tam Çapraz Platform (Cross-Platform):** macOS, Windows ve Linux üzerinde yerel araçlarla (`statvfs`, `diskutil`, `system_profiler`, Win32 API, `lsblk`) %100 uyumlu çalışır.
- ⚡ **Sıfır Zorunlu Bağımlılık (Zero Required Dependencies):** Yalnızca Python Standart Kütüphanesi ile dahi zengin ANSI renkli CLI, tablolar ve canlı Web GUI sunar.
- 📊 **Modern Canlı Web GUI Dashboard:** Gerçek zamanlı olarak güncellenen animasyonlu SVG halka (donut) grafikler, arama çubuğu ve donanım kartları (`--gui`).
- ⏱️ **Canlı Terminal İzleme (`--watch`):** Disk kullanımını ve okuma/yazma I/O hızlarını gerçek zamanlı olarak terminalde izleme.
- 📄 **İnteraktif HTML Raporlama (`--export`):** Tek dosyalık, tarayıcıda çalışan, animasyonlu halka grafiklere ve responsive kartlara sahip modern web raporu üretimi.
- 🤖 **Otomasyon Dostu (`--json`):** CI/CD veya harici scriptler için yapılandırılmış JSON çıktısı.
- 🛡️ **Sağlık & Doluluk Uyarıları:** %75 üzeri (Uyarı) ve %90 üzeri (Kritik) doluluk durumları için otomatik renkli rozetler.

---

## 🖥️ Terminal Önizlemesi (Terminal Preview)

```text
  ┌────────────────────────────────────────────────────────────────────────┐
  │  DISKLY v2.0 - Modern Disk Monitörü & Depolama Analizörü               │
  │  Sistem: Cross-Platform (macOS / Linux / Windows)   Zaman: 2026-09-02  │
  └────────────────────────────────────────────────────────────────────────┘

  GENEL DEPOLAMA ÖZETİ
  ┌───────────────────────┬───────────────────────┬───────────────────────┬───────────────────────┐
  │ Toplam Kapasite       │ Kullanılan Alan       │ Boş Depolama          │ Toplam Disk Sayısı    │
  │ 1.50 TB               │ 620.00 GB             │ 916.00 GB             │ 2                     │
  └───────────────────────┴───────────────────────┴───────────────────────┴───────────────────────┘
  Genel Doluluk: ████████████████░░░░░░░░░░░░░░░░░░░░░░░░  40.3% ✔

  SÜRÜCÜ VE BÖLÜNTÜ BİLGİLERİ
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  SÜRÜCÜ / MOUNT         MODEL / MEDYA              FS       TOPLAM     KULLANILAN   BOŞ ALAN   DOLULUK ORANI         
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
  /dev/nvme0n1p1 (/)     Fast NVMe SSD [NVMe]       APFS     500.00 GB  210.00 GB    290.00 GB  █████░░░░░░░  42.0% ✔
  /dev/sdb1 (/Data)      High-Speed SSD [SSD]       ext4     1.00 TB    410.00 GB    614.00 GB  █████░░░░░░░  40.0% ✔
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────
```

---

## 🚀 Kurulum (Installation)

### 1. Doğrudan Çalıştırma
Herhangi bir paket yüklemeden doğrudan çalıştırabilirsiniz:
```bash
git clone https://github.com/onurertin/diskly.git
cd diskly
python3 diskly.py
```

### 2. Gelişmiş Özellikler İçin (Opsiyonel)
Matplotlib grafikleri ve donanım I/O sayaçları için:
```bash
pip install -r requirements.txt
```

### 3. Paket Olarak Kurulum
```bash
pip install -e .
diskly --help
```

---

## 📖 Kullanım Kılavuzu (Usage)

| Komut | Açıklama |
|---|---|
| `python3 diskly.py` | Terminalde şık renkli tablo ve özet gösterir |
| `python3 diskly.py -w` / `--watch` | Canlı terminal izleme ve I/O hız monitörünü başlatır |
| `python3 diskly.py -g` / `--gui` | Modern canlı web & grafik dashboardunu tarayıcıda açar |
| `python3 diskly.py -p` / `--plot` | Matplotlib donut grafik görselleştirmesini çalıştırır |
| `python3 diskly.py -o rapor.html` | İnteraktif HTML analiz raporu üretir |
| `python3 diskly.py -j` / `--json` | Disk bilgilerini JSON formatında stdout'a aktarır |
| `python3 diskly.py -a` / `--all` | Sanal ve sistem dosya sistemlerini de dahil eder |

---

## 🧪 Testleri Çalıştırma (Running Tests)

```bash
python3 -m unittest discover tests
```

---

## 📜 Lisans (License)

Bu proje [MIT](LICENSE) lisansı ile lisanslanmıştır.
