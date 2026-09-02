"""
Interactive Live Web GUI Dashboard for diks.
Runs a lightweight built-in HTTP server with real-time live disk monitoring,
animated SVG donut charts, and automatic browser opening.
"""

from __future__ import annotations

import http.server
import json
import os
import socket
import socketserver
import sys
import threading
import time
import webbrowser
from typing import Optional
from .collector import DiskCollector, get_disks, format_bytes


def find_free_port(start_port: int = 54321) -> int:
    """Find an available TCP port on localhost."""
    for port in range(start_port, start_port + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start_port


def get_web_dashboard_html() -> str:
    """Return the single-page application HTML for the live dashboard."""
    return """<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DISKLY - Canlı Disk & Depolama Monitörü</title>
    <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='45' fill='%230ea5e9'/><text x='50%' y='60%' font-size='50' font-weight='bold' fill='white' text-anchor='middle'>D</text></svg>">
    <style>
        :root {
            --bg-main: #0a0e17;
            --bg-card: rgba(19, 27, 46, 0.85);
            --bg-card-border: rgba(255, 255, 255, 0.08);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --accent-cyan: #38bdf8;
            --accent-blue: #3b82f6;
            --accent-emerald: #10b981;
            --accent-amber: #f59e0b;
            --accent-rose: #f43f5e;
            --radius-lg: 18px;
            --radius-md: 12px;
            --radius-sm: 8px;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        }

        body {
            background: var(--bg-main);
            color: var(--text-primary);
            min-height: 100vh;
            padding: 24px 20px 40px;
            background-image: 
                radial-gradient(circle at 15% 15%, rgba(56, 189, 248, 0.08) 0%, transparent 45%),
                radial-gradient(circle at 85% 85%, rgba(16, 185, 129, 0.06) 0%, transparent 45%);
            background-attachment: fixed;
        }

        .container {
            max-width: 1240px;
            margin: 0 auto;
        }

        /* Navbar */
        .navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
            margin-bottom: 28px;
            padding: 16px 24px;
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-lg);
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }

        .logo-wrap {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .logo-icon {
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
            box-shadow: 0 4px 16px rgba(14, 165, 233, 0.4);
        }

        .navbar-title {
            font-size: 20px;
            font-weight: 700;
            letter-spacing: -0.3px;
        }

        .navbar-sub {
            font-size: 12px;
            color: var(--text-secondary);
        }

        .nav-actions {
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
        }

        .live-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 6px 14px;
            background: rgba(16, 185, 129, 0.15);
            color: var(--accent-emerald);
            border: 1px solid rgba(16, 185, 129, 0.3);
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }

        .live-pulse {
            width: 8px;
            height: 8px;
            background: var(--accent-emerald);
            border-radius: 50%;
            box-shadow: 0 0 10px var(--accent-emerald);
            animation: pulse 1.8s infinite;
        }

        @keyframes pulse {
            0% { transform: scale(0.95); opacity: 0.8; }
            50% { transform: scale(1.3); opacity: 1; box-shadow: 0 0 14px var(--accent-emerald); }
            100% { transform: scale(0.95); opacity: 0.8; }
        }

        .btn {
            background: rgba(255, 255, 255, 0.06);
            color: var(--text-primary);
            border: 1px solid var(--bg-card-border);
            padding: 8px 16px;
            border-radius: var(--radius-sm);
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }

        .btn:hover {
            background: rgba(255, 255, 255, 0.12);
            border-color: rgba(255, 255, 255, 0.2);
            transform: translateY(-1px);
        }

        .btn-primary {
            background: linear-gradient(135deg, #0ea5e9, #2563eb);
            border: none;
            color: white;
            box-shadow: 0 4px 14px rgba(14, 165, 233, 0.3);
        }

        .btn-primary:hover {
            background: linear-gradient(135deg, #38bdf8, #3b82f6);
            box-shadow: 0 6px 18px rgba(14, 165, 233, 0.45);
        }

        /* KPI Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }

        .stat-card {
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-lg);
            padding: 22px;
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
            position: relative;
            overflow: hidden;
            transition: transform 0.2s ease;
        }

        .stat-card:hover {
            transform: translateY(-2px);
        }

        .stat-card::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-cyan);
        }

        .stat-card.used::after { background: var(--accent-amber); }
        .stat-card.free::after { background: var(--accent-emerald); }
        .stat-card.disks::after { background: #8b5cf6; }

        .stat-label {
            font-size: 13px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }

        .stat-value {
            font-size: 28px;
            font-weight: 700;
            color: var(--text-primary);
        }

        .stat-sub {
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 6px;
        }

        /* Section Bar */
        .section-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
            flex-wrap: wrap;
            gap: 12px;
        }

        .section-title {
            font-size: 18px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .search-box {
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-sm);
            padding: 8px 14px;
            color: var(--text-primary);
            font-size: 13px;
            outline: none;
            width: 220px;
            transition: border-color 0.2s;
        }

        .search-box:focus {
            border-color: var(--accent-cyan);
        }

        /* Disks Grid */
        .disks-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
            gap: 20px;
        }

        .disk-card {
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: var(--radius-lg);
            padding: 24px;
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.25);
            transition: all 0.2s ease;
        }

        .disk-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35);
            border-color: rgba(255, 255, 255, 0.16);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 18px;
        }

        .disk-title {
            font-size: 17px;
            font-weight: 700;
        }

        .disk-mount {
            font-size: 12px;
            color: var(--text-secondary);
            font-family: monospace;
            margin-top: 3px;
        }

        .status-badge {
            font-size: 11px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 12px;
            text-transform: uppercase;
        }

        .chart-container {
            display: flex;
            align-items: center;
            gap: 24px;
            margin-bottom: 18px;
        }

        .donut-wrapper {
            position: relative;
            width: 105px;
            height: 105px;
            flex-shrink: 0;
        }

        .donut-svg {
            width: 100%;
            height: 100%;
            transform: rotate(-90deg);
        }

        .donut-bg {
            fill: none;
            stroke: rgba(255, 255, 255, 0.08);
            stroke-width: 10;
        }

        .donut-ring {
            fill: none;
            stroke-width: 10;
            stroke-linecap: round;
            transition: stroke-dashoffset 0.6s ease, stroke 0.3s ease;
        }

        .donut-center {
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }

        .donut-pct {
            font-size: 17px;
            font-weight: 700;
        }

        .donut-sub {
            font-size: 10px;
            color: var(--text-muted);
        }

        .disk-metrics {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            gap: 9px;
        }

        .metric-row {
            display: flex;
            justify-content: space-between;
            font-size: 13px;
        }

        .metric-lbl {
            color: var(--text-secondary);
        }

        .metric-val {
            font-weight: 600;
        }

        .bar-track {
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.08);
            border-radius: 3px;
            overflow: hidden;
            margin-bottom: 16px;
        }

        .bar-fill {
            height: 100%;
            border-radius: 3px;
            transition: width 0.6s ease, background 0.3s ease;
        }

        .card-footer {
            border-top: 1px solid rgba(255, 255, 255, 0.06);
            padding-top: 14px;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            font-size: 12px;
        }

        .footer-item {
            display: flex;
            flex-direction: column;
        }

        .footer-lbl {
            color: var(--text-muted);
            font-size: 11px;
        }

        .footer-val {
            color: var(--text-secondary);
            font-weight: 500;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .footer {
            text-align: center;
            margin-top: 50px;
            padding-top: 24px;
            border-top: 1px solid var(--bg-card-border);
            color: var(--text-muted);
            font-size: 13px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="navbar">
            <div class="logo-wrap">
                <div class="logo-icon">D</div>
                <div>
                    <h1 class="navbar-title">DISKLY Canlı Depolama Monitörü</h1>
                    <div class="navbar-sub" id="lastUpdated">Veriler yükleniyor...</div>
                </div>
            </div>

            <div class="nav-actions">
                <div class="live-badge">
                    <span class="live-pulse"></span>
                    <span id="liveStatus">Canlı İzleme</span>
                </div>
                <button class="btn" onclick="toggleAutoRefresh()" id="btnRefreshToggle">⏸ Duraklat</button>
                <button class="btn" onclick="fetchDisks()">🔄 Yenile</button>
                <a href="/api/disks" target="_blank" class="btn">JSON API</a>
            </div>
        </header>

        <section class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Toplam Depolama</div>
                <div class="stat-value" id="statTotal">-</div>
                <div class="stat-sub" id="statDiskCount">- aktif sürücü</div>
            </div>
            <div class="stat-card used">
                <div class="stat-label">Kullanılan Alan</div>
                <div class="stat-value" id="statUsed" style="color: var(--accent-amber);">-</div>
                <div class="stat-sub" id="statGlobalPct">Genel Doluluk: -</div>
            </div>
            <div class="stat-card free">
                <div class="stat-label">Boş Depolama</div>
                <div class="stat-value" id="statFree" style="color: var(--accent-emerald);">-</div>
                <div class="stat-sub">Kullanılabilir Boş Alan</div>
            </div>
            <div class="stat-card disks">
                <div class="stat-label">Sürücüler</div>
                <div class="stat-value" id="statDriveCount">-</div>
                <div class="stat-sub">Bölüntüler</div>
            </div>
        </section>

        <section>
            <div class="section-bar">
                <h2 class="section-title">Depolama Sürücüleri ve Bölüntüleri</h2>
                <input type="text" class="search-box" id="searchFilter" placeholder="Sürücü veya mount ara..." oninput="renderDisks()">
            </div>
            <div class="disks-grid" id="disksGrid">
                <!-- Disk cards dynamically rendered here -->
            </div>
        </section>

        <footer class="footer">
            <strong>DISKLY v2.0</strong> — Modern, Çapraz Platform Disk ve Depolama Monitörü
        </footer>
    </div>

    <script>
        let allDisks = [];
        let autoRefresh = true;
        let refreshTimer = null;
        const CIRCUMFERENCE = 263.89; // 2 * PI * 42

        function formatBytes(bytes) {
            if (!bytes || bytes <= 0) return "0 B";
            const k = 1024;
            const sizes = ["B", "KB", "MB", "GB", "TB", "PB"];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return (bytes / Math.pow(k, i)).toFixed(2) + " " + sizes[i];
        }

        async function fetchDisks() {
            try {
                const res = await fetch('/api/disks');
                if (!res.ok) throw new Error('API Hatası');
                const data = await res.json();
                allDisks = data;
                updateStats();
                renderDisks();
                document.getElementById('lastUpdated').textContent = 'Son Güncelleme: ' + new Date().toLocaleTimeString();
            } catch (err) {
                console.error("Disk bilgileri alınamadı:", err);
            }
        }

        function updateStats() {
            let totalStorage = 0, totalUsed = 0, totalFree = 0;
            allDisks.forEach(d => {
                totalStorage += d.total_bytes;
                totalUsed += d.used_bytes;
                totalFree += d.free_bytes;
            });
            const globalPct = totalStorage > 0 ? (totalUsed / totalStorage * 100) : 0;

            document.getElementById('statTotal').textContent = formatBytes(totalStorage);
            document.getElementById('statUsed').textContent = formatBytes(totalUsed);
            document.getElementById('statFree').textContent = formatBytes(totalFree);
            document.getElementById('statGlobalPct').textContent = `Genel Doluluk: %${globalPct.toFixed(1)}`;
            document.getElementById('statDiskCount').textContent = `${allDisks.length} aktif sürücü`;
            document.getElementById('statDriveCount').textContent = allDisks.length;
        }

        function renderDisks() {
            const query = (document.getElementById('searchFilter').value || '').toLowerCase();
            const filtered = allDisks.filter(d => 
                d.device.toLowerCase().includes(query) || 
                d.mountpoint.toLowerCase().includes(query) ||
                d.model.toLowerCase().includes(query)
            );

            const grid = document.getElementById('disksGrid');
            if (filtered.length === 0) {
                grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: var(--text-muted); padding: 40px;">Eşleşen sürücü bulunamadı.</div>';
                return;
            }

            grid.innerHTML = filtered.map(d => {
                const pct = d.percent;
                let strokeColor = '#10b981', badgeBg = 'rgba(16, 185, 129, 0.18)', badgeText = '#a7f3d0', statusTitle = 'Normal';
                if (pct >= 90) {
                    strokeColor = '#f43f5e';
                    badgeBg = 'rgba(244, 63, 94, 0.18)';
                    badgeText = '#fda4af';
                    statusTitle = 'Kritik';
                } else if (pct >= 75) {
                    strokeColor = '#f59e0b';
                    badgeBg = 'rgba(245, 158, 11, 0.18)';
                    badgeText = '#fde68a';
                    statusTitle = 'Uyarı';
                }

                const dashOffset = CIRCUMFERENCE - (CIRCUMFERENCE * (pct / 100.0));

                return `
                <div class="disk-card">
                    <div class="card-header">
                        <div>
                            <h3 class="disk-title">${escapeHtml(d.device)}</h3>
                            <div class="disk-mount">${escapeHtml(d.mountpoint)}</div>
                        </div>
                        <span class="status-badge" style="background:${badgeBg}; color:${badgeText};">
                            ${statusTitle}
                        </span>
                    </div>

                    <div class="chart-container">
                        <div class="donut-wrapper">
                            <svg class="donut-svg" viewBox="0 0 100 100">
                                <circle class="donut-bg" cx="50" cy="50" r="42"></circle>
                                <circle class="donut-ring" cx="50" cy="50" r="42" 
                                        style="stroke:${strokeColor}; stroke-dasharray:${CIRCUMFERENCE}; stroke-dashoffset:${dashOffset};">
                                </circle>
                            </svg>
                            <div class="donut-center">
                                <span class="donut-pct">${pct.toFixed(1)}%</span>
                                <span class="donut-sub">dolu</span>
                            </div>
                        </div>

                        <div class="disk-metrics">
                            <div class="metric-row">
                                <span class="metric-lbl">Toplam Alan</span>
                                <span class="metric-val">${d.total_formatted}</span>
                            </div>
                            <div class="metric-row">
                                <span class="metric-lbl">Kullanılan</span>
                                <span class="metric-val" style="color:${strokeColor};">${d.used_formatted}</span>
                            </div>
                            <div class="metric-row">
                                <span class="metric-lbl">Boş Alan</span>
                                <span class="metric-val" style="color:#10b981;">${d.free_formatted}</span>
                            </div>
                        </div>
                    </div>

                    <div class="bar-track">
                        <div class="bar-fill" style="width:${pct}%; background:${strokeColor};"></div>
                    </div>

                    <div class="card-footer">
                        <div class="footer-item">
                            <span class="footer-lbl">Model:</span>
                            <span class="footer-val" title="${escapeHtml(d.model)}">${escapeHtml(d.model)}</span>
                        </div>
                        <div class="footer-item">
                            <span class="footer-lbl">Tür:</span>
                            <span class="footer-val">${escapeHtml(d.media_type)}</span>
                        </div>
                        <div class="footer-item">
                            <span class="footer-lbl">Dosya Sistemi:</span>
                            <span class="footer-val">${escapeHtml(d.fstype)}</span>
                        </div>
                        <div class="footer-item">
                            <span class="footer-lbl">Sistem Diski:</span>
                            <span class="footer-val">${d.is_system ? 'Evet' : 'Hayır'}</span>
                        </div>
                    </div>
                </div>
                `;
            }).join('');
        }

        function escapeHtml(str) {
            if (!str) return '';
            return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
        }

        function toggleAutoRefresh() {
            autoRefresh = !autoRefresh;
            const btn = document.getElementById('btnRefreshToggle');
            const status = document.getElementById('liveStatus');
            if (autoRefresh) {
                btn.textContent = '⏸ Duraklat';
                status.textContent = 'Canlı İzleme';
                startTimer();
            } else {
                btn.textContent = '▶ Başlat';
                status.textContent = 'Duraklatıldı';
                if (refreshTimer) clearInterval(refreshTimer);
            }
        }

        function startTimer() {
            if (refreshTimer) clearInterval(refreshTimer);
            refreshTimer = setInterval(fetchDisks, 2000);
        }

        // Initial fetch and start auto-refresh
        fetchDisks();
        startTimer();
    </script>
</body>
</html>"""


class DiskDashboardHandler(http.server.BaseHTTPRequestHandler):
    """HTTP Request Handler for live web GUI and JSON API."""

    collector: DiskCollector = None

    def log_message(self, format, *args):
        # Suppress standard HTTP request logging in console
        pass

    def do_GET(self):
        if self.path == "/api/disks":
            disks = self.collector.collect()
            data = [d.to_dict() for d in disks]
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            html = get_web_dashboard_html().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)


def start_web_gui(include_all: bool = False, port: Optional[int] = None, open_browser: bool = True) -> None:
    """Start local web GUI server and open browser window."""
    collector = DiskCollector(include_all=include_all)
    DiskDashboardHandler.collector = collector

    chosen_port = port or find_free_port(54321)
    server_address = ("127.0.0.1", chosen_port)

    # Allow fast restart of port
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(server_address, DiskDashboardHandler)

    url = f"http://127.0.0.1:{chosen_port}"

    print("")
    print("  ┌────────────────────────────────────────────────────────────────────────┐")
    print(f"  │  DISKLY Canlı Web GUI Dashboard Başlatıldı!                             │")
    print(f"  │  Adres: \033[1m\033[96m{url:<55}\033[0m  │")
    print("  │  Kapatmak için terminalde Ctrl+C tuşlayın.                             │")
    print("  └────────────────────────────────────────────────────────────────────────┘")
    print("")

    if open_browser:
        # Open in background thread to let server start listening first
        threading.Timer(0.3, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nDISKLY Web GUI sunucusu kapatıldı.")
    finally:
        httpd.server_close()
