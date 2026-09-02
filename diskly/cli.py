"""
Command-Line Interface for diskly.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from .collector import DiskCollector, get_disks
from .terminal import render_terminal, watch_terminal
from .html_report import generate_html_report
from .plotter import render_gui_or_plot, plot_matplotlib, show_native_gui
from .web_gui import start_web_gui


def parse_args(args=None):
    parser = argparse.ArgumentParser(
        prog="diskly",
        description="diskly - Modern, Cross-Platform Disk Monitoring, Visualization & Analysis Tool.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Kullanım Örnekleri:
  diskly                      # Zengin terminal tablosunu gösterir
  diskly --watch              # Canlı terminal izleme modunu başlatır
  diskly --gui                # Modern canlı web & grafik dashboardunu başlatır
  diskly --html rapor.html    # İnteraktif HTML analiz raporu üretir
  diskly --json               # JSON formatında çıktı verir
  diskly --all                # Sistem/Sanal tüm bölüntüleri listeler
        """
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version="diskly 2.0.0"
    )
    parser.add_argument(
        "-t", "--cli",
        action="store_true",
        help="Sadece terminal tablosunu gösterir (varsayılan)."
    )
    parser.add_argument(
        "-g", "--gui", "--web",
        dest="gui",
        action="store_true",
        help="Modern canlı web & görsel arayüzü (GUI) tarayıcıda açar."
    )
    parser.add_argument(
        "-p", "--plot",
        action="store_true",
        help="Matplotlib donut grafik görselleştirmesini çalıştırır."
    )
    parser.add_argument(
        "-w", "--watch",
        action="store_true",
        help="Terminalde canlı izleme ve I/O hız monitörünü başlatır."
    )
    parser.add_argument(
        "-i", "--interval",
        type=float,
        default=2.0,
        help="Canlı izleme yenileme aralığı (saniye, varsayılan: 2.0)."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Web GUI sunucu portu (varsayılan: 54321 veya boş ilk port)."
    )
    parser.add_argument(
        "-j", "--json",
        action="store_true",
        help="Disk bilgilerini JSON formatında stdout'a yazar."
    )
    parser.add_argument(
        "-o", "--export", "--html",
        dest="export_html",
        type=str,
        nargs="?",
        const="diskly_report.html",
        help="İnteraktif HTML analiz raporunu belirtilen dosyaya kaydeder."
    )
    parser.add_argument(
        "-s", "--save-plot",
        type=str,
        help="Matplotlib grafiğini PNG/JPG dosyası olarak kaydeder."
    )
    parser.add_argument(
        "-a", "--all",
        action="store_true",
        help="Tüm sistem, sanal ve geçici dosya sistemlerini de dahil eder."
    )

    return parser.parse_args(args)


def main(args=None):
    parsed = parse_args(args)

    if parsed.watch:
        watch_terminal(interval=parsed.interval, include_all=parsed.all)
        return 0

    if parsed.gui:
        start_web_gui(include_all=parsed.all, port=parsed.port)
        return 0

    disks = get_disks(include_all=parsed.all)

    if parsed.json:
        data = [d.to_dict() for d in disks]
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    if parsed.export_html:
        out_path = os.path.abspath(parsed.export_html)
        generate_html_report(disks, out_path)
        print(f"\n✔ İnteraktif HTML Raporu başarıyla oluşturuldu:")
        print(f"  file://{out_path}\n")
        return 0

    if parsed.save_plot:
        if not plot_matplotlib(disks, save_path=parsed.save_plot):
            print("Hata: Matplotlib kütüphanesi bulunamadığı için grafik kaydedilemedi.")
            print("Yüklemek için: pip install matplotlib")
            return 1
        return 0

    if parsed.plot:
        if not plot_matplotlib(disks):
            print("Matplotlib bulunamadı, Web GUI başlatılıyor...")
            start_web_gui(include_all=parsed.all, port=parsed.port)
        return 0

    # Default action: render beautiful terminal output
    output = render_terminal(disks, show_io=False)
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
