"""
Modern Interactive HTML Dashboard & Report Generator for diks.
Creates standalone, responsive dark-mode HTML reports with animated SVG donut charts.
"""

from __future__ import annotations

import html
import json
import platform
import time
from typing import List
from .collector import DiskInfo, format_bytes


def generate_html_report(disks: List[DiskInfo], output_path: str) -> str:
    """Generate a self-contained, responsive modern dark-mode HTML disk report."""
    total_storage = sum(d.total_bytes for d in disks)
    total_used = sum(d.used_bytes for d in disks)
    total_free = sum(d.free_bytes for d in disks)
    global_pct = (total_used / total_storage * 100.0) if total_storage > 0 else 0.0

    os_info = f"{platform.system()} {platform.release()} ({platform.machine()})"
    now_str = time.strftime("%Y-%m-%d %H:%M:%S")

    disks_data = [d.to_dict() for d in disks]
    disks_json = json.dumps(disks_data, ensure_ascii=False)

    cards_html = []
    for d in disks:
        pct = d.percent
        if pct >= 90:
            stroke_color = "#f43f5e"  # Rose
            badge_bg = "rgba(244, 63, 94, 0.2)"
            badge_text = "#fda4af"
            status_title = "Kritik Doluluk"
        elif pct >= 75:
            stroke_color = "#f59e0b"  # Amber
            badge_bg = "rgba(245, 158, 11, 0.2)"
            badge_text = "#fde68a"
            status_title = "Yüksek Kullanım"
        else:
            stroke_color = "#10b981"  # Emerald
            badge_bg = "rgba(16, 185, 129, 0.2)"
            badge_text = "#a7f3d0"
            status_title = "Normal"

        # SVG Circle math: radius=42, circumference = 2 * PI * 42 = 263.89
        circumference = 263.89
        dash_offset = circumference - (circumference * (pct / 100.0))

        card = f"""
        <div class="disk-card">
            <div class="card-header">
                <div>
                    <h3 class="disk-title">{html.escape(d.device)}</h3>
                    <div class="disk-mount">{html.escape(d.mountpoint)}</div>
                </div>
                <span class="status-badge" style="background:{badge_bg}; color:{badge_text};">
                    {status_title}
                </span>
            </div>

            <div class="chart-container">
                <div class="donut-wrapper">
                    <svg class="donut-svg" viewBox="0 0 100 100">
                        <circle class="donut-bg" cx="50" cy="50" r="42"></circle>
                        <circle class="donut-ring" cx="50" cy="50" r="42" 
                                style="stroke:{stroke_color}; stroke-dasharray:{circumference}; stroke-dashoffset:{dash_offset};">
                        </circle>
                    </svg>
                    <div class="donut-center">
                        <span class="donut-pct">{pct:.1f}%</span>
                        <span class="donut-sub">dolu</span>
                    </div>
                </div>

                <div class="disk-metrics">
                    <div class="metric-row">
                        <span class="metric-lbl">Toplam Alan</span>
                        <span class="metric-val">{d.total_formatted}</span>
                    </div>
                    <div class="metric-row">
                        <span class="metric-lbl">Kullanılan</span>
                        <span class="metric-val" style="color:{stroke_color};">{d.used_formatted}</span>
                    </div>
                    <div class="metric-row">
                        <span class="metric-lbl">Boş Depolama</span>
                        <span class="metric-val" style="color:#10b981;">{d.free_formatted}</span>
                    </div>
                </div>
            </div>

            <div class="bar-track">
                <div class="bar-fill" style="width:{pct}%; background:{stroke_color};"></div>
            </div>

            <div class="card-footer">
                <div class="footer-item">
                    <span class="footer-lbl">Model:</span>
                    <span class="footer-val">{html.escape(d.model)}</span>
                </div>
                <div class="footer-item">
                    <span class="footer-lbl">Tür:</span>
                    <span class="footer-val">{html.escape(d.media_type)}</span>
                </div>
                <div class="footer-item">
                    <span class="footer-lbl">FS:</span>
                    <span class="footer-val">{html.escape(d.fstype)}</span>
                </div>
            </div>
        </div>
        """
        cards_html.append(card)

    cards_joined = "\n".join(cards_html)

    html_content = f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DISKLY - Depolama & Disk Analiz Raporu</title>
    <style>
        :root {{
            --bg-main: #0b0f19;
            --bg-card: rgba(22, 30, 49, 0.85);
            --bg-card-border: rgba(255, 255, 255, 0.08);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --accent-cyan: #38bdf8;
            --accent-emerald: #10b981;
            --accent-amber: #f59e0b;
            --accent-rose: #f43f5e;
            --radius-lg: 16px;
            --radius-md: 10px;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        }}

        body {{
            background: var(--bg-main);
            color: var(--text-primary);
            min-height: 100vh;
            padding: 30px 20px;
            background-image: radial-gradient(circle at 10% 20%, rgba(56, 189, 248, 0.07) 0%, transparent 40%),
                              radial-gradient(circle at 90% 80%, rgba(16, 185, 129, 0.05) 0%, transparent 40%);
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        /* Header */
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--bg-card-border);
        }}

        .logo-wrap {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .logo-icon {{
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, #0ea5e9, #3b82f6);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 22px;
            color: #ffffff;
            box-shadow: 0 4px 14px rgba(14, 165, 233, 0.35);
        }}

        .header-title {{
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }}

        .header-meta {{
            font-size: 13px;
            color: var(--text-secondary);
            margin-top: 2px;
        }}

        .badge-system {{
            display: inline-flex;
            align-items: center;
            padding: 6px 14px;
            background: rgba(56, 189, 248, 0.1);
            color: var(--accent-cyan);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 20px;
            font-size: 13px;
            font-weight: 500;
        }}

        /* KPI Stats Grid */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 16px;
            margin-bottom: 30px;
        }}

        .stat-card {{
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-lg);
            padding: 20px;
            backdrop-filter: blur(12px);
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
            position: relative;
            overflow: hidden;
        }}

        .stat-card::after {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-cyan);
        }}

        .stat-card.used::after {{ background: var(--accent-amber); }}
        .stat-card.free::after {{ background: var(--accent-emerald); }}
        .stat-card.disks::after {{ background: #8b5cf6; }}

        .stat-label {{
            font-size: 13px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}

        .stat-value {{
            font-size: 26px;
            font-weight: 700;
            color: var(--text-primary);
        }}

        .stat-sub {{
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 6px;
        }}

        /* Disk Cards Grid */
        .section-title {{
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .disks-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }}

        .disk-card {{
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-lg);
            padding: 24px;
            backdrop-filter: blur(12px);
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
            transition: transform 0.2s, box-shadow 0.2s;
        }}

        .disk-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35);
            border-color: rgba(255, 255, 255, 0.15);
        }}

        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 18px;
        }}

        .disk-title {{
            font-size: 17px;
            font-weight: 700;
            color: var(--text-primary);
        }}

        .disk-mount {{
            font-size: 12px;
            color: var(--text-secondary);
            font-family: monospace;
            margin-top: 2px;
        }}

        .status-badge {{
            font-size: 11px;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 12px;
            text-transform: uppercase;
        }}

        .chart-container {{
            display: flex;
            align-items: center;
            gap: 24px;
            margin-bottom: 18px;
        }}

        .donut-wrapper {{
            position: relative;
            width: 100px;
            height: 100px;
            flex-shrink: 0;
        }}

        .donut-svg {{
            width: 100%;
            height: 100%;
            transform: rotate(-90deg);
        }}

        .donut-bg {{
            fill: none;
            stroke: rgba(255, 255, 255, 0.08);
            stroke-width: 10;
        }}

        .donut-ring {{
            fill: none;
            stroke-width: 10;
            stroke-linecap: round;
            transition: stroke-dashoffset 0.8s ease;
        }}

        .donut-center {{
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }}

        .donut-pct {{
            font-size: 16px;
            font-weight: 700;
        }}

        .donut-sub {{
            font-size: 10px;
            color: var(--text-muted);
        }}

        .disk-metrics {{
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}

        .metric-row {{
            display: flex;
            justify-content: space-between;
            font-size: 13px;
        }}

        .metric-lbl {{
            color: var(--text-secondary);
        }}

        .metric-val {{
            font-weight: 600;
        }}

        .bar-track {{
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.08);
            border-radius: 3px;
            overflow: hidden;
            margin-bottom: 18px;
        }}

        .bar-fill {{
            height: 100%;
            border-radius: 3px;
            transition: width 0.8s ease;
        }}

        .card-footer {{
            border-top: 1px solid rgba(255, 255, 255, 0.06);
            padding-top: 14px;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            font-size: 12px;
        }}

        .footer-item {{
            display: flex;
            flex-direction: column;
        }}

        .footer-lbl {{
            color: var(--text-muted);
            font-size: 11px;
        }}

        .footer-val {{
            color: var(--text-secondary);
            font-weight: 500;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .footer {{
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid var(--bg-card-border);
            color: var(--text-muted);
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <div class="logo-wrap">
                <div class="logo-icon">D</div>
                <div>
                    <h1 class="header-title">DISKLY Depolama Monitörü</h1>
                    <div class="header-meta">Rapor Tarihi: {now_str}</div>
                </div>
            </div>
            <div class="badge-system">
                {os_info}
            </div>
        </header>

        <section class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Toplam Depolama</div>
                <div class="stat-value">{format_bytes(total_storage)}</div>
                <div class="stat-sub">{len(disks)} aktif sürücü</div>
            </div>
            <div class="stat-card used">
                <div class="stat-label">Kullanılan Alan</div>
                <div class="stat-value">{format_bytes(total_used)}</div>
                <div class="stat-sub">Genel Doluluk %{global_pct:.1f}</div>
            </div>
            <div class="stat-card free">
                <div class="stat-label">Boş Depolama</div>
                <div class="stat-value">{format_bytes(total_free)}</div>
                <div class="stat-sub">Kullanılabilir Boş Alan</div>
            </div>
            <div class="stat-card disks">
                <div class="stat-label">Sürücüler</div>
                <div class="stat-value">{len(disks)}</div>
                <div class="stat-sub">Montaj Noktaları</div>
            </div>
        </section>

        <section>
            <h2 class="section-title">Sürücüler ve Bölüntü Detayları</h2>
            <div class="disks-grid">
                {cards_joined}
            </div>
        </section>

        <footer class="footer">
            Generated with <strong>DISKLY v2.0</strong> — Modern Cross-Platform Disk Inspector
        </footer>
    </div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_path
