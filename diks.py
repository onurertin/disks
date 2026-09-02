#!/usr/bin/env python3
"""
diks - Modern, Cross-Platform Disk Monitoring, Visualization & Analysis Tool.
Repository: https://github.com/onurertin/diks
Author: Onur Ertin
"""

import sys
import os

# Ensure local package path is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from diks.cli import main
from diks.collector import get_disks, DiskCollector, DiskInfo
from diks.terminal import render_terminal, watch_terminal
from diks.plotter import render_gui_or_plot, plot_matplotlib


def get_detailed_drive_info_and_plot_subplots():
    """
    Legacy compatibility wrapper for earlier diks versions.
    Collects disk drives and launches the modern visualizer.
    """
    disks = get_disks()
    print(render_terminal(disks))
    render_gui_or_plot(disks)


if __name__ == "__main__":
    sys.exit(main())
