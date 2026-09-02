"""
Modern Graphical Visualizers for diskly.
Supports interactive Web GUI dashboard, Matplotlib donut charts, and native Tkinter fallback.
"""

from __future__ import annotations

import math
import subprocess
import sys
from typing import List, Optional
from .collector import DiskInfo, format_bytes
from .web_gui import start_web_gui


def plot_matplotlib(disks: List[DiskInfo], save_path: Optional[str] = None) -> bool:
    """Render a modern dark-mode donut chart dashboard using Matplotlib."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    if not disks:
        return False

    count = len(disks)
    cols = min(3, max(1, count))
    rows = math.ceil(count / cols)

    plt.style.use("dark_background")
    fig, axs = plt.subplots(rows, cols, figsize=(5.5 * cols, 5.5 * rows), facecolor="#0f172a")
    if hasattr(fig.canvas, "manager") and fig.canvas.manager:
        fig.canvas.manager.set_window_title("diskly - Disk Depolama Analizi")

    if count == 1:
        axs = [axs]
    else:
        axs = axs.flatten() if hasattr(axs, "flatten") else [axs]

    fig.suptitle(
        "DISKLY - Depolama ve Disk Görselleştirici",
        fontsize=16,
        fontweight="bold",
        color="#38bdf8",
        y=0.98
    )

    for i, disk in enumerate(disks):
        ax = axs[i]
        ax.set_facecolor("#0f172a")

        used = disk.used_gb
        free = disk.free_gb
        if used + free <= 0:
            used, free = 0.01, 0.99

        if disk.percent >= 90:
            used_color = "#ef4444"
        elif disk.percent >= 75:
            used_color = "#f59e0b"
        else:
            used_color = "#0ea5e9"
        free_color = "#10b981"

        wedges, _ = ax.pie(
            [used, free],
            colors=[used_color, free_color],
            startangle=90,
            counterclock=False,
            wedgeprops=dict(width=0.35, edgecolor="#0f172a", linewidth=2.5)
        )

        center_text = f"{disk.percent:.1f}%\n"
        center_subtext = f"{disk.free_formatted}\nboş"
        ax.text(0, 0.08, center_text, ha="center", va="center", fontsize=15, fontweight="bold", color="#f8fafc")
        ax.text(0, -0.15, center_subtext, ha="center", va="center", fontsize=10, color="#94a3b8")

        title = f"{disk.device} ({disk.mountpoint})\n{disk.model[:22]}"
        ax.set_title(title, fontsize=11, fontweight="bold", color="#e2e8f0", pad=12)

        legend_labels = [
            f"Dolu: {disk.used_formatted}",
            f"Boş: {disk.free_formatted}"
        ]
        ax.legend(
            wedges,
            legend_labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.18),
            frameon=False,
            fontsize=9,
            ncol=2
        )
        ax.axis("equal")

    for j in range(count, len(axs)):
        axs[j].axis("off")

    plt.tight_layout(rect=[0.02, 0.03, 0.98, 0.94])

    if save_path:
        plt.savefig(save_path, dpi=150, facecolor=fig.get_facecolor(), edgecolor="none")
        print(f"Görsel başarıyla kaydedildi: {save_path}")
        plt.close()
        return True

    plt.show()
    return True


def is_tkinter_working() -> bool:
    """Test if Tkinter can be initialized without crashing the process."""
    try:
        res = subprocess.run(
            [sys.executable, "-c", "import tkinter; tk = tkinter.Tk(); tk.destroy()"],
            capture_output=True,
            text=True,
            timeout=1.5
        )
        return res.returncode == 0 and "macOS 26" not in res.stderr and "macOS 26" not in res.stdout
    except Exception:
        return False


def show_native_gui(disks: List[DiskInfo]) -> None:
    """Display Tkinter dark UI dashboard if supported, otherwise fallback to Web GUI."""
    if not is_tkinter_working():
        # Seamlessly fallback to modern Web GUI
        start_web_gui()
        return

    try:
        import tkinter as tk
    except ImportError:
        start_web_gui()
        return

    root = tk.Tk()
    root.title("diskly v2.0 - Disk ve Depolama Analizörü")
    root.geometry("860x620")
    root.minsize(700, 500)
    root.configure(bg="#0f172a")

    header_frame = tk.Frame(root, bg="#1e293b", padx=20, pady=15)
    header_frame.pack(fill=tk.X, side=tk.TOP)

    title_label = tk.Label(
        header_frame,
        text="DISKLY Depolama Monitörü",
        font=("Helvetica", 18, "bold"),
        fg="#38bdf8",
        bg="#1e293b"
    )
    title_label.pack(anchor="w")

    total_storage = sum(d.total_bytes for d in disks)
    total_used = sum(d.used_bytes for d in disks)
    total_free = sum(d.free_bytes for d in disks)

    subtitle_text = f"Toplam Kapasite: {format_bytes(total_storage)}  |  Kullanılan: {format_bytes(total_used)}  |  Boş: {format_bytes(total_free)}  |  Disk Sayısı: {len(disks)}"
    subtitle_label = tk.Label(
        header_frame,
        text=subtitle_text,
        font=("Helvetica", 10),
        fg="#94a3b8",
        bg="#1e293b"
    )
    subtitle_label.pack(anchor="w", pady=(4, 0))

    main_frame = tk.Frame(root, bg="#0f172a", padx=20, pady=15)
    main_frame.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(main_frame, bg="#0f172a", highlightthickness=0)
    scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    scroll_content = tk.Frame(canvas, bg="#0f172a")

    scroll_content.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=scroll_content, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    for disk in disks:
        card = tk.Frame(scroll_content, bg="#1e293b", bd=0, padx=16, pady=14, relief=tk.FLAT)
        card.pack(fill=tk.X, expand=True, pady=8)

        top_row = tk.Frame(card, bg="#1e293b")
        top_row.pack(fill=tk.X)

        dev_title = f"{disk.device} ({disk.mountpoint})"
        tk.Label(
            top_row,
            text=dev_title,
            font=("Helvetica", 13, "bold"),
            fg="#f8fafc",
            bg="#1e293b"
        ).pack(side=tk.LEFT)

        badge_bg = "#ef4444" if disk.percent >= 90 else ("#f59e0b" if disk.percent >= 75 else "#10b981")
        badge_text = "KRİTİK" if disk.percent >= 90 else ("UYARI" if disk.percent >= 75 else "NORMAL")
        badge = tk.Label(
            top_row,
            text=f" {badge_text} %{disk.percent:.1f} ",
            font=("Helvetica", 9, "bold"),
            fg="#ffffff",
            bg=badge_bg,
            padx=4,
            pady=2
        )
        badge.pack(side=tk.RIGHT)

        info_row = tk.Frame(card, bg="#1e293b")
        info_row.pack(fill=tk.X, pady=(4, 8))
        meta_text = f"Model: {disk.model}  •  Medya: {disk.media_type}  •  FS: {disk.fstype}"
        tk.Label(
            info_row,
            text=meta_text,
            font=("Helvetica", 9),
            fg="#94a3b8",
            bg="#1e293b"
        ).pack(side=tk.LEFT)

        bar_canvas = tk.Canvas(card, height=14, bg="#334155", highlightthickness=0)
        bar_canvas.pack(fill=tk.X, pady=4)

        def draw_bar(c=bar_canvas, pct=disk.percent, color=badge_bg):
            c.update_idletasks()
            w = c.winfo_width()
            fill_w = max(0, int(w * (pct / 100.0)))
            c.delete("all")
            c.create_rectangle(0, 0, fill_w, 14, fill=color, outline="")

        card.bind("<Configure>", lambda e, c=bar_canvas, p=disk.percent, col=badge_bg: draw_bar(c, p, col))

        bot_row = tk.Frame(card, bg="#1e293b")
        bot_row.pack(fill=tk.X, pady=(4, 0))

        tk.Label(
            bot_row,
            text=f"Kullanılan: {disk.used_formatted} / {disk.total_formatted}",
            font=("Helvetica", 10),
            fg="#cbd5e1",
            bg="#1e293b"
        ).pack(side=tk.LEFT)

        tk.Label(
            bot_row,
            text=f"Boş Alan: {disk.free_formatted}",
            font=("Helvetica", 10, "bold"),
            fg="#10b981",
            bg="#1e293b"
        ).pack(side=tk.RIGHT)

    root.mainloop()


def render_gui_or_plot(disks: List[DiskInfo], save_path: Optional[str] = None) -> None:
    """Launch best available graphical interface."""
    if save_path:
        plot_matplotlib(disks, save_path=save_path)
        return

    # Start modern interactive Web GUI Dashboard (reliable, live auto-refresh, cross-platform)
    start_web_gui()
