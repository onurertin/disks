"""
Modern ANSI/Unicode Terminal Visualizer and Live Monitor for diks.
"""

from __future__ import annotations

import os
import platform
import sys
import time
from typing import List, Optional
from .collector import DiskInfo, DiskCollector, format_bytes


class Color:
    """ANSI color codes with auto-detection."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"

    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright colors
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Backgrounds
    BG_DARK = "\033[48;5;235m"
    BG_BLUE = "\033[48;5;24m"
    BG_GREEN = "\033[48;5;28m"
    BG_RED = "\033[48;5;124m"

    @classmethod
    def disable(cls):
        """Disable all ANSI colors for plain text output."""
        for attr in dir(cls):
            if not attr.startswith("_") and isinstance(getattr(cls, attr), str):
                setattr(cls, attr, "")


# Check NO_COLOR env var or non-tty
if "NO_COLOR" in os.environ or not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
    if os.environ.get("FORCE_COLOR") != "1":
        # Keep minimal ANSI if tty is supported
        pass


def make_bar(percent: float, width: int = 24) -> str:
    """Create a colored gradient ASCII/Unicode progress bar."""
    pct = max(0.0, min(100.0, percent))
    filled_len = int(round((pct / 100.0) * width))
    empty_len = width - filled_len

    if pct >= 90.0:
        bar_color = Color.BRIGHT_RED
        status_symbol = "●"
    elif pct >= 75.0:
        bar_color = Color.BRIGHT_YELLOW
        status_symbol = "▲"
    else:
        bar_color = Color.BRIGHT_GREEN
        status_symbol = "✔"

    bar = f"{bar_color}{'█' * filled_len}{Color.BRIGHT_BLACK}{'░' * empty_len}{Color.RESET}"
    return f"{bar} {bar_color}{pct:5.1f}%{Color.RESET} {bar_color}{status_symbol}{Color.RESET}"


def render_terminal(disks: List[DiskInfo], show_io: bool = False) -> str:
    """Render a comprehensive, beautiful summary table of all disks."""
    if not disks:
        return f"{Color.YELLOW}Hiçbir disk sürücüsü bulunamadı.{Color.RESET}"

    total_storage = sum(d.total_bytes for d in disks)
    total_used = sum(d.used_bytes for d in disks)
    total_free = sum(d.free_bytes for d in disks)
    global_pct = (total_used / total_storage * 100.0) if total_storage > 0 else 0.0

    os_info = f"{platform.system()} {platform.release()} ({platform.machine()})"
    now_str = time.strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("")
    lines.append(f"{Color.BOLD}{Color.BRIGHT_CYAN}  ┌────────────────────────────────────────────────────────────────────────┐{Color.RESET}")
    lines.append(f"{Color.BOLD}{Color.BRIGHT_CYAN}  │  {Color.BRIGHT_WHITE}DIKS v2.0{Color.BRIGHT_CYAN} - Modern Disk Monitörü & Depolama Analizörü             │{Color.RESET}")
    lines.append(f"{Color.BOLD}{Color.BRIGHT_CYAN}  │  {Color.DIM}Sistem: {os_info:<35} Zaman: {now_str:<18}{Color.BRIGHT_CYAN}│{Color.RESET}")
    lines.append(f"{Color.BOLD}{Color.BRIGHT_CYAN}  └────────────────────────────────────────────────────────────────────────┘{Color.RESET}")
    lines.append("")

    # Summary KPI Cards
    lines.append(f"  {Color.BOLD}GENEL DEPOLAMA ÖZETİ{Color.RESET}")
    lines.append(f"  ┌───────────────────────┬───────────────────────┬───────────────────────┬───────────────────────┐")
    lines.append(
        f"  │ {Color.DIM}Toplam Kapasite{Color.RESET}       │ "
        f"{Color.DIM}Kullanılan Alan{Color.RESET}       │ "
        f"{Color.DIM}Boş Depolama{Color.RESET}          │ "
        f"{Color.DIM}Toplam Disk Sayısı{Color.RESET}    │"
    )
    lines.append(
        f"  │ {Color.BOLD}{Color.BRIGHT_WHITE}{format_bytes(total_storage):<21}{Color.RESET} │ "
        f"{Color.BOLD}{Color.BRIGHT_YELLOW}{format_bytes(total_used):<21}{Color.RESET} │ "
        f"{Color.BOLD}{Color.BRIGHT_GREEN}{format_bytes(total_free):<21}{Color.RESET} │ "
        f"{Color.BOLD}{Color.BRIGHT_CYAN}{len(disks):<21}{Color.RESET} │"
    )
    lines.append(f"  └───────────────────────┴───────────────────────┴───────────────────────┴───────────────────────┘")
    lines.append(f"  Genel Doluluk: {make_bar(global_pct, width=40)}")
    lines.append("")

    # Disks Table
    lines.append(f"  {Color.BOLD}SÜRÜCÜ VE BÖLÜNTÜ BİLGİLERİ{Color.RESET}")
    lines.append(f"  {'─' * 106}")
    lines.append(
        f"  {Color.BOLD}{Color.BRIGHT_WHITE}{'SÜRÜCÜ / MOUNT':<22} "
        f"{'MODEL / MEDYA':<26} "
        f"{'FS':<8} "
        f"{'TOPLAM':<10} "
        f"{'KULLANILAN':<12} "
        f"{'BOŞ ALAN':<10} "
        f"{'DOLULUK ORANI':<22}{Color.RESET}"
    )
    lines.append(f"  {'─' * 106}")

    for disk in disks:
        mount_display = disk.mountpoint
        if len(mount_display) > 20:
            mount_display = mount_display[:18] + ".."
        
        dev_label = f"{disk.device} ({mount_display})"
        if len(dev_label) > 20:
            dev_label = dev_label[:18] + ".."

        model_label = f"{disk.model}"
        if len(model_label) > 18:
            model_label = model_label[:16] + ".."
        model_display = f"{model_label} [{disk.media_type}]"
        if len(model_display) > 24:
            model_display = model_display[:22] + ".."

        bar_str = make_bar(disk.percent, width=12)

        lines.append(
            f"  {Color.BRIGHT_CYAN}{dev_label:<22}{Color.RESET} "
            f"{Color.WHITE}{model_display:<26}{Color.RESET} "
            f"{Color.DIM}{disk.fstype:<8}{Color.RESET} "
            f"{disk.total_formatted:<10} "
            f"{disk.used_formatted:<12} "
            f"{Color.BRIGHT_GREEN}{disk.free_formatted:<10}{Color.RESET} "
            f"{bar_str}"
        )

        if show_io and (disk.read_rate_bps > 0 or disk.write_rate_bps > 0 or disk.read_bytes > 0):
            io_str = (
                f"    {Color.DIM}↳ I/O Hızları: "
                f"Okuma: {Color.BRIGHT_CYAN}{format_bytes(disk.read_rate_bps)}/s{Color.DIM} | "
                f"Yazma: {Color.BRIGHT_YELLOW}{format_bytes(disk.write_rate_bps)}/s{Color.DIM} | "
                f"Toplam Okuma: {format_bytes(disk.read_bytes)} | "
                f"Toplam Yazma: {format_bytes(disk.write_bytes)}{Color.RESET}"
            )
            lines.append(io_str)

    lines.append(f"  {'─' * 106}")
    lines.append("")
    return "\n".join(lines)


def watch_terminal(interval: float = 2.0, count: Optional[int] = None, include_all: bool = False) -> None:
    """Run live monitoring mode in the terminal with automatic refresh."""
    collector = DiskCollector(include_all=include_all)
    iterations = 0

    try:
        # Hide cursor if supported
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()

        while True:
            disks = collector.collect()
            
            # Clear screen & move cursor to home
            sys.stdout.write("\033[2J\033[H")
            output = render_terminal(disks, show_io=True)
            output += f"\n  {Color.DIM}[Canlı İzleme Modu] Yenilenme: {interval:.1f}s | Çıkış için Ctrl+C tuşlayın{Color.RESET}\n"
            sys.stdout.write(output)
            sys.stdout.flush()

            iterations += 1
            if count is not None and iterations >= count:
                break

            time.sleep(interval)
    except KeyboardInterrupt:
        pass
    finally:
        # Show cursor again
        sys.stdout.write("\033[?25h\n")
        sys.stdout.flush()
