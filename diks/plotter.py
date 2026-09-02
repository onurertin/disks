"""
Modern Graphical Visualizers for diks.
Supports native Tkinter dark UI dashboard (zero external dependencies) and Matplotlib donut charts.
"""

from __future__ import annotations

import math
import sys
from typing import List, Optional
from .collector import DiskInfo, format_bytes


def plot_matplotlib(disks: List[DiskInfo], save_path: Optional[str] = None) -> bool:
    """Render a modern dark-mode donut chart dashboard using Matplotlib."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
    except ImportError:
        return False

    if not disks:
        return False

    count = len(disks)
    cols = min(3, max(1, count))
    rows = math.ceil(count / cols)

    # Setup dark theme styling
    plt.style.use("dark_background")
    fig, axs = plt.subplots(rows, cols, figsize=(5.5 * cols, 5.5 * rows), facecolor="#0f172a")
    fig.canvas.manager.set_window_title("diks - Disk Depolama Analizi") if hasattr(fig.canvas, "manager") and fig.canvas.manager else None

    if count == 1:
        axs = [axs]
    else:
        axs = axs.flatten() if hasattr(axs, "flatten") else [axs]

    fig.suptitle(
        "DIKS - Depolama ve Disk Görselleştirici",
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

        # Color based on health
        if disk.percent >= 90:
            used_color = "#ef4444"  # Red
        elif disk.percent >= 75:
            used_color = "#f59e0b"  # Amber
        else:
            used_color = "#0ea5e9"  # Cyan/Blue
        free_color = "#10b981"      # Emerald green

        wedges, _ = ax.pie(
            [used, free],
            colors=[used_color, free_color],
            startangle=90,
            counterclock=False,
            wedgeprops=dict(width=0.35, edgecolor="#0f172a", linewidth=2.5)
        )

        # Center Text: Percentage & Available
        center_text = f"{disk.percent:.1f}%\n"
        center_subtext = f"{disk.free_formatted}\nboş"
        ax.text(0, 0.08, center_text, ha="center", va="center", fontsize=15, fontweight="bold", color="#f8fafc")
        ax.text(0, -0.15, center_subtext, ha="center", va="center", fontsize=10, color="#94a3b8")

        # Subplot Title & Details
        title = f"{disk.device} ({disk.mountpoint})\n{disk.model[:22]}"
        ax.set_title(title, fontsize=11, fontweight="bold", color="#e2e8f0", pad=12)

        # Bottom Legend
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

    # Hide unused axes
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


def show_native_gui(disks: List[DiskInfo]) -> None:
    """Display a modern Tkinter dark UI dashboard without external dependencies."""
    try:
        import tkinter as tk
        from tkinter import ttk
    except ImportError:
        print("Tkinter bulunamadı.")
        return

    root = tk.Tk()
    root.title("diks v2.0 - Disk ve Depolama Analizörü")
    root.geometry("860x620")
    root.minsize(700, 500)
    root.configure(bg="#0f172a")

    # Header
    header_frame = tk.Frame(root, bg="#1e293b", padx=20, pady=15)
    header_frame.pack(fill=tk.X, side=tk.TOP)

    title_label = tk.Label(
        header_frame,
        text="DIKS Depolama Monitörü",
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

    # Main Scrollable Area or Canvas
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

    # Disk Cards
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

        # Status badge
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

        # Model & Info Row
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

        # Visual Progress Bar
        bar_canvas = tk.Canvas(card, height=14, bg="#334155", highlightthickness=0)
        bar_canvas.pack(fill=tk.X, pady=4)

        def draw_bar(c=bar_canvas, pct=disk.percent, color=badge_bg):
            c.update_idletasks()
            w = c.winfo_width()
            fill_w = max(0, int(w * (pct / 100.0)))
            c.delete("all")
            c.create_rectangle(0, 0, fill_w, 14, fill=color, outline="")

        card.bind("<Configure>", lambda e, c=bar_canvas, p=disk.percent, col=badge_bg: draw_bar(c, p, col))

        # Bottom details row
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
    """Render Matplotlib if available, otherwise launch native Tkinter GUI."""
    if save_path or not show_native_gui_available():
        if plot_matplotlib(disks, save_path=save_path):
            return

    # Fallback to Tkinter GUI
    show_native_gui(disks)


def show_native_gui_available() -> bool:
    """Check if graphical display is available."""
    try:
        import tkinter
        return True
    except ImportError:
        return False
